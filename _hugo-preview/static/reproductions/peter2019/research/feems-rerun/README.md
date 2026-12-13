# FEEMS rerun of Peter, Petkova and Novembre

This reanalysis uses the 4,070-person, 19,954-SNP public Afro-Eurasian (AEA) release prepared by Vivaswat Shastry and colleagues. It uses FEEMS 2.0 with local migration edges and varying deme residual variance. The software revision is `aa890b0e8ef583dd657a6a696af591b732d1d8be`. The published Peter et al. AEA panel had 4,697 individuals and 19,972 SNPs. [Peter et al. version of record](https://doi.org/10.1093/molbev/msz280) · [AEA public dataset](https://zenodo.org/records/15007585) · [FEEMS software](https://github.com/NovembreLab/feems/tree/aa890b0e8ef583dd657a6a696af591b732d1d8be) · [Shastry et al. baseline FEEMS](https://doi.org/10.1371/journal.pgen.1011612).

## Executed results

- The 250-km AEA grid fit converged at migration penalty λ = 3 and variance penalty λq = 1. It used 2,748 vertices, 7,982 edges, and 271 occupied demes. On the 36,585 observed deme pairs, in-sample R² was 0.913 for spatial FEEMS, 0.779 for constant weights with varying residual variance, and 0.384 for 10-PC PCA. Distances were calculated from the public models and measured on FEEMS's standardized deme dissimilarity scale. The published R² values are based on population distances and different data.
- The public AEA global Weir–Cockerham FST was 0.0730, compared with 0.071 in the paper. The six regional estimates ranged from 0.0117 to 0.0618. The Python implementation reproduced the installed PLINK 2 two-population result to printed precision for GR-Cr versus QA using 19,950 usable variants (0.00976062).
- The four ascertainment fits used the same 1,287 AEA individuals and locations, with 40,798–140,170 eligible Human Origins markers per panel. Pairwise correlations among edge log weights ranged from 0.843 to 0.987. Whole-map correlations of the log residual variance parameter ranged from 0.928 to 0.986. These correlations do not test the study's localized diversity patterns at the ascertainment populations.
- The reduced and full fits reached the optimizer's convergence criterion. Six regional sensitivity fits were run at each of λ = 0.3 and 30, and both penalties were also run on the coarse AEA graph. None of the reported FEEMS fits used long-range admixture edges. The AEA penalties come from Shastry et al. and were applied to the regional panels for consistency. The rerun did not retune penalties by cross-validation.
- The approximate barrier transects are recorded in `results/summaries/transects.json`. Results depend on grid and line placement. For example, the coarse-grid Himalayan crossing had median log relative weight −0.275. Along the chosen Sahara transect the median was positive at both resolutions. These lines are descriptive comparisons and do not reproduce the paper's 25 annotated troughs.
- The African sensitivity refit went from 802 to 623 individuals and removed 16 Hadza and 22 Sandawe individuals among other exclusions. The chosen eastern African transect had median log relative weight −0.049 before and +0.031 after exclusions. This is a local descriptive comparison.

## Figure record

| Paper item | Executed FEEMS rerun | Main difference |
| --- | --- | --- |
| 1a–b | 250-km public AEA FEEMS and standardized-dosage PCA | Smaller public panel. The 500-km grid that gives 686 demes appears in S2 and the diagnostics. |
| 2a–m | Migration legend, six regional FEEMS maps, and six PCA views, including the European and combined Southern African panels | Geographic masks and listed population exclusions from the archive were applied within the public AEA panel. Regional genotype sets use the public AEA markers. SEA has 219 individuals instead of 1,054 and does not include the Pan-Asian SNP Consortium panel. |
| S1 | Four FEEMS migration and residual variance maps using French, Han, Papuan-1, and San ascertainment | The public AEA BIM has too few confidently matched markers in these panel-specific public SNP lists. Used sample-ID matching to the original public Human Origins panel files, retaining the 1,287 common individuals. Filtered SNPs at 1% missingness in each panel. |
| S2–S4 | Edge counts below −0.25 log relative weight and edge-weight range across λ = 0.3, 3 and 30 | These are FEEMS penalty sensitivity measures. EEMS posterior probabilities and posterior variances require the original MCMC procedure. |
| S5–S6 | Geography, FEEMS, and PCA fits and equal-count genetic distance bins | Built on matched occupied deme pairs. PCA predictors use within-deme median scores. The bins use median absolute error after separate linear regressions. Metrics are in-sample and on the FEEMS dissimilarity scale. |
| S7 | Pairwise distances for the six annotated language comparisons | Language labels joined by archived population codes. The statistic is mean squared public dosage difference, with per-marker mean imputation. |
| S8 | Population-level summaries of FEEMS deme residuals | A population uses the modal assigned deme. Populations in the same deme share the residual summary. |
| S9 | Public Africa baseline and archived exclusion sensitivity | Recomputed both masks. A transect summary is provided as a descriptive proxy for the selected feature. |
| Table S1 | Used the companion's source inventory and the verified 21-source public AEA panel | Retains the published 27-study table and records the subset separately. |
| Table S2 | Public counts, realized graph spacing, global WC FST, and spatial versus constant-weight FEEMS | Both FEEMS models allow spatial residual variance. Reported fit differences describe in-sample comparisons. The original log Bayes factors and equilibrium-torus FST values require the original EEMS model and its parameterization. |

## Run or render

The workflow ZIP includes the CC BY 4.0 public AEA files, archived region and population annotations, grid shapes, local Natural Earth geography and fitted outputs. The larger public Human Origins archive is available in the project at `data/downloads/originals/L14-EuropeFullyPublic.tar.gz` or through the [Reich Lab public 2014 release](https://reich.hms.harvard.edu/publications). The scripts use the dataset's archived sample-order checks. FEEMS geometric inputs retain supplied coordinates and do not introduce a new random jitter.

```sh
micromamba create -f environment.yml
micromamba activate peter-feems
python -m pip install cartopy==0.24.1 msprime==1.3.3 tskit==0.6.4
python -m pip install --no-deps --no-build-isolation 'git+https://github.com/NovembreLab/feems.git@aa890b0e8ef583dd657a6a696af591b732d1d8be'
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
bash run_workflow.sh /path/to/L14-EuropeFullyPublic.tar.gz
python render.py
```

The workflow runs with Python 3.12.15 and the exact packages recorded in `environment-linux-64.txt`. The PCA seed is 2019. The coarse smoke run used all 4,070 people and 512 systematically spaced SNPs. The code builds the same sparse FEEMS operators and evaluates only the Laplacian gradient entries needed by the optimizer. The bundled check confirms exact sparse-operator equality and gradient agreement at numerical tolerance 10⁻¹². Specifying `FEEMS_WORKERS` controls simultaneous fits and defaults to four. Avoid running large fits concurrently if RAM is limited.

`results/*/fit.npz` contains graph geometry, sample-to-deme assignments and fitted quantities. `results/*/run.json` records the run settings and termination code. `results/summaries/` contains the analysis outputs and direct comparisons. `python render.py` regenerates figures from these saved results. The regional and language rules come from the pinned [Peter analysis archive](https://github.com/NovembreLab/eems-around-the-world/tree/c1443ef034f447cc41e1ff90c3b067e04d6f8fa0) and [merge archive](https://github.com/NovembreLab/eems-merge/tree/584b6a79c04bffe49d70eb9d05ad689853a78070). The report and workflow were prepared with AI assistance.
