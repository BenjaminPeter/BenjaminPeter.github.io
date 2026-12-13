# Peter, Wegmann & Excoffier (2010) reproduction

This project rebuilds the main figures, eleven supplementary figures, and the supplementary coverage table for *Distinguishing between population bottleneck and population subdivision by a Bayesian model choice procedure*. It compares exponential population size change (PSC) with a recent finite island model (RFI) using microsatellite summaries and approximate Bayesian computation (ABC). [Published article](https://doi.org/10.1111/j.1365-294X.2010.04783.x)

## Sources

| Local file | Source |
| --- | --- |
| `references/peter-wegmann-excoffier-2010.pdf` | [Published 13-page PDF, University of Lausanne mirror](https://www2.unil.ch/popgen/modsel/biblio/PeterMolEcol10.pdf) |
| `references/psc-vs-rfi.zip` and `references/psc-vs-rfi-readme.txt` | [Authors’ simulation scripts, example and executables](https://cmpg.unibe.ch/software/PSC-vs-RFI/) |
| `references/becquet-2007.pdf` | [Source article for the chimpanzee samples](https://doi.org/10.1371/journal.pgen.0030066) |
| `references/becquet-2007-genotypes.txt` | [Becquet et al. Dataset S1](https://doi.org/10.1371/journal.pgen.0030066.sd001) |
| `references/becquet-2007-marker-table.pdf` | [Becquet et al. Table S1](https://doi.org/10.1371/journal.pgen.0030066.st001) |

The supplied `original_supplement/` contains the original PDFs for Figures S1–S11, the figure legends and methods in `mec_4783_sm_supplementarymaterial.doc`, and Table S1 in `mec_4783_sm_tables1.doc`. [Wiley Supporting Information](https://onlinelibrary.wiley.com/doi/suppl/10.1111/j.1365-294X.2010.04783.x)

## Run

Use Python 3.12 and install Poppler (`pdftotext`, `pdftoppm`, and `pdfunite`). From the checkout or the extracted workflow ZIP:

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
snakemake --cores 4
```

The default run imports the archived simulation banks, refits the models, and builds the figures, tables, and offline companion. Open `build/companion/index.html` or extract `build/peter2010-figure-compare.zip`. The combined PDF and all individual PDFs, PNGs, and CSVs are under `build/figures/`, along with copies of the data and simulation settings used. The companion in `figure-compare/dist/` uses the completed one-million-reference run.

| Target | What it rebuilds |
| --- | --- |
| `snakemake --cores 4 results` | All figures, tables, simulation banks and the combined PDF |
| `snakemake --cores 4 build/render/main` | Main figures and model-choice diagnostics |
| `snakemake --cores 4 build/render/supplement` | Supplementary analyses apart from chimpanzees and Figure S10 |
| `snakemake --cores 4 build/render/s10` | Reference bank size sensitivity |
| `snakemake --cores 4 build/render/chimpanzees` | Chimpanzee genotypes, model estimates, and Figures S5–S6 |

Use `-n` for a dry run and `--printshellcmds` to inspect job commands. The workflow reuses the outputs of completed stages. The individual Python scripts remain callable, using the same configuration.

### Inputs and simulation settings

- [Workflow configuration](config/workflow.json) declares output locations, stage inventories, archived banks, and worker limits.
- [Data configuration](config/data.json) declares the local input files, empirical sample lists, and published Table S1 values. Raw genotypes and simulation arrays remain in their source formats.
- [Simulation configuration](config/simulation.json) declares priors, seeds, sample sizes, locus counts, reference and test counts, ABC settings, fixed-scenario grids, and empirical filters. The model and estimators are implemented in the Python scripts.

To regenerate simulations with the default settings, run:

```bash
snakemake --cores 8 --config reuse_banks=false build_dir=build-fresh
```

To explore other settings, copy `config/simulation.json`, edit it, and use a separate output directory:

```bash
snakemake --cores 8 results --config reuse_banks=false build_dir=build-custom \
    simulation_config=config/my-simulation.json
```

You can also pass `data_config=...` when changing inputs or sample definitions. The companion supports the archived design and its reference extensions. Use the `results` target when changing other settings and inspect their generated tables and figures directly.

### 100,000 reference simulations per model

```bash
snakemake --cores 16 --configfile config/run-100k.json
```

The [100,000-reference configuration](config/run-100k.json) extends the archived PSC and RFI banks from 1,500 to 100,000 datasets each. It preserves the original test sets, coverage datasets, and sampling comparisons. Figure S10 evaluates nested prefixes of 500, 10,000, and 100,000 reference datasets per model from this bank. The chimpanzee analysis keeps its separate reference design.

Snakemake saves each new batch under `build-100k/reference/`. To resume an interrupted run, add `--rerun-incomplete` to the same command. The full numerical results, figures, combined PDF, and effective configuration are written to `build-100k/figures/`. The extension checks the simulator versions against the archived bank before adding new simulations.

### One million reference simulations per model

After the 100k run finishes, extend its reference bank with:

```bash
snakemake --cores 16 --rerun-incomplete --configfile config/run-1m.json
```

The [one-million-reference configuration](config/run-1m.json) adds 900,000 datasets per demographic model and retains the same holdouts. Figure S10 evaluates nested prefixes of 10,000, 100,000, and 1,000,000 reference datasets per model. Batches are saved in `build-1m/reference/`, and the finished figures and tables go to `build-1m/figures/`. The chimpanzee analysis retains its separate 400-reference design. The companion ZIP includes the figures, plot data, and effective settings. Its workflow ZIP includes the archived seed banks and both extension configurations. The large extended banks are saved in `build-1m/figures/` when the workflow completes.

| Output | Analysis |
| --- | --- |
| Figure 1 | PSC and RFI model schematics |
| Figure 2 | Apparent population expansion or decline after fitting PSC to single-deme or dispersed RFI samples |
| Figure 3 | Held-out model probabilities for Beaumont-style logistic regression and Pritchard rejection ABC |
| Figure 4 | Correct, incorrect and unresolved assignments by probability threshold, model and locus count |
| Figure 5 | Observed and predicted model frequencies across Bayes factor bins |
| Figures S1–S2 | Posterior modes for the 9 PSC and 12 RFI fixed-parameter scenarios in the supplement |
| Figure S3 and Table S1 | Local calibration and overall empirical coverage at 50%, 90%, and 95% nominal credibility |
| Figure S4 | Figure 4’s assignment analysis using rejection ABC |
| Figures S5–S6 | Pairwise distributions and marginal densities of eastern and western chimpanzee summaries |
| Figures S7–S8 | Model choice accuracy across RFI and PSC parameter space |
| Figure S9 | Sensitivity to the number of demes and deme size |
| Figure S10 | Sensitivity to ABC reference bank size |
| Figure S11 | Model probabilities with and without the inbreeding coefficient |

## Comparison to the published results

The one-million-reference run completed on November 28, 2026. At a 0.5 threshold, Figure 4 correctly assigns 88.2% of holdouts at 10 loci and 95.0% at 200 loci, compared with the published 89.5% and 95.1%. Figure 2 gives mean expansion probabilities of 0.000 for single-deme and 0.897 for dispersed samples in the subset with T > 10,000 and Nm < 1. Nominal 50% island-age coverage is 78.6%, compared with the published 41%. In Figure S10, correct assignment at 50 loci is 93.8%, 93.4%, and 93.6% with 10,000, 100,000, and 1,000,000 reference datasets per model, respectively.

### Archived results

| Beaumont assignment at threshold 0.5 | This run | Published |
| --- | ---: | ---: |
| Correct with 10 loci | 88.4% | 89.5% |
| Correct with 200 loci | 94.6% | 95.1% |

Figure 2 recovers the contrast between single-deme and dispersed sampling for old island models with low migration. The mean estimated probability of expansion for dispersed samples with (T>10{,}000) and (Nm<1) is 1.00 with 100 retained PSC neighbors and 0.072 with 250. The corresponding single-deme means are 0.010 and 0.015. This sensitivity limits the numerical interpretation of the reduced-scale surface.

The largest Table S1 discrepancy is in 50% credible-region coverage for the island age. The reproduction covers the true age in 73% of cases, compared with 41% in the paper. The table includes all published and reproduced coverage values. Figure S10’s overall classification rate at 50 loci was 93.0% with 500 reference datasets per model and 94.2% with 10,000. At 200 loci and Nm below one, Figure S7 correctly assigns 44.4% of single-deme samples and 100% of dispersed samples. The published plot shows high accuracy for both across that region.

## Methods and replication limits

- msprime simulates the PSC ancestry. RFI uses a Numba implementation of the continuous-time structured coalescent with the paper’s symmetric migration rates and a single ancestral deme at time T. Sampled chromosome pairs follow the archived script’s convention of allocating nonfocal individuals across nonfocal demes. Demographic sizes are on the gene-copy scale.
- Locus rates are gamma-distributed per dataset. The archived SimCoal configuration sets the stepwise mutation parameter and range constraint to zero. The port simulates symmetric one-repeat increases and decreases with no bounds. Summary statistics use unbiased expected heterozygosity and compute (F_{IS}) as one minus the ratio of observed to expected heterozygosity summed across loci. Arlequin’s precise multilocus estimator has not been verified against the port.
- Figure 2 fits a local linear regression on log-tan-transformed size ratios and estimates the probability of expansion from kernel-weighted adjusted samples. The figure interpolates in log migration and log time using nearest neighbors. Figures 3–5 use variance-standardized Euclidean distance and equal model prior probabilities. Logistic ABC uses an Epanechnikov kernel and a small ridge penalty to keep separated fits finite. Rejection ABC counts model labels among the nearest 200 datasets. Figure 5 uses 200 loci because the paper does not give a locus count in its caption. Its x-axis uses odds for RFI, consistent with the direction of the published histogram.
- The default run uses 1,500 reference and 250 test datasets per model, 300 datasets per Figure 2 sampling scenario, and 500 calibration datasets per model. The paper used one million reference simulations per model and many more test datasets. The smaller run uses 300 pooled neighbors for model regression and 100 PSC neighbors for parameter regression. Larger simulations can be requested in the simulation configuration. Matching the paper’s simulation counts still leaves the estimator and interpolation differences listed above.
- The empirical run uses six eastern samples and 49 western candidates selected from Becquet et al.’s classifications. The western set excludes individual 54, which Becquet et al. classified as admixed, and includes western genetic assignments from the otherwise unreported group. The original list of 50 western IDs was not recovered. Imperfect alleles are flagged by departure from the modal allele-size remainder for each sample and locus. The procedure retains 158 eastern and 177 western loci, compared with 233 and 236 in the paper. The simulator applies the observed missing allele count per locus. The run uses 400 simulations per model and favors RFI for both samples, with Beaumont-style probabilities of 0.989 east and 0.953 west and rejection probabilities of 0.760 east and 0.650 west.

- The supplement uses 100 replicates per fixed scenario in S1–S2, 500 coverage datasets per model in S3, 500 datasets per sampling endpoint in S7, and 250 per alternative island scenario in S9. S1–S3 use kernel-weighted regression on bounded log-tan coordinates, posterior modes from smoothed bins, and highest-density sets on log₁₀ parameter coordinates and on the linear coordinate for S. The paper used ABCEST2 and larger simulation banks. S3 groups data into 20 equal-count groups by posterior mode. S7 and S8 estimate local classification proportions from 12 nearest simulated points in log coordinates.
- S9 interprets the supplement’s baseline of 100 as diploid individuals per deme, equivalent to the main paper’s 200 gene copies, and sets ancestral size equal to deme size. S10 uses 50 loci because the supplement gives no locus count for that figure. The extended example compares 500, 1,500 and 10,000 reference datasets per model. Set `s10.reference_sizes` to `[10000, 100000, 1000000]` to use the paper’s reference counts.
- S5 and S6 draw 100 random and 100 closest simulations per model, compared with 500 of each in the published figure. S5 overlays the eastern observations and S6 the western observations. The published S5 legend names the western sample despite describing the eastern analysis.

The RFI simulator was checked against msprime for two symmetric two-deme cases. Each of the 12,000-locus comparisons used the expected squared repeat difference derived from msprime coalescence times. The two simulated means agreed within about 1.1 pooled standard errors.
