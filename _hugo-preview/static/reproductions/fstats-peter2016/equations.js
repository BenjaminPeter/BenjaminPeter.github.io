(() => {
  const $ = id => document.getElementById(id);
  const records = new Map(window.equations.map(row => [row[0], row]));
  const definitions = {
    F: "A drift statistic. Its subscript identifies the two-, three-, or four-population contrast. In F₄, T is the test ordering and B is the branch ordering.",
    "F̂": "A sample-based quantity or estimator of the corresponding drift statistic. The hat indicates estimation.",
    P: "A population or time-point sample. Numeric subscripts identify populations; X is the target, O the outgroup, I the reference, and U the focal population.",
    p: "Frequency of the focal allele. The subscript identifies a population or time point. A zero denotes the ancestral time.",
    "p̂": "Observed frequency of the focal allele in a sample. The hat distinguishes it from its population frequency.",
    E: "Expectation, or average over the stated random process. A vertical bar specifies what is held fixed.",
    Ev: "The event that all sampled lineages carry the focal allele.",
    Pr: "Probability of the event in parentheses. A vertical bar conditions on the value or event to its right.",
    Var: "Variance, the average squared deviation from the mean.",
    Cov: "Covariance, the mean product of the two variables’ deviations from their means.",
    H: "Heterozygosity, the probability that two draws differ. The subscript gives the time or the pooled (exp) or within-group (obs) calculation.",
    T: "Time to coalescence for two lineages drawn from the indexed populations. Repeated indices use two lineages from the same population. ‘tot’ denotes total tree length, and B and W denote between and within.",
    n: "Number of sampled chromosomes or lineages. The subscript identifies the population or sampling time. In the duality, n₀ is the number of distinct ancestors.",
    I: "Allele indicator, equal to one if the indexed chromosome carries the focal allele and zero otherwise.",
    f: "Probability that two lineages coalesce before the ancestral time.",
    c: "Probability that the two target lineages coalesce before the admixture pulse.",
    y: "A possible value of the present allele frequency, from zero to one.",
    i: "An index over sampled chromosomes, ancestral lineage counts, or population labels, as specified by the surrounding expression.",
    j: "A second sample or population index.",
    k: "The positive half difference between the cross-pair and within-side distance sums.",
    l: "The fourth population index in the four-point condition.",
    t: "A time or elapsed interval. t₁ refers to the pulse in the admixture model, tᵣ to the source split, and numeric subscripts in the founder model refer to founding times.",
    s: "Time of integration in the cumulative coalescence hazard.",
    ds: "An infinitesimal time increment for integration with respect to s.",
    dPr: "Integration with respect to the distribution of the conditioned frequency, including point masses.",
    N: "Effective population size as a function of time, in the coalescence-rate convention used here.",
    M: "Migration rate or per-step probability, according to the model’s time scale.",
    D: "The number of demes in the island recursion.",
    Q: "Transition matrix of the two-lineage Markov chain. The subscript tr restricts it to transient states.",
    v: "Expected times to the first meeting of two lineages. A subscript identifies a two-deme state.",
    B: "Expected internal-branch length weighted by the frequency of the specified genealogy or site pattern. c and d mean concordant and discordant. A and B denote allelic states in the quartet patterns.",
    "𝒯": "Gene-tree topology. Subscripts c and d indicate concordance or discordance with the population grouping.",
    "𝟙": "A column vector of ones, representing one step spent in each transient state.",
    θ: "Population-scaled mutation parameter. The manuscript writes the mutation rate on each branch as θ/2.",
    π: "Mean pairwise differences for the two indexed samples. Within a sample, use distinct chromosomes.",
    α: "An ancestry fraction. With the order of the ratio in Eq. 29 it gives the contribution from source 2.",
    β: "The complementary ancestry fraction, equal to 1 minus α.",
    max: "The larger of the supplied values.",
    min: "The smaller of the supplied values.",
    exp: "The exponential function, e raised to the argument.",
    "Σ": "Add terms over the indices written underneath. i<j counts each unordered pair once.",
    "∫": "Integrate over the stated range or distribution.",
    "∝": "Proportional to, up to a common positive scale factor.",
  };
  const notation = /([\p{L}𝟙][\p{L}\p{M}]*|Σ|∫|⁻¹|²|[=+−\/|≤<∝^;])(?:\{([^}]+)\})?/gu;
  let selected = records.values().next().value[0];

  function population(code) {
    return ({X: "the target population", O: "the outgroup", I: "the reference population",
      U: "the focal population", i: "panel or indexed population i", j: "indexed population j",
      k: "indexed population k", l: "indexed population l", "0": "the ancestral population",
      t: "the population at time t"})[code] ?? "population " + code;
  }

  function definition(base, index, id) {
    if (base === "D" && id === "sites") return "The ABBA–BABA D statistic, a normalized measure of discordant site-pattern imbalance.";
    if (base === "I" && ["meeting", "six-demes"].includes(id)) return "The identity matrix, with ones on the diagonal and zeros elsewhere.";
    if (base === "P" && index) {
      const name = population(index);
      return name[0].toUpperCase() + name.slice(1) + ".";
    }
    if (["p", "p̂"].includes(base) && index) return (base === "p̂" ? "Sample" : "Population") +
      " allele frequency for " + population(index) + ".";
    if (["T", "π"].includes(base) && index?.length === 2 && index !== "tr") {
      if (index[0] === index[1]) return (base === "T" ? "Time to coalescence" : "Mean pairwise differences") +
        " for two distinct lineages from " + population(index[0]) + ".";
      return (base === "T" ? "Time to coalescence" : "Mean pairwise differences") +
        " for one lineage from " + population(index[0]) + " and one from " + population(index[1]) + ".";
    }
    if (["F", "F̂"].includes(base) && index) {
      const description = {
        "2": "The squared drift distance between two populations.",
        "3": "The product of two allele-frequency contrasts sharing a target population.",
        "4": "The product of two ordered allele-frequency contrasts.",
        "4(T)": "The quartet contrast ordered to vanish on the stated tree.",
        "4(B)": "The quartet contrast ordered to measure the internal branch.",
        ST: "The fixation index, normalized by the diversity under the stated convention.",
      }[index];
      if (description) return description + (base === "F̂" ? " The hat denotes a sample-based estimator." : "");
    }
    if (base === "I" && index?.includes(",")) {
      const [group, sample] = index.split(",");
      return `Indicator that chromosome ${sample} from population ${group} carries the focal allele.`;
    }
    if (base === "n" && index) return ({
      "0": "The number of distinct ancestral lineages at time zero.",
      t: "The number of sampled lineages at the later time t.",
    })[index] ?? "The sample size in " + population(index) + ".";
    if (base === "v" && index) return `Expected first-meeting time from state ${index} in the ordered state list.`;
    return definitions[base];
  }

  function symbols(row) {
    const found = new Map();
    for (const match of row[3].matchAll(notation)) {
      const [token, base, index] = match;
      const meaning = definition(base, index, row[0]);
      if (meaning && !found.has(token)) found.set(token, {base, index, meaning, key: found.size});
    }
    return found;
  }

  function math(tag, ...children) {
    const element = document.createElementNS("http://www.w3.org/1998/Math/MathML", tag);
    element.append(...children);
    return element;
  }

  function ink(base, index) {
    const operator = /^[+−=/|≤<∝;,()[\]Σ∫]$/u.test(base);
    const accent = base.endsWith("̂");
    const sign = ({Σ: "∑", E: "𝔼", Ev: "E"})[base] ?? base;
    const glyph = math(operator ? "mo" : /^\d+$/.test(base) ? "mn" : "mi", accent ? sign.slice(0,-1) : sign);
    const stem = accent ? math("mover", glyph, math("mo", "ˆ")) : glyph;
    if (!index) return stem;
    const ordering = index.match(/^(4)\(([TB])\)$/);
    if (ordering) return math("msubsup", stem, math("mn", ordering[1]), math("mi", "(" + ordering[2] + ")"));
    const range = index.split("…");
    const script = text => math(/^\d+$/.test(text) ? "mn" : "mi", text);
    if (range.length === 2) {
      return math(base === "∫" ? "msubsup" : "munderover", stem, ...range.map(script));
    }
    return math(base === "Σ" ? "munder" : "msub", stem, script(index));
  }

  function formulaMath(source, annotate, matrix = false) {
    const lex = new RegExp(notation.source + "|[0-9]+|[^\\s]", "gu");
    const groupedFunctions = new Set(["E", "Pr", "Var", "Cov", "exp", "max", "min", "N", "dPr", "F", "F̂"]);
    function line(text) {
      const tokens = [...text.matchAll(lex)];
      let position = 0;
      function atom() {
        const [token, base = token, index] = tokens[position++];
        let value;
        let content;
        if (token === "(" || token === "[") {
          const close = token === "(" ? ")" : "]";
          content = sequence(close);
          position++;
          value = math("mrow", ink(token), content, ink(close));
        } else {
          value = annotate(ink(base, index), token);
          if (groupedFunctions.has(base) && ["(", "["].includes(tokens[position]?.[0])) {
            value = math("mrow", value, atom().value);
          }
        }
        const postfix = tokens[position]?.[0];
        if (["²", "⁻¹", "^"].includes(postfix)) {
          position++;
          const exponent = postfix === "^" ? atom().value : postfix === "²" ? ink("2") :
            math("mrow", ink("−"), ink("1"));
          value = math("msup", value, exponent);
          content = undefined;
        }
        return {value, content};
      }
      function sequence(stop) {
        const parts = [];
        while (position < tokens.length && tokens[position][0] !== stop) {
          if (tokens[position][0] === "/" && parts.length) {
            position++;
            const top = parts.pop();
            const bottom = atom();
            parts.push({value: math("mfrac", top.content ?? top.value, bottom.content ?? bottom.value)});
          } else {
            parts.push(atom());
          }
        }
        return math("mrow", ...parts.map(part => part.value));
      }
      return sequence();
    }
    const display = math("math");
    display.setAttribute("display", "block");
    if (matrix) {
      const bracket = source.indexOf("[");
      const rows = source.slice(bracket + 1, -1).split(";").map(row =>
        math("mtr", ...row.split(",").map(cell => math("mtd", line(cell)))));
      display.append(math("mrow", line(source.slice(0, bracket)), ink("["),
        math("mtable", ...rows), ink("]")));
    } else {
      display.append(line(source));
    }
    return display;
  }

  function renderIndex() {
    const query = $("equation-search").value.trim().toLowerCase();
    const nav = $("equation-index");
    nav.replaceChildren();
    for (const row of records.values()) {
      const [id, , title, formula] = row;
      const text = ["equation " + id, title, formula, ...[...symbols(row).values()].map(symbol => symbol.meaning)].join(" ").toLowerCase();
      if (query && !query.split(/\s+/).every(word => text.includes(word))) continue;
      const link = document.createElement("a");
      link.className = "topic-link";
      link.href = "#equations/" + id;
      link.textContent = (/^\d/.test(id) ? `(${id}) ` : "") + title;
      if (id === selected) link.setAttribute("aria-current", "page");
      nav.append(link);
    }
    if (!nav.children.length) nav.textContent = "No matching equations.";
    const current = nav.querySelector("[aria-current]");
    if (current && !query) nav.scrollTop += current.getBoundingClientRect().top - nav.getBoundingClientRect().top - 12;
  }

  const node = (tag, text, className) => {
    const element = document.createElement(tag);
    if (text) element.textContent = text;
    if (className) element.className = className;
    return element;
  };
  const numbered = id => /^\d/.test(id);
  function references(parent, ids, label) {
    if (!ids.length) return;
    parent.append(node("h4", label));
    const list = node("ul", "", "equation-links");
    for (const id of ids) {
      const row = records.get(id);
      const anchor = node("a", numbered(id) ? `Eq. ${id} · ${row[2]}` : row[2]);
      anchor.href = "#equations/" + id;
      const item = node("li");
      item.append(anchor);
      list.append(item);
    }
    parent.append(list);
  }

  function erratum(number, currentFormula, note, manuscript) {
    const {kind, original, reading, source} = window.equationErrata[number];
    const section = node("section", "", "equation-erratum");
    section.append(node("h4", "Erratum"), node("p", kind, "equation-erratum-kind"));
    for (const [label, expression] of [["As printed", original],
        ["Reading used here", reading ?? (original ? currentFormula : null)]]) {
      if (!expression) continue;
      const display = node("div", "", "equation-formula");
      display.append(formulaMath(expression, symbol => symbol));
      section.append(node("h5", label), display);
    }
    const reference = manuscript.cloneNode(true);
    if (source) {
      reference.href = source;
      reference.textContent = "See supplementary Figure S3";
    }
    section.append(node("p", note), reference);
    return section;
  }

  window.renderEquation = id => {
    const data = records.get(id) ?? records.values().next().value;
    const [number, page, title, formula, parents, explanation, note] = data;
    selected = number;
    $("equations-tab").href = "#equations/" + number;
    renderIndex();
    const detail = $("equation-detail");
    const glossary = $("equation-symbols");
    const symbolMap = symbols(data);
    const label = numbered(number) ? `Equation ${number}` : "Supporting equation";
    const figure = node("div", "", "equation-formula");
    figure.setAttribute("aria-label", `${label} formula`);
    glossary.replaceChildren();
    for (const {base, index, meaning, key} of symbolMap.values()) {
      const dt = node("dt");
      dt.append(math("math", ink(base, index)));
      const dd = node("dd", meaning);
      const group = node("div");
      group.id = "equation-symbol-" + key;
      group.append(dt, dd);
      glossary.append(group);
    }
    figure.append(formulaMath(formula, symbol => symbol, ["35", "six-demes"].includes(number)));
    const manuscript = node("a", `${label} in the manuscript · page ${page}`);
    manuscript.href = `materials/fstat_copyeditor.pdf#page=${page}`;
    detail.replaceChildren(node("p", label, "equation-number"), node("h3", title),
      figure, node("h4", "How I derive it"), node("p", explanation));
    if (window.equationErrata[number]) detail.append(erratum(number, formula, note, manuscript));
    else if (note) detail.append(node("p", note, "equation-note"));
    references(detail, parents, "Starting points");
    if (!parents.length) detail.append(node("p", "I start from a definition or a model assumption stated above.", "equation-basis"));
    const next = window.equations.filter(row => row[4].includes(number)).map(row => row[0]);
    references(detail, next, "Where I use it");
    detail.append(manuscript);
  };

  $("equation-search").addEventListener("input", renderIndex);
})();
