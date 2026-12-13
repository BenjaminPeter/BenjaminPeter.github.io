"""Editorial records for the November 2026 annotated-paper rerun."""

STUDIES = {
    "peter2010": {
        "title": "Distinguishing between population bottleneck and population subdivision by a Bayesian model choice procedure",
        "citation": "Benjamin M. Peter, Daniel Wegmann and Laurent Excoffier · Molecular Ecology 19, 4648–4660 (2010)",
        "doi": "10.1111/j.1365-294X.2010.04783.x", "altmetric": 240157,
        "pdf": "research/references/peter-wegmann-excoffier-2010.pdf",
        "supplement": "research/original_supplement/mec_4783_sm_supplementarymaterial.doc",
        "record": "research/README.md",
        "summary": "A population crash and a population split can leave similar traces in DNA. We tested how sampling changes the apparent history, then compared two explicit explanations using simulated genetic data and applied the comparison to chimpanzees.",
        "provenance": "The article PDF is the published thirteen-page copy from the University of Lausanne mirror. The supplement comes from Wiley. The figure comparisons use the completed one-million-reference analysis and the separate chimpanzee analysis. The extended banks share holdouts, so their scores are paired comparisons.",
        "claims": [
            ("sampling", "Where we sample can reverse the inferred history", "Sampling one community can make a subdivided population look as though it shrank. Sampling across communities can make the same model look as though it grew.", "We fit a single changing population to data simulated under a recent finite island model. Equal-sized demes and symmetric migration are explicit model assumptions.", "Figure 2 reproduces the direction under old subdivision and low migration. For T > 10,000 generations and Nm < 1, the mean inferred expansion probability is 0.000 for single-deme samples and 0.897 for dispersed samples.", "Reproduced for the specified simulation subset", "different-demes", ["2", "1", "S1", "S2"], "research/figures/figure-2-expansion.csv"),
            ("classification", "Summaries from more loci improve the model comparison", "The test can distinguish the two simulated histories often enough to be useful under its priors. Its performance depends on locus count and model adequacy.", "We use approximate Bayesian computation (ABC) to compare simulated microsatellite summaries. The holdouts come from the two models being tested.", "The archived Figure 4 rerun classifies 88.2% at 10 loci and 95.0% at 200 at the 0.5 cutoff. The paper reports 89.5% and 95.1%. Figure S10 changes bank size while keeping the holdouts fixed.", "Close agreement for the 10- and 200-locus assignment rates", "classification-accuracy", ["4", "3", "S4", "S7", "S8", "S9", "S10", "S11"], "research/figures/figure-4-assignments.csv"),
            ("calibration", "A confident estimate can still have uneven coverage", "Model assignment and parameter uncertainty answer different questions. A procedure that classifies well can give intervals with uneven coverage.", "We simulate data with known demographic parameters, estimate posterior intervals, and count how often they contain the simulated value.", "Nominal 50% coverage for island age is 78.6% in the saved rerun and 41% in the published table. The reproduced estimator and interpolation differ from the original workflow.", "Discrepant for island-age coverage", "coverage", ["S3", "5"], "research/figures/supplement/table-S1-coverage.csv"),
            ("chimpanzees", "Subdivided chimpanzee samples favor the island model in this comparison", "We found evidence for subdivision in the eastern and western samples when comparing the two candidate histories.", "The chimpanzee priors and filtered loci differ from the simulation validation. Interpret the result as support conditional on two simplified candidate histories and limited loci.", "The saved 400-per-model bank gives probabilities of 0.989 and 0.953 for the island model with Beaumont regression, versus 0.76 and 0.65 with the Pritchard estimator. Both favor subdivision, with materially different strength.", "Qualitative support with estimator sensitivity", "chimpanzee-model-choice", ["S5", "S6"], "research/figures/chimpanzees/model-probabilities.csv"),
        ],
        "connections": [
            ("sampling", "classification", "Sampling confounding motivates explicit model comparison.", "The classification test addresses the ambiguity induced by sampling."),
            ("classification", "calibration", "Misclassification and interval coverage measure separate errors.", "Interval coverage qualifies what classification accuracy can establish."),
            ("classification", "chimpanzees", "Simulation validation motivates the two-model empirical comparison.", "The chimpanzee comparison applies the simulation-based procedure with customized priors."),
        ],
        "followup": [
            ("Hickerson (2010), Navigating the unknown", "This invited commentary discusses the paper directly as a way to compare alternative population histories with model selection.", "https://pubmed.ncbi.nlm.nih.gov/20958809/"),
            ("Chikhi et al. (2018), The IICR as a summary of genomic diversity", "The study cites our sampling result and works through how structured populations change the inverse instantaneous coalescence rate used to summarize pairwise genealogies.", "https://pmc.ncbi.nlm.nih.gov/articles/PMC5837117/"),
        ],
        "background": [("Becquet et al. (2007)", "The released chimpanzee microsatellite genotypes supply the input for the empirical comparison.", "research/references/becquet-2007.pdf")],
    },
    "fstats-peter2016": {
        "title": "Admixture, Population Structure, and F-Statistics",
        "citation": "Benjamin M. Peter · Genetics 202, 1485–1501 (2016)",
        "doi": "10.1534/genetics.115.183913", "altmetric": 5114358,
        "pdf": "materials/fstat_copyeditor.pdf", "supplement": "materials/supplementary_material.pdf",
        "record": "materials/replication-record.md",
        "summary": "How can differences in DNA tell us whether populations split, mixed, or stayed connected? I connect three measures of shared genetic change to the branches of population trees and to the ancestry of individual DNA sequences, then use those connections to examine where the tests can mislead.",
        "provenance": "The local source is the author’s copyedited manuscript and accompanying supplement. The figure comparisons use saved deterministic redraws and an independently seeded msprime reconstruction of Figure 5. The paper names Hudson’s ms and TreeMix for the original calculation. The saved workflow records where ambiguities in error simulation and pooling matter.",
        "claims": [
            ("drift", "The same drift contrast has several interpretations", "I connect differences in allele frequencies with loss of diversity, shared branches and the time until two copies of DNA share an ancestor.", "The branch interpretation uses additive drift on a tree. Alternative ancestry paths require weighting over possible ancestral paths.", "Expand the allele-frequency contrasts and use the shared path terms to read off branch contributions. The deterministic checks confirm terminal-edge cancellation in the quartet contrasts.", "Derivation checked", "drift", ["1", "2", "3", "4", "S1", "S2", "S3"], "materials/results/model-checks.json"),
            ("divergence", "An outgroup contrast can track divergence under the model", "With a suitable distant reference, I compare which populations share more genetic history and how this behaves when errors vary across samples.", "The theoretical proportionality assumes the stipulated outgroup tree. The rerun uses a reconstructed sequencing-error process because the realized errors are unavailable.", "Figure 5A’s published distance versus outgroup F₃ R² values are 0.73 and 0.90. The rerun’s clean values are 0.986 and 0.995. With errors, their ranges across 11 seeds are 0.002–0.438 and 0.902–0.987.", "Ranking recovered under the reconstruction, effect sizes discrepant", "divergence", ["5"], "materials/results/figure5a-seeds.csv"),
            ("admixture", "A negative three-population contrast depends on the balance of drift", "Mixing can produce a negative F₃. Drift after mixing can hide that signal.", "The prediction uses a pulse and specified split times. Positive post-mixture drift competes with the negative contribution from pairs of lineages tracing to different sources.", "In Figure 5B, simulated and predicted mean F₃ first fall below zero at 0.075 on the saved 0.025-spaced grid. The wider reproduced replicate spread leaves the original dispersion unresolved.", "Sign transition reproduced", "negative-f3", ["5", "S2"], "materials/results/figure5b.csv"),
            ("quartet", "Four-population contrasts can test symmetry and estimate mixture", "A quartet can expose asymmetry in a proposed tree. With an appropriate reference graph, a ratio of two quartet contrasts can translate shared drift into ancestry fraction.", "The ratio relies on the ancestry-weighted numerator and matching reference denominator. The admixture-rank argument uses disjoint contrasts.", "The deterministic quartet coefficients have opposite signs for the two incompatible splits. In Figure 5C the F₄ ratio’s mean grid-point absolute error drops from 0.680 for one region to 0.0207 when numerators and denominators are pooled over 100 regions.", "Derivation checked with pooling sensitivity", "mixture", ["6", "5", "S3"], "materials/results/figure5c-pooled.csv"),
            ("structure", "Population structure can produce signals associated with admixture", "Spatial structure and how we combine sampling locations can change the sign of a test. Interpretation requires an explicit demographic alternative.", "The examples solve expected pairwise meeting or coalescence times in idealized demes and average across the sampling groups drawn in the figure.", "The finite-line example gives nonzero F₄ and pooling six demes as three adjacent pairs gives negative F₃. The four-deme first-meeting calculation gives −1/(7M), versus −8/(7M) in the artwork for its F₄ ordering.", "Qualitative signs supported with coefficient discrepancies", "population-structure", ["7"], "materials/results/model-checks.json"),
        ],
        "connections": [
            ("drift", "divergence", "The drift interpretation supplies the shared-history measure.", "The outgroup example applies the drift contrast to a restricted tree."),
            ("drift", "admixture", "Ancestry paths explain the sign of the three-population statistic.", "The negative test applies the path interpretation to a pulse."),
            ("drift", "quartet", "Signed overlap explains the symmetry contrast.", "The quartet compares two paths in the drift representation."),
            ("admixture", "structure", "The admixture sign has a structured-population alternative.", "The finite line limits how specifically a negative F₃ diagnoses a pulse."),
            ("quartet", "structure", "Quartet asymmetry can arise in the finite line.", "Spatial structure supplies an alternative to the quartet pulse interpretation."),
        ],
        "followup": [
            ("Oteo-García and Oteo (2021), A Geometrical Framework for f-Statistics", "Derives the four-population tree constraints in a geometric formulation and connects them to coalescence-time contrasts and mixture ratios.", "https://link.springer.com/article/10.1007/s11538-020-00850-8"),
            ("Peter (2022), A geometric relationship with principal component analysis", "Represents the three statistics as distances and projections in principal-component space, and examines how a low-dimensional projection can change the displayed contrasts.", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9014194/"),
        ],
        "background": [("Patterson et al. (2012)", "Defines and applies the admixture statistics used here, including the negative F₃ test.", "https://doi.org/10.1534/genetics.112.145037")],
    },
    "peter2019": {
        "title": "Genetic Landscapes Reveal How Human Genetic Diversity Aligns with Geography",
        "citation": "Benjamin M. Peter, Desislava Petkova and John Novembre · Molecular Biology and Evolution 37, 943–951 (2020), online 2019",
        "doi": "10.1093/molbev/msz280", "altmetric": 80572798,
        "pdf": "research/sources/article.pdf", "supplement": "research/sources/supplement.pdf",
        "record": "research/README.md", "extra": "research/feems-rerun/README.md",
        "summary": "We asked where neighboring human populations in Africa and Eurasia are genetically more or less similar than geography alone would suggest. We built maps of these departures and compared them with plots of the largest genetic differences in the same samples.",
        "provenance": "The article and supplement PDFs come from the Max Planck repository. Published artwork is attributed to Peter, Petkova and Novembre. The map comparisons fit FEEMS to a 4,070-person public release rather than the original 4,697-person Afro-Eurasian panel. Original EEMS chains and the harmonized study roster remain unavailable.",
        "claims": [
            ("geography", "The relationship between genetic and geographic distance varies across regions", "Our maps highlight some geographic barriers and some unexpectedly connected areas. Effective migration is a summary of genetic distance on a fitted surface.", "The published EEMS model compares pairwise dissimilarities across a spatial grid. Interpreting a fitted trough as a historical event would require additional evidence.", "The public coarse-grid Himalayan crossing has a median log relative weight of −0.275. The selected Sahara transect is positive at both resolutions. These comparisons depend on transect placement, method and cohort.", "Partial recovery under a public-data alternative", "article-body-1-3", ["1", "2", "S2", "S3", "S4"], "research/feems-rerun/results/summaries/transects.csv"),
            ("fit", "Spatial fitting and principal components reveal different structure", "A spatial surface can fit regional trends that a few principal components miss. Principal components also capture strong discontinuities.", "The published comparison uses population-pair distances. FEEMS diagnostics use occupied demes and a standardized dissimilarity scale, and compare in-sample fit.", "Printed EEMS versus 10-PC R² is 0.95 versus 0.70 in western Eurasia and 0.72 versus 0.70 in southeast Asia. Four other reported panels favor PCA. The AEA public FEEMS comparison is 0.913 versus 0.384 on its own scale.", "Published-label audit and public-data alternative", "methods-16-1", ["S5", "S6"], "research/feems-rerun/results/summaries/fit-r2.csv"),
            ("sensitivity", "Marker selection and sample membership affect the maps", "We test how marker selection, language-group comparisons and omitted samples affect the geographic patterns readers see.", "In the public ascertainment fits, sample membership is held fixed across four marker sets. The African sensitivity analysis changes the sample composition.", "Pairwise log edge-weight correlations span 0.843–0.987 across the matched ascertainment subsets. The selected eastern African transect moves from −0.049 to +0.031 with exclusions. These summaries do not identify a cause for a local residual.", "Partial sensitivity comparison on public samples", "methods-13-1", ["S1", "S7", "S8", "S9"], "research/feems-rerun/results/summaries/ascertainment-agreement.csv"),
        ],
        "connections": [
            ("geography", "fit", "Fit comparisons test how much of the observed variation the map summarizes.", "Regional model fit qualifies the visual patterns in the maps."),
            ("geography", "sensitivity", "Sensitivity checks test which patterns depend on samples or markers.", "Changing the input helps interpret the scope of the geographic patterns."),
        ],
        "followup": [
            ("Marcus et al. (2021), Fast and flexible estimation of effective migration surfaces", "The appendix applies FEEMS to our African dataset to compare its edge and node parameterizations.", "https://elifesciences.org/articles/61927"),
            ("Shastry et al., FEEMS with varying residual variance", "The public Afro-Eurasian release and fitted baseline settings from this study provide the inputs for the alternative comparisons in this reader.", "https://doi.org/10.1371/journal.pgen.1011612"),
        ],
        "background": [("Petkova, Novembre and Stephens (2016)", "Introduces EEMS and explains the relationship between the migration surface and expected pairwise genetic dissimilarity.", "https://doi.org/10.1038/ng.3464")],
    },
    "iasi2021": {
        "title": "An Extended Admixture Pulse Model Reveals the Limitations to Human–Neandertal Introgression Dating",
        "citation": "Leonardo N. M. Iasi, Harald Ringbauer and Benjamin M. Peter · Molecular Biology and Evolution 38, 5156–5174 (2021)",
        "doi": "10.1093/molbev/msab210", "altmetric": 109321390,
        "pdf": "research/article.pdf", "supplement": "research/supplement.pdf",
        "record": "research/REPLICATION.md", "extra": "research/README.md",
        "summary": "Inherited DNA breaks into shorter stretches each generation. We asked whether the lengths and spacing of the surviving Neandertal stretches tell us both when contact with modern humans happened and how long it lasted. We compared histories with brief and extended gene flow.",
        "provenance": "The local journal PDF and supplement accompany the model and outputs from the pinned author archive. The saved work separately reconstructs theoretical curves, reruns the ideal tract power analysis, and uses released examples for diagnostics. Several final data batches and the observed CEU decay bins are missing.",
        "claims": [
            ("decay", "Averaging over migration dates changes the decay curve", "We model ancestry inherited across many generations by averaging how much ancestry remains linked at each possible migration time.", "The simplified model uses a Gamma distribution over migration dates, with rare donor ancestry and genetic rather than physical distances. Tracts are length-biased toward older contributions when counted by segment.", "Equation 20’s ancestry-linkage-disequilibrium (ALD) kernel is the Gamma Laplace transform. The archived Figure 1D curve instead matches the exponent k+1. At 0.5 cM and 2,500 generations of duration it gives −13.46 on the plotted log scale versus −12.63 for Equation 20.", "Analytical check with a figure-kernel discrepancy", "sec11-1", ["1", "S1"], "research/results/theory-checks.json"),
            ("power", "Recent samples can give more power to detect extended gene flow", "A sample taken close to the time of contact preserves longer stretches of DNA and can help constrain duration.", "The ideal comparison assumes known ancestry tracts and accurate genetic distances. Map error, tract error and drift can erode power.", "With 10,000 true tracts, present-day exceedance is 77% for the simulated 1,000-generation duration. At recent sampling, it is 63% at 40 and 96% at 60 generations in the saved run. Figure 6’s noiseless diagnostic illustrates how wrong maps can inflate the fitted duration or favor its pulse limit.", "Ideal experiment rerun and partial map diagnostic", "sec15-1", ["2", "6", "S6"], "research/results/2-checks.json"),
            ("maps", "Recombination-map error can mimic a different history", "The genetic distances used to measure the decay help determine the apparent date and width of the event.", "We compare models with different maps and technical choices. Earlier released fits and a public example cover part of the design.", "The released example’s extended fit reaches the single-pulse boundary. The additive alternative on earlier data supports the direction of the variable-map contrast. Revised SNP-thinned runs and posterior draws are absent.", "Partial diagnostic using archived examples", "sec16-1", ["3", "4", "S2", "S3", "S4", "S5"], "research/results/3-parameters.csv"),
            ("ceu", "Present-day European data leave a broad range of durations open", "The decay signal dates the center of contact more readily than it identifies the beginning and end.", "The comparison is for present-day CEU ancestry linkage disequilibrium under a common setup, with a set of fixed duration values.", "Re-evaluating the curves from reported coefficients gives similar fits across widely different widths. The reported center moves from 1,682 to 1,978 generations and residual sum of squares from 2.53×10⁻⁵ to 2.42×10⁻⁵. The observed bins and chromosome jackknife inputs are unavailable for an independent refit.", "Published coefficients replotted", "sec18-1", ["5"], "research/results/5-parameters.csv"),
        ],
        "connections": [
            ("decay", "power", "The curve’s duration signal motivates the power experiment.", "The power experiment tests recoverability of a feature of the curve."),
            ("power", "maps", "Map uncertainty limits the ideal gain from recent sampling.", "The map comparison qualifies the power obtained with known distances."),
            ("maps", "ceu", "Technical sensitivity matters when interpreting the similar CEU fits.", "The empirical CEU comparison shows where the map and model caveats affect interpretation."),
            ("power", "ceu", "The ideal design explains why older samples were proposed for further tests.", "The CEU ambiguity motivates testing samples closer to the event."),
        ],
        "followup": [
            ("Iasi et al. (2024), Neanderthal ancestry through time", "Uses ancient and present-day genomes and estimates a shared extended interval of approximately 50,500–43,500 years ago, following up on the original prediction about the value of old samples.", "https://pubmed.ncbi.nlm.nih.gov/39666853/"),
            ("Sümer et al., Earliest modern human genomes constrain timing", "Uses early genomes and ancestry segments to constrain the date of the shared admixture episode with a different sample design.", "https://www.nature.com/articles/s41586-024-08420-x"),
        ],
        "background": [("Author simulation and fitting archive", "Contains the extended-pulse implementations, released examples and earlier fitting inputs.", "https://github.com/LeonardoIasi/Extended_Admixture_Pulse/tree/c184b4f")],
    },
}

TABLES = {
    "peter2010": [
        ("Supplementary Table S1 · Coverage", "Archived estimates and the published comparison by parameter and credible level.",
         "research/figures/supplement/table-S1-coverage.csv"),
        ("Chimpanzee model probabilities", "The two estimators applied to the same filtered eastern and western samples.",
         "research/figures/chimpanzees/model-probabilities.csv"),
    ],
    "fstats-peter2016": [
        ("Figure 5B · Simulated versus predicted F₃", "The saved means and quantiles across the mixture grid.",
         "materials/results/figure5b.csv"),
        ("Figure 5A · Error sensitivity", "R² across independent simulation and reconstructed error seeds.",
         "materials/results/figure5a-seeds.csv"),
    ],
    "peter2019": [
        ("Supplementary Table 1 · Source inventory", "Published study rows total 6,030 samples and the text reports 6,066. The exact merged roster is required to resolve the difference.",
         "research/data/studies.csv"),
        ("Supplementary Table 2 · Torus conversion", "Four of seven reported values agree within rounding. CEA, WEA and SAB remain discrepant.",
         "research/outputs/table2-torus.csv"),
    ],
    "iasi2021": [
        ("Supplementary Table S4 · CEU coefficients", "Parameters transcribed for plotting the published comparison and the reported residual sums of squares.",
         "research/results/5-parameters.csv"),
        ("Figure 3 · Saved example fit", "Comparison of two fitted models from the same released simulated example.",
         "research/results/3-parameters.csv"),
    ],
}
