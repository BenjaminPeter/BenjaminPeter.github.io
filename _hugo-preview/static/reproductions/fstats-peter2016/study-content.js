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

  const asLink = ([label, href]) => ({label, href});
  const voices = {
    drift: ["I express genetic drift in terms of frequency variance, heterozygosity loss, and coalescence.", "I want a measure of drift that I can interpret both from allele frequencies and from the histories of sampled lineages."],
    paths: ["I can read shared drift from population paths or from internal branches in gene genealogies.", "I want to identify the particular branch or ancestry path that makes the statistic large, small, or negative."],
    treeness: ["I use ordered quartet contrasts to examine whether distances fit an additive tree.", "I want to distinguish an internal edge from a contrast that should vanish under a population tree."],
    divergence: ["I relate outgroup F₃ to divergence, and compare it with mean pairwise differences.", "I want to find the closest relative of a focal population without having to reconstruct its whole history."],
    "negative-f3": ["I show when an admixture pulse can make F₃ negative.", "I want to know when a mixture signal outweighs the drift that occurred afterward."],
    mixture: ["I use two ratios to estimate the mixture fraction in a simple admixture graph.", "I want to estimate the magnitude of a mixture and see when pairwise differences can replace the quartet statistic."],
    "population-structure": ["I show that population structure can change the same statistics I use to test admixture.", "I want to understand which patterns can be produced by structured migration without a discrete pulse."],
  };
  const eqIds = {drift: "1", paths: "18", treeness: "26", divergence: "21",
    "negative-f3": "22", mixture: "29", "population-structure": "35"};
  const sections = [
    ["abstract", "Abstract", ["drift"]],
    ["introduction", "Introduction", ["treeness"]],
    ["results", "Methods and Results", ["paths", "divergence", "negative-f3", "mixture"]],
    ["discussion", "Discussion", ["population-structure"]],
  ];
  const original = Object.fromEntries(passages.map(([heading, page, text, id]) =>
    [id, {heading, page, text, id, claims: [id], equations: [eqIds[id]]}]));
  window.originalPaper = sections.map(([id, title, claimIds]) => ({
    id, title, groups: claimIds.map(key => ({
      title: original[key].heading === title ? null : original[key].heading,
      passages: [original[key]],
    })),
  }));
  const assumptions = {};
  const methods = {};
  const evidence = {};
  const makeClaim = claim => {
    const {id} = claim;
    const source = {label: `Copyedited manuscript · p. ${original[id].page}`, href: manuscript(original[id].page)};
    const formula = {label: `Equation ${eqIds[id]} and its derivation`, href: `#equations/${eqIds[id]}`};
    const limitations = {
      divergence: "My published comparison uses an error procedure whose full implementation is unavailable. The reconstructed error process reverses the reported ranking across 11 seeds.",
      "negative-f3": "The simulated mean crosses at the predicted mixture fraction. The regenerated distribution is wider than the manuscript artwork.",
      mixture: "The original method for pooling regions is unspecified. Pooling 100 regions per estimate is a sensitivity check.",
      "population-structure": "The stepping-stone F₄ coefficients depend on the stated deme grouping and the ordering of the contrast. The recomputed coefficients differ from the artwork.",
    };
    assumptions[id] = {title: "Conditions for this result", why: claim.assumptions, status: "Model assumptions and reproduction choices", source: formula};
    methods[id] = {title: "Follow the derivation and the reproduction",
      steps: [`I start with the assumptions described in Equation ${eqIds[id]}.`, "I compare the resulting contrast with the linked figure and its underlying calculation."],
      sources: [formula, {label: "Methods and comparisons", href: material + "replication-record.md"}]};
    const sources = claim.links.map(asLink);
    sources.push(formula, ...claim.figures.map(figure => ({figure, label: `Figure ${figure}`, href: `#${figure}`})));
    evidence[id] = {title: claim.status, origin: "Manuscript and independent reproduction", observation: claim.evidence, method: id, sources};
    return {
      id, title: claim.title, text: voices[id][0], motivation: voices[id][1], kind: claim.status,
      source, assumptions: [id], evidence: [{id, role: "Supports or qualifies the claim", reason: claim.connections}],
      figures: Object.fromEntries(claim.figures.map(figure => [figure, ["Associated figure"]])), gap: limitations[id],
    };
  };
  const byId = Object.fromEntries(claims.map(claim => [claim.id, makeClaim(claim)]));
  window.paper = {
    sections: sections.map(([id, title, claimIds]) => ({id, title, groups: claimIds.map(key => ({
      title: byId[key].title, claims: [byId[key]],
    }))})),
    claimLinks: relationships.map(([from, to, forward, reverse]) => ({
      from, to, forward, reverse, explanation: claims.find(claim => claim.id === from).connections,
    })),
    assumptions, evidence, methods,
    bibliography: {label: "Copyedited manuscript and references", href: manuscript(16)},
    doi: {label: "Published article", href: "https://doi.org/10.1534/genetics.115.183913"},
  };
  const figureEquation = {"1":"19","2":"20b","3":"8a","4":"18","5":"21","6":"29","7":"35",S1:"1",S2:"23",S3:"28"};
  const replica = id => `${material}figures/${id}-rerun.png`;
  window.ATLAS = figures.map(([id, title, setup, method, differences, explorer, , page]) => ({
    id, title, kind: id === "5" ? "Simulation results" : "Analytical or schematic figure",
    summary: setup, publishedMethod: setup, method: id === "5" ? "I compare three simulation designs. " +
      figure5Panels.map(([panel, , m, d]) => `${panel}. ${m} ${d}`).join(" ") : method,
    note: differences, explorer: explorer.slice(1),
    original: id.startsWith("S") ? supplement + "#page=" + (id === "S3" ? 2 : 1) : manuscript(page),
    replica: replica(id),
    command: id === "5" ? "python replication/audit.py\npython reproduce.py --seed 2016 --replicates-a 100 --replicates-bc 200"
      : "python replication/render_schematics.py --out rendered-figures",
    resources: [
      {label: `Equation ${figureEquation[id]}`, href: `#equations/${figureEquation[id]}`},
      {label: "Rendering code", href: material + (id === "5" ? "audit.py" : "render_schematics.py")},
      ...(id === "5" ? figure5Panels.flatMap(([, , , , links]) => links.map(asLink)) : []),
      ...(id === "7" ? [{label: "Model contrasts", href: results("model-checks.json")}] : []),
    ],
  }));
  window.FIGURE_LEGENDS = Object.fromEntries(figures.map(([id, , original, method, note]) =>
    [id, {original, replica: method, note: ""}]));
  window.PAPER_OVERVIEW = {
    summary: "Shared patterns in DNA can test whether populations split or mixed, but those patterns are easy to misread when populations are divided into local groups. This paper explains what the tests tell us about population family trees and where those interpretations break down. It also recommends a simpler measure for estimating population divergence: how much DNA differs between pairs of individuals from different populations.",
    landing: {
      "representative": {"number": "1", "src": "materials/figures/1-rerun.png", "alt": "Two branching diagrams show a population tree and a related history that also includes mixing between branches.", "caption": "A simple tree records splits. When populations also mix, some genetic similarities follow more than one route through their history.", "credit": "Companion reconstruction of Peter (2016), Figure 1.", "width": 1500, "height": 600},
      "headlines": {
        "drift": "Chance leaves a measurable mark in DNA",
        "treeness": "DNA can test a family tree for populations",
        "negative-f3": "Mixing can leave a telltale signal",
        "mixture": "DNA can estimate how much mixing occurred",
        "population-structure": "Long-term separation can complicate the story"
      },
      "findings": {
        "drift": "Different ways of describing random genetic change can tell the same story under the model.",
        "treeness": "Some comparisons reveal when a simple history of splits cannot explain the observed relationships.",
        "negative-f3": "Under certain conditions a DNA comparison can reveal mixing, even when the source populations are no longer available to sample.",
        "mixture": "Two comparisons can estimate ancestry proportions when the assumed family relationships hold.",
        "population-structure": "A population spread across connected groups can produce signals that look like mixing. The geographic history matters."
      },
      "discussion": {
        "scope": "Sources checked November 29, 2026: Altmetric, the paper title and DOI in scholarly search, and linked citing papers. This search surfaced the follow-up work below and no direct journal commentary.",
        "entries": [
          {
            "type": "Methodological follow-up",
            "title": "Maier et al. (2023) · eLife",
            "text": "The authors fit many alternative population histories to the same DNA summaries. They show that several very different histories can fit about as well, putting the earlier interpretation of those summaries into practice.",
            "link": {
              "label": "Read the paper",
              "href": "https://doi.org/10.7554/eLife.85492"
            }
          },
          {
            "type": "Extension of the statistics",
            "title": "Unbiased estimates in related samples · Genetics",
            "text": "This work shows how to estimate the same population comparisons when sampled individuals are related or inbred.",
            "link": {
              "label": "Read the paper",
              "href": "https://doi.org/10.1093/genetics/iyab090"
            }
          }
        ],
        "sources": [
          {
            "label": "Reproduction record",
            "href": "materials/replication-record.md"
          }
        ]
      }
    },
    topics: claims.map(claim => ({
      id: claim.id, short: claim.title, title: claim.title, takeaway: voices[claim.id][0], figures: claim.figures,
      sections: [{label: "Result", original: {text: voices[claim.id][1], links: [{label: "Annotated claim", href: "#claim-" + claim.id}]},
        replica: {text: claim.evidence, links: [{label: "Equation derivation", href: "#equations/" + eqIds[claim.id]}]}}],
    })),
  };
  const add = (parent, tag, text) => {
    const item = document.createElement(tag);
    item.textContent = text;
    parent.append(item);
    return item;
  };
  window.renderStudyReference = (view, selection) => {
    const tables = view === "tables";
    const target = document.getElementById(tables ? "table-detail" : "background-main");
    const index = document.getElementById(tables ? "tables-index" : "background-index");
    const entries = tables ? [
      ["statistics", "Table 1 · Summary of equations", "I express the three F-statistics using allele frequencies, F₂ contrasts, and coalescence times.", "Table 1 in the manuscript", manuscript(3)],
      ["simulation", "Figure 5 · Simulation comparisons", "I compare divergence by outgroup F₃ and pairwise differences, then examine two approaches to estimating admixture.", "Numerical diagnostics", results("metrics.json")],
      ["structure", "Figure 7 · Population structure contrasts", "I compare the expected statistics across panmixia, admixture, and migration models.", "Model outputs", results("model-checks.json")],
    ] : [
      ["data", "Manuscript and data", "The original article and supplement provide the equations, figures, and simulation settings. The bundled banks contain the regenerated replicates.", "Supporting information", supplement],
      ["references", "References", "I build on earlier work in population genetics, coalescent theory, and phylogenetic distances. The manuscript lists those citations.", "Manuscript bibliography", manuscript(16)],
    ];
    const chosen = entries.find(([id]) => id === selection) ?? entries.find(([id]) =>
      id === ({divergence: "simulation", "negative-f3": "simulation", mixture: "simulation", "population-structure": "structure"})[selection]) ?? entries[0];
    index.replaceChildren();
    for (const [id, title] of entries) {
      const link = add(index, "a", title);
      link.className = "topic-link";
      link.href = `#${view}/${id}`;
      if (id === chosen[0]) link.setAttribute("aria-current", "page");
    }
    target.replaceChildren();
    add(target, "h3", chosen[1]);
    add(target, "p", chosen[2]);
    add(target, "a", chosen[3]).href = chosen[4];
    if (tables && chosen[0] === "statistics") {
      const list = add(target, "ul", "");
      for (const [label, numbers] of [["F₂", ["1","16","17"]], ["F₃", ["20a","20b","20c"]], ["F₄", ["24a","24b","24c"]]]) {
        const row = add(list, "li", label + " ");
        for (const number of numbers) {
          add(row, "a", `Eq. ${number}`).href = "#equations/" + number;
          row.append("  ");
        }
      }
    }
  };
})();
