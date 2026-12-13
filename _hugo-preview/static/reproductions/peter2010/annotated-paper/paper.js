// The reading edition is entirely authored here. The reader works from stable identifiers.
(() => {
  const research = "research/";
  const run = globalThis.REPRODUCTION_RUN ?? {};
  const pdf = research + "references/peter-wegmann-excoffier-2010.pdf";
  const paperLink = (page, label = "Published paper") => ({
    label: `${label} · p. ${page}`, href: `${pdf}#page=${page - 4647}`,
  });
  const link = (label, href) => ({ label, href });
  const figure = (number, page) => ({
    figure: number,
    label: `Published Figure ${number}`,
    href: page ? paperLink(page).href : `${research}original_supplement/figs${number.slice(1)}.pdf`,
    image: `assets/original/${number}.png`,
  });
  const replica = (number, csv) => [
    {
      figure: number,
      label: `Reproduced Figure ${number}`,
      href: `assets/replicate/${number}.png`,
      image: `assets/replicate/${number}.png`,
    },
    ...(csv ? [link("Reproduction CSV", `${research}figures/${csv}`)] : []),
  ];
  const scripts = link("Authors’ archived scripts and example", research + "references/psc-vs-rfi.zip");
  const port = link("Reproduction methods and limitations", research + "README.md");
  const code = (file) => link(`Reproduction code · ${file}`, research + file);
  const supplement = link("Published supplement · methods and legends", research + "original_supplement/mec_4783_sm_supplementarymaterial.doc");
  const tableS1 = link("Published Table S1", research + "original_supplement/mec_4783_sm_tables1.doc");
  const becquet = link("Becquet et al. (2007) · source study", research + "references/becquet-2007.pdf");
  const sourceGenotypes = link("Becquet et al. · genotype data", research + "references/becquet-2007-genotypes.txt");
  const markerTable = link("Becquet et al. · marker table", research + "references/becquet-2007-marker-table.pdf");

  const method = (title, steps, sources) => ({ title, steps, sources });
  const methods = {
    background: method("Follow the citations in the introduction", [
      "Peter et al. summarize examples from the census, coalescent and bottleneck-method literature.",
      "The linked studies are source pointers for the argument. The 2010 study supplies no new data for these general background statements.",
    ], [paperLink(4648), paperLink(4649)]),
    genealogy: method("Compare lineage histories under population structure", [
      "Trace sampled lineages backward through rapid local coalescence or migration, then the slower collecting phase.",
      "Compare the resulting distribution of recent and old events with the signal expected under population size change.",
    ], [paperLink(4649), paperLink(4654), link("Nielsen & Wakeley (2001)", "https://doi.org/10.1093/genetics/158.2.885"), link("Nielsen & Beaumont (2009)", "https://doi.org/10.1111/j.1365-294x.2008.04059.x")]),
    psc: method("Define the exponential size-change model", [
      "Use a single randomly mating population. Going backward, size changes from N₀ to N₁ = aN₀ over t generations.",
      "Draw N₀ from log-uniform [100, 50,000], a from log-uniform [0.001, 1,000], and t from log-uniform [1, 1,000].",
    ], [paperLink(4650), paperLink(4652, "Table 1"), scripts]),
    rfi: method("Define the recent finite island model", [
      "Use 100 demes of 200 gene copies with symmetric migration and a shared ancestral deme of the same size at time T.",
      "Draw T from log-uniform [100, 100,000], Nm from log-uniform [0.1, 100], and the number of focal-deme individuals uniformly from the integers 0 to 25.",
    ], [paperLink(4650), paperLink(4652, "Table 1"), scripts]),
    simulation: method("Generate and summarize microsatellites", [
      "For the generic experiments simulate 25 diploid individuals and 5, 10, 20, 50, 100 or 200 unlinked loci in SIMCOAL2, with a generalized stepwise mutation model and gamma-distributed locus rates.",
      "Use Arlequin 3.12 to compute Fᵢₛ, the modified Garza–Williamson ratio M, the number of alleles and heterozygosity, and the latter two statistics’ standard deviations across loci.",
    ], [paperLink(4650), paperLink(4651), paperLink(4652, "Table 1"), scripts]),
    parameters: method("Estimate parameters with regression-adjusted ABC", [
      "Simulate one million datasets per model with parameters drawn from their priors. Rank simulations by Euclidean distance in summary space and retain the nearest 5,000 for parameter estimation.",
      "Use ABCEST2 to adjust the retained draws with local linear regression and a bounded log-tangent transformation.",
    ], [paperLink(4651), link("Beaumont et al. (2002) · ABC regression", "https://doi.org/10.1093/genetics/162.4.2025"), scripts]),
    mismatch: method("Fit PSC to simulations with known island structure", [
      "Generate two series of 20,000 RFI datasets with 200 unlinked loci each. Sample either entirely in a focal deme (S = 1) or randomly across demes (S = 0), drawing T and Nm from their priors.",
      "Fit PSC to each simulated dataset and integrate its marginal posterior below a = 1. Plot the expansion probability against T and Nm. Use 0.025 and 0.975 as the two tail cutoffs.",
    ], [paperLink(4651), paperLink(4653)]),
    recovery: method("Recover known inputs in fixed scenarios", [
      "Use 21 fixed parameter combinations across PSC and RFI. Generate 100 datasets per combination at each of 10, 50 and 200 loci.",
      "Fit the generating model with ABC, collect the modes of the marginal posteriors and compare the resulting boxplots with the true values.",
    ], [paperLink(4651), paperLink(4654), supplement]),
    coverage: method("Measure credible-region coverage against known truth", [
      "Draw 10,000 datasets with 200 loci per model from the priors. Calculate the 50%, 90% and 95% highest posterior density regions and record whether they contain each generating value.",
      "Compute aggregate coverage and group estimates into 20 bins by posterior mode to check local coverage separately for each parameter.",
    ], [paperLink(4651), paperLink(4654), supplement]),
    compare: method("Estimate relative model probabilities", [
      "Run two ABC procedures on microsatellite summaries. Beaumont’s locally fitted logistic regression predicts model probability. Pritchard’s rejection estimator uses the fraction of each model among the nearest 200 simulations.",
      "For the assignment experiment, compare estimated probabilities with known generating labels. Assign a model when its probability exceeds k and leave the dataset unresolved otherwise.",
    ], [paperLink(4651), paperLink(4652), paperLink(4655), link("Pritchard et al. (1999)", "https://doi.org/10.1093/oxfordjournals.molbev.a026091")]),
    calibrate: method("Compare estimated odds with empirical frequencies", [
      "Generate 10,000 validation datasets from each model and group them by estimated log₁₀ odds.",
      "Using odds B oriented toward RFI and equal prior odds, compare the observed fraction of RFI datasets with B/(1+B) computed from mean odds in the bin. Figure 5’s caption writes the reciprocal odds convention.",
    ], [paperLink(4652), paperLink(4655), paperLink(4656)]),
    surfaces: method("Break assignment accuracy down by generating parameters", [
      "Group correct assignment rates by the island age and migration of RFI test cases, separately by sampling scheme.",
      "For PSC, display accuracy across size ratio versus current size and versus time of change. Repeat across 10, 50 and 200 loci.",
    ], [paperLink(4657), supplement]),
    islandTest: method("Vary island geometry while holding the reference fixed", [
      "Generate test sets from island models with 50, 100 or 200 demes and varied sizes per deme.",
      "Score those sets against the standard RFI reference and compare the distributions of posterior model probabilities.",
    ], [paperLink(4657), supplement]),
    bankTest: method("Vary the size of the reference bank", [
      "Apply logistic ABC with 10,000, 100,000 and 1,000,000 reference simulations per model.",
      "Compare model probability distributions on 1,000 prior-drawn replicates per boxplot.",
    ], [paperLink(4657), supplement]),
    ablation: method("Recompute model probabilities after removing Fᵢₛ", [
      "Estimate probabilities using the standard summaries and again with Fᵢₛ omitted, across locus counts and both generating models.",
      "Compare the assignments under the same thresholds to see which cases become unresolved.",
    ], [paperLink(4657), supplement]),
    filter: method("Assemble the two observed chimpanzee samples", [
      "Start from the Becquet et al. study, choose eastern and western individuals with concordant records and genetic assignments as described by Peter et al., and analyze each sample separately.",
      "Filter non-autosomal and monomorphic loci and those with H < 0.2. Treat imperfect repeats as missing and drop loci with more than 5% missing data.",
    ], [paperLink(4652), paperLink(4653), becquet, sourceGenotypes, markerTable]),
    empirical: method("Score the two observed chimpanzee samples against customized references", [
      "Simulate one million datasets under each model for each sample. Match sample sizes and the missing allele count per locus. Customize PSC size, RFI deme and ancestral sizes, and mutation priors using the ranges described in the paper.",
      "Apply both ABC model choice procedures and visually compare the observed summaries with the closest simulations under each model.",
    ], [paperLink(4653), paperLink(4655), paperLink(4656), scripts]),
    portSampling: method("Reproduce the Figure 2 experiment at reduced scale", [
      "Simulate 300 datasets per endpoint. Fit a local ABC regression with 100 retained PSC neighbors.",
      "Compare mean inferred expansion probabilities where T > 10,000 and Nm < 1. Inspect the code and CSV for the baseline configuration.",
    ], [code("reproduce.py"), port]),
    portChoice: method("Reproduce model assignment on held-out simulations", [
      `Use ${run.reference_count ?? "the configured number of"} reference datasets and 250 test datasets per model. Use variance-standardized Euclidean distance and a ridge-stabilized logistic fit.`,
      "Compute correct, incorrect and unresolved proportions across locus counts at a grid of decision thresholds.",
    ], [code("reproduce.py"), port]),
    portSupplement: method("Recompute the relevant supplementary comparison", [
      "Use the reproduction’s simulation banks and its ABC fit. Experiment-specific sample sizes and settings are provided with each result.",
    ], [code("supplement.py"), port]),
    portCalibration: method("Reproduce calibration with smaller bins", [
      "Fix the marker count at 200 and use 500 validation datasets per model. Estimate RFI odds and bin their log₁₀ values.",
      "Compare the observed fraction of RFI holdouts with the probability implied by the mean odds in each bin.",
    ], [code("reproduce.py"), port]),
    portChimp: method("Reanalyze the publicly recoverable chimpanzee sample", [
      "Use six eastern and 49 western candidate individuals. Flag imperfect repeats from the modal allele-size remainder. Retain 158 eastern and 177 western loci.",
      "Match missing counts by locus and score each sample against 400 references per model. Use 100 random and 100 nearest simulations per model in the supplementary visual checks.",
    ], [code("chimpanzees.py"), sourceGenotypes, markerTable, port]),
    discussion: method("Trace how the authors interpret the simulations and prior studies", [
      "Compare the direction and limitations of the paper’s results with the cited studies. For proposed mechanisms, inspect the argument in the paper and the assumptions attached to it.",
    ], [paperLink(4656), paperLink(4657), paperLink(4658)]),
  };

  const evidence = (origin, title, method, observation, sources) => ({ origin, title, method, observation, sources });
  const studies = {
    census: evidence("Prior literature", "Demographic inference with census and historical data", "background",
      "The introduction cites model-based census estimation and historical records as examples of evidence with different temporal coverage.", [
        paperLink(4648), link("Besbeas et al. (2002)", "https://doi.org/10.1111/j.0006-341x.2002.00540.x"),
        link("Jackson et al. (2001)", "https://doi.org/10.1126/science.1059199"),
      ]),
    coalescent: evidence("Prior literature", "Two phases of the structured coalescent", "genealogy",
      "The cited finite-island work describes how the time distribution of coalescent events changes with structure and sampling. The paper uses it to explain why bottleneck-like signals occur.", [
        link("Nielsen & Wakeley (2001)", "https://doi.org/10.1093/genetics/158.2.885"),
        link("Nielsen & Beaumont (2009)", "https://doi.org/10.1111/j.1365-294x.2008.04059.x"),
      ]),
    markerTheory: evidence("Prior literature", "Why those summary statistics were chosen", "background",
      "The cited literature connects bottlenecks to allele loss and the ratio of allele count to range, and population subdivision to heterozygote deficits.", [
        paperLink(4651), link("Cornuet & Luikart (1996)", "https://doi.org/10.1093/genetics/144.4.2001"),
        link("Garza & Williamson (2001)", "https://doi.org/10.1046/j.1365-294x.2001.01190.x"),
        link("Wahlund (1928)", "https://doi.org/10.1111/j.1601-5223.1928.tb02483.x"),
      ]),
    pscSpec: evidence("Study design", "PSC model specification and priors", "psc", "Figure 1a and Table 1 specify the population size trajectory and parameter ranges.", [figure("1", 4650), paperLink(4652, "Table 1")]),
    rfiSpec: evidence("Study design", "RFI model specification and priors", "rfi", "Figure 1b and Table 1 define the ancestral and present-day demes, migration and sampling.", [figure("1", 4650), paperLink(4652, "Table 1")]),
    simSpec: evidence("Study design", "Microsatellite simulator and summaries", "simulation", "The methods specify how to generate genotypes and reduce them to six summaries.", [paperLink(4650), paperLink(4651)]),
    estimator: evidence("Study design", "Parameter-estimation protocol", "parameters", "The methods describe the simulation bank, retention rule and regression adjustment.", [paperLink(4651)]),
    choiceSpec: evidence("Study design", "Model-choice and threshold rules", "compare", "The two ABC methods operate on the same summaries. The assignment rule includes an unresolved category.", [paperLink(4652)]),
    figure2: evidence("Published study", "Figure 2 · size-change inference under misspecification", "mismatch",
      "For old, weakly connected islands, the single-deme and dispersed panels show opposite posterior signals. At high migration the two sampling designs give similar patterns.", [figure("2", 4653), paperLink(4654)]),
    recoveryPSC: evidence("Published study", "Figure S1 · PSC parameter recovery", "recovery",
      "The fixed scenarios show that recovery depends on t/N₀ and marker count. Figure S1 follows the supplement caption. The main text reverses S1 and S2 in its cross-references.", [figure("S1"), supplement]),
    recoveryRFI: evidence("Published study", "Figure S2 · RFI parameter recovery", "recovery",
      "Modes generally improve with more loci. Recovery of S is weaker at Nm = 30. Figure S2 follows the supplement caption. The main text reverses S1 and S2 in its cross-references.", [figure("S2"), supplement]),
    credible: evidence("Published study", "Figure S3 and Table S1 · interval coverage", "coverage",
      "The table reports below-nominal coverage for all three RFI parameters at 90% and 95%. Local bins show undercoverage for some extreme values. Island-age coverage at the nominal 50% level is 41%.", [figure("S3"), tableS1, paperLink(4654)]),
    probabilityPlots: evidence("Published study", "Figure 3 · relative probability by true model", "compare",
      "Boxplots for 1,000 replicates each compare the two estimators by true model. Model separation improves with more loci.", [figure("3", 4655)]),
    assignments: evidence("Published study", "Figure 4 · accuracy by locus count and threshold", "compare",
      "The three regions give correct, incorrect and unresolved shares of all simulations. The paper reports 89.5% and 95.1% correct at k = 0.5 for 10 and 200 loci.", [figure("4", 4655), paperLink(4654), paperLink(4657)]),
    rejection: evidence("Published study", "Figure S4 · assignment under rejection ABC", "compare",
      "Repeating the assignment sweep with rejection ABC gives similar patterns.", [figure("S4"), supplement]),
    calibration: evidence("Published study", "Figure 5 · odds calibration", "calibrate",
      "Observed proportions approximately track the expected curve. Strong PSC-favoring bins include more RFI simulations than the fitted odds predict.", [figure("5", 4656), paperLink(4655)]),
    rfiErrors: evidence("Published study", "Figure S7 · RFI classification by migration and age", "surfaces",
      "The paper identifies an old, high-migration region where RFI can be hard to assign.", [figure("S7"), supplement]),
    pscErrors: evidence("Published study", "Figure S8 · PSC classification by size and timing", "surfaces",
      "Assignment is weaker for some expansions and for some histories close to constant size.", [figure("S8"), supplement]),
    geometry: evidence("Published study", "Figure S9 · changed numbers and sizes of demes", "islandTest",
      "Posterior probability distributions shift little across these five configurations.", [figure("S9"), supplement]),
    bank: evidence("Published study", "Figure S10 · changed numbers of reference simulations", "bankTest",
      "Probability distributions look similar even when the authors use a much smaller bank.", [figure("S10"), supplement]),
    fis: evidence("Published study", "Figure S11 · full and reduced summary sets", "ablation",
      "Excluding Fᵢₛ weakens RFI probabilities and has little effect for PSC. The assignment impact is larger at k = 0.8 than at k = 0.5.", [figure("S11"), paperLink(4657), supplement]),
    samplingData: evidence("Observed inputs", "Source genotypes and published filtering rules", "filter",
      "The original analysis reports six eastern and 50 western individuals and 233 and 236 retained loci, respectively.", [becquet, sourceGenotypes, markerTable, paperLink(4653)]),
    empiricalResult: evidence("Published study", "Reported chimpanzee model probabilities", "empirical",
      "Beaumont: above 0.99 for each group. Pritchard: 0.94 east and 0.98 west. This result is reported in the article text.", [paperLink(4656, "Results · Application")]),
    empiricalFit: evidence("Published study", "Figures S5 and S6 · observed versus simulated summaries", "empirical",
      "The nearest RFI simulations cluster near observed summaries. The S5 heading identifies the eastern sample but its red-marker legend says western. S6 is the western panel.", [figure("S5"), figure("S6"), supplement]),
    empiricalPrior: evidence("Prior literature", "External analyses and the sampling record", "discussion",
      "Becquet et al. report western structure and document the samples. Peter et al. compare their findings with previous demographic interpretations and use sample origins to motivate the structure hypothesis.", [
        becquet, link("Leuenberger & Wegmann", "https://doi.org/10.1534/genetics.109.109058"),
        link("Caswell et al. (2008)", "https://doi.org/10.1371/journal.pgen.1000057"),
        link("Wegmann & Excoffier (2010)", "https://doi.org/10.1093/molbev/msq028"),
      ]),
    future: evidence("Author interpretation", "Proposed likelihood-based comparisons", "discussion",
      "The discussion proposes likelihood criteria and reversible-jump MCMC as follow-up approaches. It reports no head-to-head comparison.", [paperLink(4658)]),
    portMismatch: evidence("Reproduction", "Figure 2 · direction by sampling design", "portSampling",
      run.expansion_note ?? "The figure compares inferred expansion at 100 neighbors between the two sampling designs.", [...replica("2", "figure-2-expansion.csv"), port]),
    portAssignments: evidence("Reproduction", "Figure 4 · assignment on held-out simulations", "portChoice",
      run.assignment_note ?? "The assignment results report the shares correctly classified at 10 and 200 loci.", replica("4", "figure-4-assignments.csv")),
    portCoverage: evidence("Reproduction", "Figure S3 and Table S1 · coverage differs", "portSupplement",
      run.coverage_note ?? "The coverage table compares reproduced and published results across nominal levels.", replica("S3", "supplement/table-S1-coverage.csv")),
    portCalibration: evidence("Reproduction", "Figure 5 · reduced-scale probability calibration", "portCalibration",
      run.calibration_note ?? "The calibration bins compare observed and expected RFI fractions.", replica("5", "figure-5-calibration.csv")),
    portSurface: evidence("Reproduction", "Figure S7 · low-migration discrepancy", "portSupplement",
      run.island_note ?? "The local classification differs by sampling design at low migration.", replica("S7", "supplement/figure-S7-classification.csv")),
    portBank: evidence("Reproduction", "Figure S10 · sensitivity to reference-bank size", "portSupplement",
      run.s10_note ?? "The reproduced comparison evaluates multiple reference bank sizes at 50 loci.", replica("S10", "supplement/figure-S10-probabilities.csv")),
    portFis: evidence("Reproduction", "Figure S11 · threshold effect of omitting Fᵢₛ", "portSupplement",
      run.fis_note ?? "At a threshold of 0.8, excluding Fᵢₛ reduces correct RFI assignments at 50 loci.", replica("S11", "supplement/figure-S11-probabilities.csv")),
    portEmpirical: evidence("Reproduction", "Recomputed eastern and western probabilities", "portChimp",
      "Beaumont: 0.989 east and 0.953 west. Pritchard: 0.760 east and 0.650 west. The exact original western sample and filtering were not recovered.", [
        ...replica("S5", "chimpanzees/model-probabilities.csv"), ...replica("S6"), port,
      ]),
  };

  const assumption = (status, title, why, source) => ({ status, title, why, source });
  const explicit = (title, why, page) => assumption("Explicit in paper", title, why, paperLink(page));
  const inferred = (title, why, page) => assumption("Inferred premise", title, why, paperLink(page));
  const assumptions = {
    panmixia: explicit("Panmixia and exponential change in PSC", "The comparison attributes within-population lineage patterns to a single randomly mating population with one exponential change. Other within-population processes could shift the summaries.", 4650),
    symmetry: explicit("Identical demes and symmetric migration", "RFI is a particular form of structure with one subdivision time. Unequal demes, geographic migration or simultaneous changes in size could produce different results.", 4650),
    priors: explicit("Demographic and mutation prior ranges", "The simulated distribution of histories determines which examples the ABC procedures encounter and how often results are averaged over each part of parameter space.", 4652),
    mutation: explicit("Unlinked loci and a generalized stepwise mutation model", "Linkage or repeat dynamics outside this simulator would change the effective information and distribution of summaries.", 4650),
    summaries: inferred("Summaries retain predictive information for this model pair", "The classifier compares six summaries. Its apparent discrimination or calibration need not transfer to datasets where those summaries lose or distort model information.", 4651),
    endpoint: explicit("Sampling endpoints in the misspecification experiment", "The plotted experiment fixes either one focal deme or random sampling over the full island. Intermediate sampling can move the inferred size signal.", 4651),
    decision: explicit("Posterior assignment and tail cutoffs", "A threshold changes which datasets are called correctly assigned, incorrect or unresolved. Percentages depend on the stated cutoff.", 4652),
    relative: inferred("The two hypotheses are the comparison set", "A high relative RFI probability can coexist with a better-fitting untested model, including a structured history with size change.", 4652),
    equal: inferred("Equal model prior odds in the reported odds interpretation", "With equal model probabilities in the validation design, posterior odds and the likelihood ratio use the same scale. Other prior odds would change the posterior probability implied by the same likelihood ratio.", 4652),
    validation: inferred("Validation cases resemble the simulator and priors", "Calibration and average assignment apply to cases sampled as in the experiment. Data with unseen histories or errors could show different behavior.", 4654),
    fixed: explicit("Fixed histories and marker counts for recovery", "The recovery boxplots evaluate the chosen grid with t fixed in the PSC scenarios. Performance outside the grid is inferred from other checks.", 4651),
    diploid: explicit("Pairs of gene copies are sampled in a deme", "The Wahlund signal depends on pooling diploid individuals from differentiated groups. Alternative sampling or inbreeding changes the diagnostic value of Fᵢₛ.", 4657),
    membership: explicit("The two chimpanzee samples use record and genetic assignments", "Sample composition and geographic uncertainty affect the observed summaries, particularly if individuals were collected from distant sites.", 4652),
    missing: explicit("Simulated data match observed missing allele counts", "Matching counts by locus controls the amount of missing data. An allele-dependent missingness mechanism could still shift the summary distributions.", 4653),
    alternatives: inferred("Other causes of heterozygote deficiency matter", "High Fᵢₛ can reflect population mixture or inbreeding. The authors discuss inbreeding as an alternative; it is outside the fitted two-model comparison.", 4656),
    moreLoci: inferred("Extra loci add independent information of comparable quality", "Performance beyond 200 loci is an extrapolation. Correlated or differently ascertained markers can alter how much additional information they add.", 4657),
  };

  const edge = (id, role, reason) => ({ id, role, reason });
  const supports = (id, reason) => edge(id, "Supports", reason);
  const defines = (id, reason) => edge(id, "Documents", reason);
  const limits = (id, reason) => edge(id, "Qualifies", reason);
  const context = (id, reason) => edge(id, "Context", reason);
  const checks = (id, reason) => edge(id, "Reproduction check", reason);
  const claim = (id, title, kind, page, text, motivation, evidence, assumptions = [], gap = "") => {
    const figures = {};
    for (const { id: studyId, role } of evidence) {
      for (const source of studies[studyId].sources) {
        if (!source.figure) continue;
        const roles = figures[source.figure] ??= [];
        if (!roles.includes(role)) roles.push(role);
      }
    }
    return { id, title, kind, source: paperLink(page, "Claim in the paper"), text, motivation, evidence, figures, assumptions, gap };
  };
  const section = (id, title, groups) => ({ id, title, groups });
  const group = (title, claims) => ({ title, claims });

  const sections = [
    section("abstract", "Abstract", [
      group("The question and the answer", [
        claim("abstract-confounding", "Subdivision can mimic a bottleneck", "Background", 4648, "A sample from a subdivided population can carry a bottleneck-like genetic signal even when a size-change model is a poor description of its history.",
          "We wanted to know whether a genetic signal that looks like a bottleneck could instead arise because the population is divided into groups. If it can, the same signal points to two very different histories.", [
          supports("coalescent", "Earlier structured-coalescent work motivates the confounding mechanism."),
          supports("figure2", "The paper makes the effect visible by fitting PSC to data generated under RFI."),
        ], ["panmixia", "endpoint"]),
        claim("abstract-choice", "Model choice in simulations", "Result", 4648, "Approximate Bayesian computation distinguishes the two simulated histories in many cases. The best reported overall assignment accuracy in Figure 4 is about 95% at the 0.5 threshold.",
          "Could we tell these histories apart with the number of loci a study might actually have? By simulating both histories, we knew which model generated each dataset and could measure how often we chose correctly.", [
          supports("assignments", "The underlying result is 95.1% correct at 200 loci, pooled over simulated datasets from both models."),
          checks("portAssignments", "The local run obtains a similar pooled percentage."),
        ], ["relative", "validation", "decision"], "The abstract summarizes this as subdivision identification. The 95.1% reported in the main results is the pooled assignment rate."),
        claim("abstract-chimp", "The chimpanzee finding", "Result", 4648, "The eastern and western chimpanzee samples both favor subdivision over exponential size change under the authors’ model comparison.",
          "We turned to the eastern and western chimpanzee samples to see which explanation our method would favor when the true history was unknown.", [
          supports("empiricalResult", "Both estimators give the higher relative probability to RFI in each group."),
          checks("portEmpirical", "The direction is reproduced with smaller probabilities and a different recoverable sample."),
        ], ["relative", "membership", "alternatives"]),
      ]),
    ]),
    section("intro", "Introduction", [
      group("Why infer historical size?", [
        claim("census-history", "Why census data may be insufficient", "Background", 4648, "Timing and magnitude of size change matter for conservation. Short census series limit direct inference about earlier periods, while historical records offer an uneven alternative.",
          "We started with a conservation problem. A population that has recently declined may call for a different response from one that has long been small. A short census can tell us how many individuals are present today while leaving that distinction unresolved.", [
          context("census", "The introduction uses prior applications as examples and argues for genetic approaches when census series are short."),
        ], [], "The paper gives conservation examples and prior citations; it does not estimate how often historical evidence is available."),
        claim("genetic-history", "Inferring history from genetic data", "Background", 4649, "Genetic approaches infer demographic history by using features such as allele loss or changes in the coalescence rate along genealogies.",
          "When census records are too short, we can look for clues in the genetic variation left by earlier generations. Changes in allele frequencies and in when lineages coalesce give us ways to ask about a population’s past.", [
          context("markerTheory", "Allelic richness, heterozygosity and allele-size range respond differently after a bottleneck."),
          context("coalescent", "Genealogy-based reasoning relates coalescence timing to candidate demographic histories."),
        ]),
        claim("structured-genealogy", "How a structured genealogy can mimic decline", "Explanation", 4649, "An island population can generate many recent within-deme coalescences followed by a longer collecting phase. This separation of time scales can mimic the coalescent signature of a decline.",
          "We wanted to understand how subdivision could fool a bottleneck test. If lineages sampled in one deme tend to coalesce quickly, a model that assumes a single population may interpret those recent events as evidence of a decline.", [
          supports("coalescent", "The proposed mechanism is a difference in the waiting times for local and later coalescences."),
          supports("figure2", "The paper tests the predicted consequence by fitting the wrong demographic model."),
        ], ["endpoint", "symmetry"]),
        claim("abc-motivation", "Why compare histories with ABC?", "Method", 4649, "ABC approximates inference by comparing observed genetic summaries with simulated ones, making it possible to compare the two histories without computing their full likelihoods.",
          "We needed a way to ask how readily each history could produce the genetic patterns we observed. Approximate Bayesian computation let us make that comparison using simulations even though we could not evaluate the full likelihoods directly.", [
          defines("estimator", "Simulation, distance-based retention and regression replace direct likelihood evaluation for parameters."),
          defines("choiceSpec", "The same simulation idea yields model probabilities through two estimators."),
        ], ["summaries", "priors"]),
      ]),
    ]),
    section("methods", "Materials and methods", [
      group("Models and genetic data", [
        claim("psc-model", "The population size-change model", "Method", 4650, "PSC models one panmictic population with exponential change. The ancestral-to-current ratio a is above one for decline and below one for expansion.",
          "We needed a model for the size-change explanation. In a single randomly mating population, the ratio of ancestral to current size gives us a simple way to ask whether the sample points to a decline or an expansion.", [
          defines("pscSpec", "The ratio and its direction follow from N₁ = aN₀."),
        ], ["panmixia", "priors"]),
        claim("rfi-model", "The recent finite island model", "Method", 4650, "RFI models identical demes linked by migration and derived from one ancestral deme. The sampling fraction S ranges from all-dispersed to all-focal sampling.",
          "We chose a finite island model so we could vary how long the demes had been separate, how much migration occurred, and how concentrated the sample was in one deme.", [
          defines("rfiSpec", "The figure defines the demographic model; the methods define the discrete sampling rule."),
        ], ["symmetry", "priors"]),
        claim("loci", "Simulating microsatellite markers", "Method", 4650, "The generic simulations use 25 diploid individuals and up to 200 unlinked microsatellites, with mutation rates varying across loci.",
          "We simulated the kind of markers we would analyze in chimpanzees. By varying the number of microsatellite loci, we could also see how much genetic information the comparison needed.", [
          defines("simSpec", "The model, locus counts and mutation-rate distribution are stated in the methods."),
        ], ["mutation", "diploid"]),
        claim("six-summaries", "The six genetic summaries", "Method", 4651, "ABC uses Fᵢₛ, M, and the across-locus mean and standard deviation of allele count and heterozygosity.",
          "We summarized the genotypes so we could compare observed and simulated datasets. We chose statistics sensitive to different features of the data, including loss of alleles and a deficit of heterozygotes, because those features can help distinguish the two histories.", [
          defines("simSpec", "The methods identify the six inputs and the summary calculator."),
          context("markerTheory", "Prior work motivates which demographic processes the summaries can capture."),
        ], ["summaries", "diploid"]),
        claim("abc-parameters", "Estimating parameters with ABC", "Method", 4651, "For parameter inference, the authors retain the closest 5,000 of one million simulations per model and apply regression adjustment within the prior bounds.",
          "To ask whether a dataset suggested decline or expansion, we needed to know how much of the estimated distribution of the size ratio fell on either side of one. We used nearby simulations and regression adjustment to estimate that distribution.", [
          defines("estimator", "The algorithm and simulation counts are specified in the paper."),
        ], ["priors", "summaries"]),
      ]),
      group("Experiments and decision rules", [
        claim("mismatch-design", "Fitting size change to known island data", "Method", 4651, "To test misspecification, the authors simulate RFI at both sampling extremes and fit PSC, using Pr(a < 1) as the expansion score.",
          "We simulated data from a subdivided population and then deliberately fitted a model that assumed random mating in a single population. By sampling either one deme or many, we could see whether the apparent size change depended on where we sampled.", [
          defines("figure2", "Each panel uses one sampling scheme and maps the score over age and migration."),
        ], ["endpoint", "panmixia", "decision"]),
        claim("recovery-design", "Testing recovery of known parameters", "Method", 4651, "Parameter recovery uses 21 known histories, with 100 replicates per combination and 10, 50 or 200 loci.",
          "Before interpreting the parameter estimates, we wanted to know what we could recover from a finite set of loci. We simulated repeated datasets at known parameter values so we had something to compare our estimates with.", [
          defines("recoveryPSC", "The documented PSC grid contributes nine scenarios."),
          defines("recoveryRFI", "The documented RFI grid contributes twelve scenarios."),
        ], ["fixed"]),
        claim("coverage-design", "Testing credible-region coverage", "Method", 4651, "The coverage check estimates how often 50%, 90% and 95% highest posterior density regions contain known generating values, both overall and locally.",
          "We wanted to know whether the uncertainty we reported was reliable. Even when an estimate is close to the true value, its credible region can be too narrow. We checked whether the regions contained the values that generated the data as often as their stated probabilities imply.", [
          defines("credible", "The study checks 10,000 datasets per model and bins them by posterior mode for local coverage."),
        ], ["validation", "priors"]),
        claim("model-probabilities", "Estimating model probabilities", "Method", 4652, "The model comparison estimates relative probabilities either with locally weighted logistic regression or with the model fraction among the nearest 200 simulations.",
          "Estimating the parameters of each model still left us with a choice between them. We applied two ABC estimators to see whether that choice depended on how we calculated model probabilities.", [
          defines("choiceSpec", "The text describes Beaumont’s regression and Pritchard’s rejection estimator."),
        ], ["summaries", "relative", "equal"]),
        claim("decision-rule", "The probability threshold for assignment", "Method", 4652, "A dataset is assigned when one model’s probability exceeds k. Raising k can turn borderline assignments into unresolved cases.",
          "We wanted to allow for cases where the two probabilities were too close to make a call. Varying the cutoff let us see how often requiring more support prevented a wrong assignment and how often it left a case unresolved.", [
          defines("choiceSpec", "The threshold and strict exceedance rule define all three outcomes."),
          supports("assignments", "The size of the unresolved region increases at stricter thresholds."),
        ], ["decision"]),
        claim("calibration-design", "Checking model odds against known labels", "Method", 4652, "The odds check compares predicted and observed generating-model frequencies in bins of similar estimated odds.",
          "Beyond counting correct assignments at a cutoff, we wanted to know whether the estimated odds could be trusted. With simulated data, we could compare the probability implied by the odds with how often each model had actually generated the datasets.", [
          defines("calibration", "The known generating labels provide an empirical comparison to the probabilities implied by the fitted odds."),
        ], ["equal", "validation"]),
      ]),
      group("Chimpanzee application", [
        claim("empirical-samples", "Selecting the chimpanzee samples", "Method", 4652, "The published analysis uses six eastern and 50 western chimpanzees selected from the Becquet et al. study.",
          "We analyzed eastern and western chimpanzees separately. To define each group before comparing the models, we selected individuals whose records and genetic assignments agreed.", [
          defines("samplingData", "The sample sizes are reported in the paper and linked to the source genotypes."),
        ], ["membership"]),
        claim("empirical-filters", "Filtering chimpanzee markers", "Method", 4653, "After filtering microsatellites for chromosome, polymorphism, heterozygosity, repeat integrity and missingness, the eastern and western samples retain 233 and 236 loci.",
          "We wanted the observed markers to be comparable to the microsatellites we simulated. We filtered for suitable markers and established how many usable loci each sample contributed to the comparison.", [
          defines("samplingData", "The methods specify the filters and final marker counts."),
          limits("portEmpirical", "The public inputs and reconstructed filtering yield fewer loci and one fewer western individual."),
        ], ["membership", "missing"], "The published individual list for the western sample was not recovered in the workspace."),
        claim("empirical-priors", "Customizing chimpanzee simulations", "Method", 4653, "The empirical references use chimpanzee-specific size and mutation priors and match each sample’s individual count and missing allele count per locus.",
          "The eastern and western samples had their own sample sizes and patterns of missing data. We matched those features in the simulations and adjusted the demographic and mutation priors to reflect plausible values for chimpanzees.", [
          defines("empiricalResult", "The method behind the reported probabilities links to the customized priors and simulation protocol."),
        ], ["symmetry", "mutation", "missing", "priors"]),
      ]),
    ]),
    section("results", "Results", [
      group("When subdivision looks like size change", [
        claim("single-deme", "Single-deme sampling suggests decline", "Result", 4653, "For old islands with limited migration, fitting PSC to samples from a single deme can produce a strong but spurious decline signal.",
          "We wanted a direct test of the problem that motivated the study. If we inferred a decline from a single-deme sample generated under the island model, we would know that subdivision alone could produce a bottleneck-like signal.", [
          supports("figure2", "Panel a shows low expansion probabilities around T > 5,000 and Nm < 5."),
          checks("portMismatch", "The direction of the single-deme signal is reproduced in a subset of this region."),
        ], ["panmixia", "endpoint", "decision"]),
        claim("dispersed", "Dispersed sampling can suggest expansion", "Result", 4654, "Under the same old, low-migration conditions, sampling across demes can reverse the inferred size trend and yield an expansion signal.",
          "After finding a decline signal in samples from one deme, we asked what would happen if we sampled across demes. We kept the generating model fixed so we could see what changed when we changed only the sampling scheme.", [
          supports("figure2", "Panel b shows the reversal for dispersed samples, whose lineages need longer to meet."),
          checks("portMismatch", "The reproduced expansion probability is higher for dispersed samples in this region."),
        ], ["panmixia", "endpoint", "symmetry"]),
        claim("migration-age", "How migration and island age alter the signal", "Result", 4654, "At Nm > 10 the sampled deme matters less. The authors report an expansion signal for young islands and a near-constant-size signal for older islands with high migration.",
          "We wanted to know when the contrast between sampling one deme and many would matter. Varying gene flow and the age of subdivision let us see where that contrast weakened.", [
          supports("figure2", "The two panels become more similar at high migration, with different signals above and below about 5,000 generations."),
          context("coalescent", "The authors explain the age effect by where most lineages coalesce relative to island formation."),
        ], ["endpoint", "symmetry"]),
      ]),
      group("Parameter precision and coverage", [
        claim("island-recovery", "Recovery of island-model parameters", "Result", 4654, "More loci improve island-model parameter precision. Island age and migration are generally recovered in the tested scenarios, while the sampling fraction becomes harder to estimate at high migration.",
          "Even if we favored the island model, we still wanted to know what the data could tell us about the island’s history. We checked how well we could recover its age, the migration rate, and the fraction sampled from one deme.", [
          supports("recoveryRFI", "The fixed-scenario plots compare the known truths with estimated modes, including Nm = 30."),
        ], ["symmetry", "fixed"]),
        claim("psc-recovery", "Recovery of size-change parameters", "Result", 4654, "For PSC, estimates of scaled time and mutation depend strongly on how recent the change is. The size ratio is comparatively well recovered across the tested grid.",
          "We wanted to find out whether we could estimate both when the population changed and by how much. Using different scaled times let us see which quantities we could recover when the change was recent.", [
          supports("recoveryPSC", "The PSC panels compare fixed scenarios with different t/N₀ and a."),
          context("coalescent", "When the change is very recent, few coalescences occur during the change itself."),
        ], ["panmixia", "fixed"]),
        claim("coverage-result", "Where credible regions are too narrow", "Result", 4654, "PSC coverage is broadly close to nominal. RFI intervals tend to be too narrow, especially for small island ages or low migration, and some extreme parameter values also show undercoverage.",
          "We checked coverage across the range of parameter values because a single overall figure could hide cases where our credible regions were too narrow. We wanted readers to know where our estimates warranted less confidence.", [
          supports("credible", "Table S1 shows overall coverage and Figure S3 shows where local coverage falls below nominal."),
          limits("portCoverage", "The local reproduction gives materially different coverage for island age."),
        ], ["validation", "priors"]),
      ]),
      group("Choice accuracy and odds calibration", [
        claim("more-markers", "Accuracy improves with marker count", "Result", 4654, "Model probabilities separate better as locus count grows. At k = 0.5, the pooled correct assignment rates are 89.5% at 10 loci and 95.1% at 200.",
          "We wanted to know how quickly model choice improves as more loci become available. A method that separates the models with 200 loci may still be difficult to use in a study with only 10.", [
          supports("probabilityPlots", "The distributions of estimated model probabilities separate with additional loci."),
          supports("assignments", "Figure 4 and the results text report the pooled rates."),
          checks("portAssignments", "The reproduced pooled rates use the same threshold and a smaller test set."),
        ], ["mutation", "decision", "validation"]),
        claim("threshold-tradeoff", "Stricter cutoffs trade errors for unresolved cases", "Result", 4654, "At k = 0.8, incorrect assignments fall below 5% of all simulations, and below 2% at 50 or more loci. At k = 0.95, the paper reports fewer than 1% incorrect.",
          "We wanted readers to see what they give up when they require stronger support for a decision. A stricter cutoff reduces wrong assignments and can leave more samples unresolved.", [
          supports("assignments", "Figure 4 places incorrect and unresolved cases in separate regions."),
          supports("rejection", "The alternative estimator gives a similar threshold tradeoff in the supplement."),
        ], ["decision", "validation"]),
        claim("calibration-result", "Overconfidence when odds favor size change", "Result", 4655, "The estimated odds broadly track simulated model frequencies, with some overconfidence when the odds strongly favor PSC.",
          "Once we knew how often we chose correctly, we asked whether strong odds justified strong confidence. We paid particular attention to the tails, where the method made its most confident calls.", [
          supports("calibration", "Below odds of roughly 1:30 for RFI, the observed RFI fraction exceeds its prediction. The paper associates the discrepancy with about 0.6% of all simulations."),
          checks("portCalibration", "The reduced-scale curve preserves broad ordering with differences in individual bins."),
        ], ["equal", "validation"]),
      ]),
      group("The eastern and western samples", [
        claim("empirical-choice", "Both chimpanzee samples favor subdivision", "Result", 4656, "Both chimpanzee samples favor RFI. Beaumont’s estimates are above 0.99 in both. Pritchard’s are 0.94 in the east and 0.98 in the west.",
          "We wanted to see whether the same model would be favored in both chimpanzee samples. Reporting the probabilities for each sample and estimator lets readers see how much the strength of that preference varies.", [
          supports("empiricalResult", "The Application results give the four probabilities."),
          checks("portEmpirical", "Independent reanalysis of recoverable inputs prefers RFI with both estimators at lower probabilities."),
        ], ["relative", "membership", "missing", "priors"]),
        claim("empirical-diagnostic", "Island simulations fit the observed summaries", "Result", 4656, "The nearest RFI simulations cluster around the observed summary statistics. The PSC simulations are more dispersed and struggle to generate the high observed Fᵢₛ.",
          "After comparing the model probabilities, we looked at the summaries themselves. We wanted to see which features of the observed genetic variation were easy for one model to reproduce and difficult for the other.", [
          supports("empiricalFit", "The scatterplots and densities compare the observations with random and nearest datasets under both models."),
          checks("portEmpirical", "The local panels document the same diagnostic with reconstructed samples."),
        ], ["diploid", "summaries", "alternatives"]),
      ]),
    ]),
    section("discussion", "Discussion", [
      group("What can be inferred about structure?", [
        claim("empirical-inbreeding", "Inbreeding as an alternative explanation", "Interpretation", 4656, "The authors interpret the chimpanzee results as evidence for hidden structure. Inbreeding could also contribute to the high Fᵢₛ.",
          "We considered inbreeding because it can also reduce heterozygosity. Our comparison shows which of the two fitted models better explains the samples, while the possibility of inbreeding remains open.", [
          supports("empiricalResult", "The direct comparison favors subdivision over PSC."),
          supports("empiricalPrior", "The authors cite western structure from earlier analyses and sampling records with diverse or uncertain origins."),
          limits("empiricalFit", "The fit plots concern Fᵢₛ and other summaries under two models. A dedicated inbreeding model would be needed to distinguish that explanation."),
        ], ["relative", "membership", "alternatives"]),
        claim("prior-decline", "Reinterpreting earlier evidence of decline", "Interpretation", 4656, "Internal structure could contribute to the previously reported signal of chimpanzee decline.",
          "Earlier work reported a signal of chimpanzee decline. We returned to that interpretation because our simulations showed how internal structure could give rise to a similar signal.", [
          context("empiricalPrior", "The cited studies establish the earlier decline interpretation and the later structure hypothesis."),
          supports("figure2", "The simulation provides a mechanism by which structure can look like size decline."),
        ], ["relative", "membership"], "The paper does not re-fit the earlier genomic analysis with competing demographic models."),
        claim("sampling-implication", "Why demographic inference depends on sampling", "Interpretation", 4656, "Interpreting demographic tools that assume panmixia requires attention to sampling geography and migration.",
          "We changed where we sampled in the simulations and saw the inferred direction of change reverse. That result is why we urge care when interpreting a model that assumes random mating across the population, especially when a real sample comes from several locations.", [
          supports("figure2", "Across the tested conditions, one model can appear to have declined, expanded or remained near constant."),
          checks("portMismatch", "The reproduced comparison shows a reversal in the low-migration subset."),
        ], ["panmixia", "endpoint", "validation"], "The authors leave the prevalence of this confounding across real datasets as an open question."),
      ]),
      group("Where model choice succeeds and fails", [
        claim("rfi-hard-cases", "Island scenarios that are hard to distinguish", "Result", 4657, "Old RFI populations with high migration can be hard to distinguish from panmixia in the simulated classification experiment.",
          "We wanted to see which forms of subdivision our overall accuracy figures might conceal. Looking across island ages and migration rates helped us identify structured samples that can resemble those from a single randomly mating population.", [
          supports("rfiErrors", "The assignment surface locates the hard cases in the age–migration plane."),
          limits("portSurface", "The local low-migration surface reveals an additional weak region for single-deme samples."),
        ], ["symmetry", "endpoint", "validation"]),
        claim("psc-hard-cases", "Size-change scenarios that are hard to distinguish", "Result", 4657, "Some expansions, especially with large current size and older changes, and some histories close to constant size can be misclassified as RFI.",
          "We also wanted to know when the method would infer subdivision in a sample generated under the size-change model. We examined expansions and nearly constant histories to see where that mistake was most likely.", [
          supports("pscErrors", "The supplementary surfaces locate difficult regions in the PSC parameter space."),
          context("coalescent", "The authors propose similarity between genealogies as an explanation for these errors."),
        ], ["panmixia", "relative", "validation"]),
        claim("modest-markers", "Classification with 10 and 50 loci", "Result", 4657, "At k = 0.8, about 60% of simulations with 10 loci are correctly assigned and fewer than 5% are assigned incorrectly. At 50 loci these figures are 78.6% and 1.8%.",
          "With only 10 or 50 loci, how often could we make a confident assignment, and how often would it be wrong? We reported both outcomes so readers could judge whether the comparison would be useful with the markers they had.", [
          supports("assignments", "The authors give these as shares of all simulated test datasets, including unresolved cases."),
        ], ["decision", "validation"]),
        claim("extra-markers", "The expectation beyond 200 markers", "Interpretation", 4657, "The authors expect adding independent loci beyond 200 to improve discrimination.",
          "We saw model separation improve up to 200 loci. That trend gives us reason to expect improvement with more independent loci, beyond the range we tested.", [
          supports("probabilityPlots", "Model separation improves across the marker counts actually tested."),
        ], ["moreLoci", "validation"], "The experiments stop at 200 loci, so the gain beyond that count is unmeasured."),
        claim("island-robustness", "Changing deme size and count", "Result", 4657, "Changing deme count and size over the tested range has little effect on classification against the standard island reference.",
          "We chose a particular number and size of demes for our reference simulations. We varied them in the test datasets to see how much our classification depended on that choice.", [
          supports("geometry", "Figure S9 changes island configurations and compares their posterior probability distributions."),
        ], ["symmetry", "priors"], "The stronger interpretation that Nm is generally more important assumes sufficiently many demes and depends on which configurations were tested."),
        claim("reference-robustness", "Changing the simulation bank size", "Result", 4657, "Within the tested setup, model probability distributions change little as the reference bank grows from 10,000 to one million simulations per model.",
          "We wanted to see whether we could obtain similar probability estimates with fewer simulations. Comparing reference banks of different sizes told us how sensitive our results were to that computational cost.", [
          supports("bank", "Figure S10 displays the distribution at each tested bank size."),
          checks("portBank", "The reproduction reports pooled accuracy across its tested reference bank sizes."),
        ], ["priors", "summaries", "validation"], "The paper’s practical suggestion of 100,000 per model comes from this comparison. The required count can change with the models and summaries."),
        claim("fis-mechanism", "Why population mixture raises Fᵢₛ", "Explanation", 4657, "Pooling diploid individuals from differentiated demes can raise Fᵢₛ through the Wahlund effect. This makes Fᵢₛ informative for the simulated comparison.",
          "We wanted to explain why the inbreeding coefficient helped distinguish the models. Pooling individuals from differentiated demes can produce a heterozygote deficit, so the statistic can carry information about how the sample was assembled.", [
          supports("empiricalFit", "RFI simulations allow larger values of Fᵢₛ than PSC under the study’s setup."),
          context("markerTheory", "The cited theory explains a heterozygote deficit under population mixture."),
        ], ["diploid", "alternatives"]),
        claim("fis-ablation", "What changes when Fᵢₛ is omitted?", "Result", 4657, "Removing Fᵢₛ has little effect at k = 0.5. At k = 0.8, up to 35% of previously correct RFI assignments become unresolved.",
          "We wanted to know how much the inbreeding coefficient added to the other summaries. We repeated the comparison without it to see how often it made the difference between a confident assignment and an unresolved case.", [
          supports("fis", "The authors repeat the comparison without Fᵢₛ and report a larger change for RFI at the stricter threshold."),
          checks("portFis", "The reproduction shows fewer correct RFI assignments when Fᵢₛ is omitted."),
        ], ["diploid", "decision", "summaries"]),
      ]),
      group("What the method leaves open", [
        claim("parameter-vs-choice", "Model choice can outpace parameter inference", "Interpretation", 4658, "Model choice can succeed even where some parameter estimates are imprecise or their credible regions too narrow.",
          "We asked two different questions about the same data. Could we tell the models apart? And could we recover the parameters of the favored model? Our results show why there is value in checking both.", [
          supports("assignments", "The two-model assignment can perform well with moderate marker counts."),
          limits("credible", "Some posterior intervals still undercover in parameter-space regions with little information."),
        ], ["validation", "priors", "summaries"]),
        claim("method-extensions", "Proposed model and method extensions", "Proposal", 4658, "The authors propose evaluating likelihood-based alternatives and more complex demographic models in future work.",
          "We see room to compare more flexible histories, including ones that combine size change and subdivision. Likelihood-based methods offer another way to ask what the data can tell us about those histories.", [
          context("future", "The paper describes candidate methods and possible extensions."),
        ], ["relative"], "The paper gives no comparative benchmark for these proposals."),
        claim("abc-adaptation", "Adapting ABC to available data", "Interpretation", 4658, "The authors use the chimpanzee analysis to illustrate that the ABC workflow can adapt to study-specific priors and missingness.",
          "We used the chimpanzee application to show how we could adapt the comparison to the data at hand. We could change the priors to suit the populations and reproduce the patterns of missing alleles in our simulated references.", [
          supports("empiricalResult", "The empirical computation applies the customized reference design."),
          defines("samplingData", "The observed genotypes and filters determine the study-specific inputs."),
        ], ["missing", "mutation"]),
      ]),
    ]),
  ];

  const claimLinks = [
    ["abstract-confounding", "structured-genealogy", "Explanation", "Summarized in the abstract", "The scattering and collecting phases explain how subdivision can mimic a bottleneck."],
    ["abstract-confounding", "single-deme", "Simulation result", "Summarized in the abstract", "The single-deme simulation demonstrates the bottleneck-like signal under known island structure."],
    ["abstract-choice", "more-markers", "Detailed result", "Summarized in the abstract", "The pooled 95.1% result comes from 200 loci and a 0.5 assignment threshold."],
    ["abstract-chimp", "empirical-choice", "Detailed result", "Summarized in the abstract", "The Application reports estimates separately by method and sample."],
    ["census-history", "genetic-history", "Motivates", "Motivated by", "Genetic data provide a way to infer historical size when a census record is short."],
    ["genetic-history", "structured-genealogy", "Qualified by", "Qualifies", "Genealogy-based inference is sensitive to whether the population is subdivided."],
    ["structured-genealogy", "mismatch-design", "Tested by", "Tests the prediction in", "Fitting a size-change model to known island simulations checks whether the predicted confounding appears."],
    ["structured-genealogy", "abc-motivation", "Motivates", "Motivated by", "Because structure and size change can produce similar patterns, the study compares both explanations explicitly."],
    ["abc-motivation", "psc-model", "First model", "Model used in", "PSC describes the changing-size explanation in the ABC comparison."],
    ["abc-motivation", "rfi-model", "Second model", "Model used in", "RFI describes the subdivided-population explanation in the ABC comparison."],
    ["abc-motivation", "model-probabilities", "Implemented by", "Implements", "Two estimators translate simulated and observed summaries into relative model probabilities."],
    ["psc-model", "rfi-model", "Alternative model", "Alternative model", "PSC describes panmictic size change, while RFI describes a subdivided population with migration."],
    ["loci", "six-summaries", "Inputs to", "Computed from", "The microsatellite simulations supply the genotypes from which all six statistics are calculated."],
    ["six-summaries", "abc-parameters", "Inputs to", "Uses", "Distances between the six statistics determine which simulations are retained for the parameter fit."],
    ["six-summaries", "model-probabilities", "Inputs to", "Uses", "Both model probability estimators compare datasets using those statistics."],
    ["abc-parameters", "mismatch-design", "Used by", "Uses", "The PSC parameter estimator produces the posterior of the size ratio for each RFI dataset."],
    ["abc-parameters", "recovery-design", "Checked by", "Checks", "Known inputs let the authors measure how precisely the parameter estimator recovers them."],
    ["abc-parameters", "coverage-design", "Checked by", "Checks", "Known inputs also let the authors measure how often the posterior regions contain the generating value."],
    ["mismatch-design", "single-deme", "Produces", "Generated by", "The S = 1 arm of the experiment concentrates all sampling in one deme."],
    ["mismatch-design", "dispersed", "Produces", "Generated by", "The S = 0 arm changes sampling location while keeping the island model as the generator."],
    ["mismatch-design", "migration-age", "Produces", "Generated by", "The parameters varied in the experiment include migration and island age."],
    ["recovery-design", "island-recovery", "Produces", "Generated by", "The RFI grid tests recovery of island age, migration and the sampling fraction."],
    ["recovery-design", "psc-recovery", "Produces", "Generated by", "The PSC grid tests recovery of timing, scaled mutation and the size ratio."],
    ["coverage-design", "coverage-result", "Produces", "Generated by", "Counting intervals that contain known inputs exposes undercoverage."],
    ["model-probabilities", "decision-rule", "Used by", "Uses", "The decision rule applies a threshold to the estimated model probabilities."],
    ["model-probabilities", "calibration-design", "Checked by", "Checks", "Binning the estimated odds tests whether assigned probabilities predict the observed generating labels."],
    ["decision-rule", "threshold-tradeoff", "Produces", "Follows from", "The probability cutoff changes the rates of errors and unresolved cases."],
    ["decision-rule", "more-markers", "Produces", "Uses", "The published pooled correct rates use the 0.5 decision threshold."],
    ["calibration-design", "calibration-result", "Produces", "Generated by", "The comparison of predicted and empirical frequencies reveals where the odds are overconfident."],
    ["empirical-samples", "empirical-filters", "Processed by", "Processes the data in", "The filters are applied separately to the loci in the two selected samples."],
    ["empirical-filters", "empirical-priors", "Informs", "Informed by", "The filtered samples determine the sample sizes and missing allele counts used in the custom simulations."],
    ["empirical-priors", "empirical-choice", "Produces", "Generated by", "The tailored simulation banks supply the references for each chimpanzee probability estimate."],
    ["empirical-choice", "empirical-diagnostic", "Checked against", "Checks", "The observed-versus-simulated summaries show where the two models differ in fit."],
    ["empirical-choice", "empirical-inbreeding", "Qualified by", "Qualifies", "An inbreeding model was outside the tested pair, so the high relative probability cannot adjudicate that alternative."],
    ["empirical-choice", "prior-decline", "Informs", "Informed by", "Support for structure makes the earlier decline inference worth considering in light of subdivision."],
    ["empirical-choice", "abc-adaptation", "Illustrates", "Illustrated by", "The application uses chimpanzee-specific prior ranges and a correction for missing alleles."],
    ["single-deme", "dispersed", "Contrasts with", "Contrasts with", "Changing sampling from one deme to many reverses the inferred size trend under otherwise similar island conditions."],
    ["dispersed", "migration-age", "Qualified by", "Qualifies", "At higher migration the contrast between sampling schemes is weaker."],
    ["dispersed", "sampling-implication", "Supports", "Supported by", "The reversal illustrates why sampling location matters when interpreting a panmictic model."],
    ["single-deme", "prior-decline", "Provides a possible mechanism for", "Possible mechanism", "The single-deme result shows how structure can produce a decline-like signal in principle."],
    ["more-markers", "threshold-tradeoff", "Qualified by", "Qualifies", "The pooled accuracy rates depend on how much posterior probability is required for an assignment."],
    ["more-markers", "extra-markers", "Motivates", "Extrapolates from", "Improvement up to 200 loci motivates an expectation about larger marker sets."],
    ["more-markers", "rfi-hard-cases", "Qualified by", "Qualifies", "The aggregate accuracy obscures RFI scenarios with strong migration and old islands."],
    ["more-markers", "psc-hard-cases", "Qualified by", "Qualifies", "The aggregate accuracy also obscures challenging expansion and near-constant PSC histories."],
    ["threshold-tradeoff", "modest-markers", "Quantified in", "Quantifies", "The 10- and 50-locus results show both correct and incorrect assignment at a threshold of 0.8."],
    ["empirical-diagnostic", "fis-mechanism", "Explained in part by", "Helps explain", "Pooling differentiated diploids can produce the high inbreeding statistic that PSC rarely generates."],
    ["fis-mechanism", "fis-ablation", "Tested by", "Tests the role described in", "Removing the statistic and rescoring the same models isolates its contribution to assignment."],
    ["rfi-model", "island-robustness", "Checked by", "Checks", "The sensitivity study changes the number and size of demes in the test simulations."],
    ["model-probabilities", "reference-robustness", "Checked by", "Checks", "The sensitivity study varies how many simulations are available to the logistic estimator."],
    ["reference-robustness", "parameter-vs-choice", "Supports", "Supported by", "Relative model probabilities are stable across banks even though precise parameter estimation is harder."],
    ["coverage-result", "parameter-vs-choice", "Supports", "Supported by", "Undercoverage illustrates how parameter inference can remain weak despite good classification."],
    ["parameter-vs-choice", "method-extensions", "Motivates", "Motivated by", "Difficult parameter inference and the narrow model comparison motivate assessment of broader methods."],
  ].map(([from, to, forward, reverse, explanation]) => ({ from, to, forward, reverse, explanation }));

  globalThis.paper = {
    title: "Distinguishing between population bottleneck and population subdivision by a Bayesian model choice procedure",
    authors: "Benjamin M. Peter, Daniel Wegmann & Laurent Excoffier",
    publication: "Molecular Ecology · 2010 · 19, 4648–4660",
    source: link("Original paper (PDF)", pdf),
    doi: link("Publisher record", "https://doi.org/10.1111/j.1365-294X.2010.04783.x"),
    bibliography: paperLink(4658, "References in the paper"),
    sections, claimLinks, evidence: studies, methods, assumptions,
  };
})();
