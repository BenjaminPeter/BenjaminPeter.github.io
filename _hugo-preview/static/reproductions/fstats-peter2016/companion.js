(() => {
  const material = "materials/";
  const manuscript = page => `${material}fstat_copyeditor.pdf#page=${page}`;
  const supplement = `${material}supplementary_material.pdf`;
  const results = file => `${material}results/${file}`;
  const claims = [
    {
      id: "drift", title: "Drift has equivalent frequency and coalescent interpretations", status: "Derivation checked",
      motivation: "Tie the squared frequency difference to the processes that produce it.",
      assumptions: "The drift identity conditions on the ancestral frequency. The coalescent conversion assumes neutral sites and the mutation-rate convention used in the paper.",
      evidence: "Table 1 and Equations 1–17 lead from allele-frequency contrasts to variance, heterozygosity loss, and coalescence times. The frequency and drift controls evaluate the identities directly.",
      connections: "The coalescent form supplies the pairwise terms used to analyze population structure.",
      figures: ["3", "4"], links: [["Manuscript, page 4", manuscript(4)], ["Frequency and drift controls", "#statistics"]],
    },
    {
      id: "paths", title: "Shared drift can be read from population paths or gene genealogies", status: "Derivation checked",
      motivation: "Locate where each population contrast gets its drift signal.",
      assumptions: "A population tree assigns unique paths. Admixture paths require weights for the ancestry choices. Gene-tree contrasts use the stipulated arrangement of sampled lineages.",
      evidence: "Express frequencies as sums of drift increments along paths. Multiplying two signed differences keeps the shared-edge terms in expectation. The coalescent form then shows why terminal branches cancel and which internal branches contribute.",
      connections: "These path contrasts support both the treeness tests and the sign condition for admixture F₃.",
      figures: ["1", "2", "4", "S1", "S2", "S3"], links: [["Manuscript, page 7", manuscript(7)], ["Path and genealogy explorer", "#paths"]],
    },
    {
      id: "treeness", title: "Quartet contrasts test additive tree structure", status: "Derivation checked with scope qualifications",
      motivation: "Determine when four populations are consistent with a tree and when a quartet carries a directional asymmetry.",
      assumptions: "Use an additive tree metric and check the ordering that makes the two largest pair sums tie. Rank applications use the paper’s disjoint reference and test groups.",
      evidence: "Equations 24–26 express F₄ as a contrast of pairwise distances. Figure 6A illustrates the rank application. Under a symmetric quartet the two discordant site patterns have equal expectations, which makes the test contrast and D vanish.",
      connections: "This symmetry is broken by some models of population structure. A different quartet contrast supplies the admixture ratio.",
      figures: ["2", "6", "S3"], links: [["Manuscript, page 11", manuscript(11)], ["Quartet, D, and rank controls", "#applications"]],
    },
    {
      id: "divergence", title: "Pairwise differences and outgroup F₃ track divergence", status: "Theory checked · Error comparison discrepant",
      motivation: "Estimate which population is closest to a focal group.",
      assumptions: "The theoretical relationship requires a true outgroup and constant outgroup coalescence terms across the panel. The rerun reconstructs sequencing errors using seeded population rates, allele flips, and added singletons.",
      evidence: "Equation 21 leaves one panel-specific coalescence term. The clean rerun gives R² of 0.986 for inverted F₃ and 0.995 for pairwise differences. With reconstructed errors, the values are 0.927 and 0.166. The paper reports 0.73 and 0.90. The ranking reverses in all 11 reconstructed-error seeds.",
      connections: "This result qualifies the article’s practical preference for pairwise differences under sequencing error. The ranking is conditional on the observation model.",
      figures: ["5"], links: [["Manuscript, page 9", manuscript(9)], ["Seed sensitivity", results("figure5a-seeds.csv")], ["Raghavan et al.", "https://doi.org/10.1038/nature12736"]],
    },
    {
      id: "negative-f3", title: "Admixture can make F₃ negative", status: "Sign change reproduced",
      motivation: "Determine when admixture outweighs subsequent drift in the target.",
      assumptions: "The simple model imposes one pulse. The expected statistic accounts for the period when its lineages remain in separate sources and for coalescence before the pulse.",
      evidence: "Equation 22 predicts the sign. With 200 simulations per mixture fraction, both the predicted and simulated mean cross below zero at 0.075 on the grid. The reproduced distributions are wider than the archived boxes.",
      connections: "The signed-path account explains the negative contribution. The hierarchical stepping stone illustrates another way to produce a negative F₃.",
      figures: ["2", "5", "7", "S2"], links: [["Manuscript, page 9", manuscript(9)], ["Figure 5B output", results("figure5b.csv")], ["Patterson et al.", "https://doi.org/10.1534/genetics.112.145037"]],
    },
    {
      id: "mixture", title: "Two ratios can estimate an admixture proportion", status: "Error scale recovered with pooling",
      motivation: "Estimate the mixture fraction and compare the attainable error of the two estimators.",
      assumptions: "The simple mixture uses the source and reference placements in Figure 6. Converting to the pairwise-difference ratio uses contemporaneous samples and the outgroup relationship in the derivation.",
      evidence: "Equations 29–31 cancel shared terms. Mean errors for single-region estimates were 0.680 and 0.924. Pooling 100 regions per estimate brought these to 0.0207 and 0.0186, close to the plotted scale. The original region aggregation is unspecified.",
      connections: "A valid quartet contrast supplies the denominator. Small denominators help explain the instability in the one-region rerun.",
      figures: ["5", "6"], links: [["Manuscript, page 11", manuscript(11)], ["One-region errors", results("figure5c-single.csv")], ["Pooled errors", results("figure5c-pooled.csv")]],
    },
    {
      id: "population-structure", title: "Population structure can change the admixture contrasts", status: "Qualitative results checked · Coefficients differ",
      motivation: "Identify demographic structures that can produce a signal usually attributed to admixture.",
      assumptions: "The first-meeting calculation uses the paper’s common-lag simplification. The full coalescent retains same-deme states. Explicit deme grouping matters for the hierarchical line.",
      evidence: "Expected pairwise times give zero F₄ under the symmetric island examples, nonzero F₄ on the finite line, and negative F₃ in the hierarchical example. Two stepping-stone F₄ coefficients differ from the archive artwork.",
      connections: "This qualifies the treeness and admixture tests by identifying alternative demographic explanations.",
      figures: ["7"], links: [["Manuscript, page 13", manuscript(13)], ["Numerical model checks", results("model-checks.json")], ["Green et al.", "https://doi.org/10.1126/science.1188021"]],
    },
  ];

  const figures = [
    ["1", "Population phylogeny and admixture graph", "Sketches models with tree branches and ancestry edges.", "The path explorer evaluates signed edge overlaps on editable schematic geometry.", "Schematic geometry uses illustrative edge lengths.", "#paths", "Path explorer", 2],
    ["2", "Interpretation of F-statistics", "Compares population branches, path overlap, and internal gene-tree branches.", "Switch among tree, admixture graph, and gene topology in the path explorer.", "The interactive examples expose individual terms using editable illustrative inputs.", "#paths", "Path explorer", 3],
    ["3", "Measures of genetic drift", "Relates allele frequency variance, heterozygosity loss, and coalescence in one population.", "Evaluate the conditional drift identities while changing the ancestral frequency and coalescence probability.", "The variables are editable model inputs. The original sketch provides the reference artwork.", "#statistics", "Drift controls", 5],
    ["4", "F₂ in individual genealogies", "Tracks internal branch contributions in concordant and discordant gene trees.", "Select a quartet arrangement and inspect signed branch contributions.", "Interactive branch lengths are illustrative.", "#paths", "Genealogy explorer", 7],
    ["5", "Simulation results", "Compares divergence statistics, an admixture F₃ prediction, and two mixture estimators.", "The plots summarize independently regenerated msprime replicates under the archive’s demographic commands.", "The 5A error process is reconstructed. The 5B sign change agrees and the dispersion differs. The 5C error scale agrees in the pooled sensitivity run.", "#simulation", "Interactive rerun", 10],
    ["6", "Applications of F₄", "Illustrates the rank test and the quartet model for a mixture ratio.", "The quartet and mixture controls evaluate the equations on explicit user-adjustable inputs.", "Rank examples use disjoint contrasts. Figure 5C provides the numerical estimator comparison.", "#applications", "Quartet and mixture controls", 12],
    ["7", "Expectations under population structure", "Lists expected F₃ and F₄ for seven demographic models.", "Compute pairwise coalescence or first-meeting times, then apply the F₃ and F₄ contrasts.", "The four-deme F₄ coefficient is −1/(7M) versus the archived −8/(7M). The six-deme F₄ contrast is −14/(55M) for the text grouping, opposite the archived sign.", "#structure", "Population structure explorer", 14],
    ["S1", "Path interpretation of F₂", "Weights possible ancestry-path pairs across an admixture edge.", "The graph explorer computes weighted signed overlaps at the selected ancestry fraction.", "The caption reverses the edge associated with α². The explorer uses the explicit edge probabilities.", "#paths", "Admixture graph explorer", 18],
    ["S2", "F₃ conditioned on the gene tree", "Shows supporting and discordant internal branches contributing to F₃.", "Use the quartet topology controls to inspect how the internal branch enters the contrast.", "Editable branch geometry illustrates the sign accounting.", "#paths", "Genealogy explorer", 18],
    ["S3", "F₄ conditioned on the gene tree", "Shows the cancellation on a concordant tree and opposite signs on the discordant arrangements.", "Count internal-edge crossings for the Eq. 24c contrast on all three quartet splits.", "The equation printed in S3 is the negative of Eq. 24c. With Eq. 24c, the AC|BD split contributes +2 and AD|BC contributes −2 in the doubled contrast. All terminal terms cancel.", "#paths", "Genealogy explorer", 19],
  ];

  const passages = [
    ["Abstract", 1, "Many questions about human genetic history can be addressed by examining the patterns of shared genetic variation between sets of populations.", "drift", "The definitions separate the model’s drift indices from their estimates at sampled sites."],
    ["Introduction", 1, "Most applications of the F-statistic-framework can be phrased in terms of the following six questions:", "treeness", "The first question concerns whether populations are related in a tree-like fashion."],
    ["Methods and Results · F₃ and tree metrics", 8, "If F₂ in Equation 20b is generalized to an arbitrary tree metric, Equation 20b is known as the Gromov product", "paths", "The claim record follows this distance identity through path overlap and the quartet tests."],
    ["Methods and Results · Outgroup F₃", 9, "This measures the shared drift (or shared branch) of U with the populations from the panel, and high F₃-values imply close relatedness.", "divergence", "Equation 21 gives the connection to pairwise differences. The seed experiment tests the reported ranking under a reconstructed observation process."],
    ["Methods and Results · F₃ admixture test", 9, "I performed a small simulation study to test the accuracy of Equation 22.", "negative-f3", "The rerun compares the simulated and predicted signs across the published mixture grid."],
    ["Methods and Results · Admixture proportion", 11, "Both estimators perform very well, but (31) performs slightly better in cases where the admixture proportion is low.", "mixture", "The scale of the estimator errors depends strongly on how many regions enter each ratio."],
    ["Discussion", 13, "There are three main ways to interpret F-statistics:", "population-structure", "The discussion applies all three interpretations to cases where the demographic history departs from a tree."],
  ];

  const figure5Panels = [
    ["5A", "100 replicates, 466 chromosomes, ten splits, error rates from 0 to 0.05.",
      "Finite-sample-corrected outgroup F₃ and between-population differences. Eleven seeds vary the simulation and population error draws.",
      "Reconstructed errors reverse the reported ranking across all seeds.",
      [["Clean counts", results("figure5a-clean.csv")], ["Error counts", results("figure5a-errors.csv")], ["Seed sensitivity", results("figure5a-seeds.csv")]]],
    ["5B", "301 chromosomes and mixture fractions 0 to 0.5 by 0.025. The prose specifies 200 datasets per fraction.",
      "Use 200 datasets per fraction and compare F₃ per segregating site with the analytical curve.",
      "Both means fall below zero at 0.075. Reproduced interquartile ranges are wider.",
      [["Figure 5B values", results("figure5b.csv")]]],
    ["5C", "501 chromosomes, a recombining 10,000-site region, and mixture fractions 0 to 1 by 0.1.",
      "Use 200 one-region estimates per fraction. The sensitivity run uses 24 estimates per fraction, each pooling 100 regions before division.",
      "Pooled mean errors of 0.0207 and 0.0186 recover the order of magnitude. The original batching is unspecified.",
      [["Single-region values", results("figure5c-single.csv")], ["Pooled values", results("figure5c-pooled.csv")]]],
  ];
  const relationships = [
    ["drift", "population-structure", "Applied to", "Uses the coalescent interpretation from"],
    ["paths", "treeness", "Supports", "Uses the path interpretation from"],
    ["paths", "negative-f3", "Explains the internal branches in", "Uses the signed-path interpretation from"],
    ["treeness", "mixture", "Supplies the quartet contrast in", "Builds on"],
    ["population-structure", "treeness", "Qualifies", "Has an alternative explanation in"],
    ["population-structure", "negative-f3", "Qualifies", "Has an alternative explanation in"],
  ];

  const node = (tag, text) => {
    const element = document.createElement(tag);
    if (text) element.textContent = text;
    return element;
  };
  const link = (label, href) => Object.assign(node("a", label), {href});
  const links = entries => {
    const paragraph = node("p");
    paragraph.className = "record-links";
    paragraph.append(...entries.map(([label, href]) => link(label, href)));
    return paragraph;
  };
  const fields = entries => {
    const list = node("dl");
    list.className = "record-fields";
    for (const [label, explanation] of entries) list.append(node("dt", label), node("dd", explanation));
    return list;
  };

  const claimContainer = document.getElementById("claims");
  const search = document.getElementById("claim-search");
  for (const claim of claims) {
    const card = node("details");
    card.id = `claim-${claim.id}`;
    card.className = "companion-record";
    const summary = node("summary", claim.title);
    summary.append(node("small", claim.status));
    const record = fields([["Motivation", claim.motivation], ["Assumptions", claim.assumptions],
      ["Evidence", claim.evidence], ["Connections", claim.connections]]);
    const related = [];
    for (const [first, second, forward, backward] of relationships) {
      if (claim.id !== first && claim.id !== second) continue;
      const other = claims.find(candidate => candidate.id === (claim.id === first ? second : first));
      const relation = claim.id === first ? forward : backward;
      related.push([`${relation} ${other.title.toLowerCase()}`, `#claim-${other.id}`]);
    }
    if (related.length) record.lastElementChild.append(links(related));
    card.append(summary, record,
    links([...claim.links, ...claim.figures.map(id => [`Compare Figure ${id}`, `#figure-${id}`])]));
    card.addEventListener("click", event => {
      const comparison = event.target.closest('a[href^="#figure-"]');
      if (!comparison || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      const back = document.querySelector(`${comparison.hash} .return-to-claim`);
      if (!back) return;
      back.href = `#claim-${claim.id}`;
      back.hidden = false;
    });
    claimContainer.append(card);
  }
  search.addEventListener("input", event => {
    const term = event.target.value.trim().toLowerCase();
    for (const card of claimContainer.children) card.hidden = !card.textContent.toLowerCase().includes(term);
    document.getElementById("claim-empty").hidden = [...claimContainer.children].some(card => !card.hidden);
  });

  const paper = document.getElementById("paper-passages");
  const reader = document.getElementById("manuscript-reader");
  reader.addEventListener("toggle", () => {
    if (!reader.open || reader.querySelector("iframe")) return;
    const frame = node("iframe");
    frame.title = "Complete copyedited manuscript";
    frame.src = manuscript(1);
    reader.append(frame);
  });
  for (const [heading, page, quote, id, annotation] of passages) {
    const entry = node("article");
    entry.className = "passage";
    entry.append(node("h3", heading), node("blockquote", quote), node("p", annotation),
      links([["Read in manuscript", manuscript(page)], ["View claim and evidence", `#claim-${id}`]]));
    paper.append(entry);
  }

  const figureIndex = document.getElementById("figure-index");
  const figureRecords = document.getElementById("figure-records");
  const viewer = document.getElementById("artwork-view");
  const full = document.getElementById("artwork-full");
  const zoom = document.getElementById("artwork-zoom");
  let opener;
  zoom.oninput = () => { full.style.width = `${zoom.value}%`; };
  document.getElementById("artwork-close").onclick = () => viewer.close();
  viewer.onclose = () => opener?.focus();

  function artwork(url, caption) {
    const figure = node("figure");
    const image = Object.assign(node("img"), {src: url, alt: caption, loading: "lazy"});
    const button = node("button");
    button.className = "artwork-button";
    button.setAttribute("aria-label", `Zoom ${caption}`);
    button.append(image);
    button.onclick = () => {
      opener = button;
      full.src = url;
      full.alt = caption;
      zoom.value = 100;
      zoom.oninput();
      document.getElementById("artwork-title").textContent = caption;
      viewer.showModal();
      document.getElementById("artwork-close").focus();
    };
    figure.append(button, node("figcaption", caption));
    return figure;
  }

  for (const [id, title, setup, method, differences, interactive, action, page] of figures) {
    figureIndex.append(link(`Figure ${id}`, `#figure-${id}`));
    const card = node("details");
    card.id = `figure-${id}`;
    card.className = "companion-record";
    card.open = id === "5";
    const summary = node("summary", `Figure ${id} · ${title}`);
    const grid = node("div");
    grid.className = "artwork-grid two-up";
    grid.append(artwork(`${material}figures/${id}.png`, `Figure ${id} · Manuscript artwork`));
    const renderType = id === "5" ? "Independent simulation rerun" :
      ["1", "2", "S1"].includes(id) ? "Schematic reconstruction" : "Analytical reconstruction";
    grid.append(artwork(`${material}figures/${id}-rerun.png`, `Figure ${id} · ${renderType}`));
    const back = link("Return to claim", "#overview");
    back.className = "return-to-claim";
    back.hidden = true;
    card.append(summary, back, grid, links([[action, interactive],
      [id.startsWith("S") ? "Supporting material" : "Manuscript figure",
        id.startsWith("S") ? `${supplement}#page=${id === "S3" ? 2 : 1}` : manuscript(page)]]));
    const record = node("details");
    record.append(node("summary", "How it was made"),
      fields([["Published setup", setup], ["Implemented method", method], ["Differences", differences]]));
    if (id === "5") {
      for (const [panel, pSetup, pMethod, pDiff, pLinks] of figure5Panels) {
        record.append(node("h4", `Panel ${panel}`),
          fields([["Published setup", pSetup], ["Implemented method", pMethod], ["Agreement and differences", pDiff]]),
          links(pLinks));
      }
      record.append(fields([["Render saved results", "python replication/audit.py"],
        ["Simulate new replicates", "python reproduce.py --seed 2016 --replicates-a 100 --replicates-bc 200"]]),
        links([["Simulation code", `${material}reproduce.py`], ["Plotting code", `${material}audit.py`],
          ["All settings and rerun commands", `${material}replication-record.md`]]));
    } else {
      record.append(fields([["Render deterministic figures", "python replication/render_schematics.py --out rendered-figures"]]),
        links([["Figure rendering source", `${material}render_schematics.py`],
          ["Calculation checks", `${material}figures/schematic-checks.json`]]));
    }
    if (id === "7") {
      record.append(fields([["Recompute model outputs", "node replication/check-models.mjs > replication/results/model-checks.json"]]),
        links([["Model results", results("model-checks.json")], ["Check code", `${material}check-models.mjs`]]));
    }
    card.append(record, node("h4", "Linked claims"),
      links(claims.filter(claim => claim.figures.includes(id)).map(claim => [claim.title, `#claim-${claim.id}`])));
    figureRecords.append(card);
  }
  if (/\/reproductions\/fstats-peter2016\/(index\.html)?$/.test(location.pathname) && location.protocol !== "file:") {
    document.getElementById("lab-home").href = "../../";
    document.getElementById("lab-reproductions").hidden = false;
    document.getElementById("workflow-download").href = "workflow.zip";
  }

  function revealRecord() {
    const target = document.getElementById(location.hash.slice(1));
    if (!(target instanceof HTMLDetailsElement) || !target.classList.contains("companion-record")) return;
    if (target.hidden) {
      search.value = "";
      search.dispatchEvent(new Event("input"));
    }
    target.open = true;
    requestAnimationFrame(() => target.scrollIntoView({block: "start"}));
  }
  window.addEventListener("hashchange", revealRecord);
  revealRecord();
  for (const navigationLink of document.querySelectorAll(".companion-nav a")) {
    navigationLink.addEventListener("click", event => {
      if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      requestAnimationFrame(() => navigationLink.focus({preventScroll: true}));
    });
  }
  if (location.protocol === "file:") document.getElementById("companion-download").hidden = true;
})();
