# Genetic landscapes reproducibility companion

Benjamin M. Peter, Desislava Petkova, and John Novembre. Published online November 28, 2019. *Molecular Biology and Evolution* 37(4), 943–951 (April 2020). [Version of record](https://doi.org/10.1093/molbev/msz280).

Open `peter-companion/index.html` or extract the companion ZIP and open its `index.html`. The site uses the Peter, Wegmann and Excoffier (2010) annotation template. The original text is available alongside a searchable claim outline, first-person editorial annotations, and evidence links to figures and tables. The guide and workflow were prepared with AI assistance. Article attribution and license appear in the PDF and reader.

## FEEMS rerun

The companion includes the [public-data FEEMS reproduction record](feems-rerun/README.md), with analysis for Figures 1–2 and S1–S9 and the two supplementary tables. It uses the public Shastry et al. Afro-Eurasian genotype panel, archived regional selection rules and the public Human Origins ascertainment data for the matched subgroup. The workflow archive and saved outputs are available in the project.

## Genotype access

Supplementary Table 1 includes the [27-study availability audit](data/studies-access.csv), with the actual per-study counts recovered in the 4,070-person public AEA release. See [acquisition notes](data-access.md) and [verified downloads](data/verified-downloads.csv) for the original study releases, access routes, and checksums. The downloaded genotype files are in the project's `data/downloads/` directory.

## Run the checks

Run from the workflow root or the app's `research/` directory. Verified with Python 3.12.7, R 4.5.2, and the pinned Python packages below. The checks are deterministic and use no random seed.

```sh
python -m pip install -r analysis/requirements.txt
python analysis/replot.py
Rscript analysis/check_table2.R
```

- `replot.py` uses the 30 R² labels transcribed from Supplementary Figure 5, the 27 study counts in Supplementary Table 1, and the 120 color bars embedded in Supplementary Figure 6. The axis calibration uses 0.12 residual-error units over 270 pixels, with a two-pixel tolerance for ranking. The output is an audit of the published artwork and numbers.
- `check_table2.R` evaluates the released Slatkin torus integral and calculates the ~500 km FST values from the rounded adjacent-deme column. If \(p\) is the adjacent FST as a fraction and \(r=S(d)/S(1)\), the published model gives \(1/[1+(1/p-1)/r]\). The constant multiplying migration cancels. The script carries both columns' rounding at 0.005 percentage points. It reproduces the distance conversion conditionally on the published input. It cannot recover the underlying MCMC migration estimates.
- `outputs/checks.json`, `outputs/s6-residuals.csv`, and `outputs/table2-torus.csv` contain the comparisons. Figure S5 shows five predictors per panel, even though its caption names geography, EEMS, and 10-PC PCA. The numbers are printed R² with the publication's rounding.

## What the checks show

| Source | Verified result |
| --- | --- |
| Supplementary Table 1 | The 27 published study rows sum to 6,030 samples. The main text reports 6,066. The 503 summed study-level locations can count the same place across studies and cannot check the reported 419 distinct locations. |
| Supplementary Table 2 | Four of seven ~500 km values agree within rounding. The predicted versus printed values are CEA 0.319% vs 0.42%, WEA 1.421% vs 1.08%, and SAB 0.495% vs 0.56%. The source of these differences is unresolved. |
| Supplementary Figure 5 | EEMS has higher printed R² than 10-PC PCA in WEA (0.95 vs 0.70) and SEA (0.72 vs 0.70). It has lower printed R² in AEA, CEA, AFR, and SAKS. This is the reported fit metric on the analyzed pairs. |
| Supplementary Figure 6 | WEA favors EEMS in all ten bins, consistent with the caption. SEA favors EEMS in bins 1–5 and PCA in bins 6–10, while the caption describes EEMS as uniformly better. SAKS favors PCA in nine bins, with EEMS lower in bin 4 despite the caption's uniform statement. The digitized bars also show EEMS lower in CEA bins 1–3, 6 and 10. |

## Figure-by-figure record

| Item | Published setup and route through the author workflow | What can be checked or rerun here |
| --- | --- | --- |
| 1a | AEA on a 686-deme graph, 500 km spacing. SNPs → pairwise dissimilarities with `bed2diffs` → EEMS chains → posterior mean map → figure annotations. | Published map and source are available. Exact panel genotypes, coordinates, grid assignment, and chains are needed for a refit. |
| 1b | AEA (4,697 individuals, 370 locations). FlashPCA scores → individual dots and geographic-color group medians. | Published biplot. Exact filtered SNP matrix or PC scores needed. PC signs should be aligned before comparing fits. |
| 2a | Shared relative effective migration legend. Verify labels and transforms in the author plotting code and published legend. | Published legend. No fitted scale recreated. |
| 2b/e/g/h/k/l | WEA, CEA, AFR, SEA, SAKS, SAB EEMS surfaces respectively. Supplementary Table 2 gives 120–240 km spacing and 227–1,437 demes. Panel 2g highlights Nilo-Saharan speakers. | Published maps. No underlying fitted rates or annotations were independently derived. |
| 2c/d/f/i/j/m | WEA, European samples displayed within WEA, CEA, SEA, AFR, and the combined southern African PCA respectively. Gray individual scores and colored medians. | Published biplots. Full genotype inputs or saved scores and display labels needed. |
| S1 | EEMS fit to Human Origins SNP subsets ascertained in French, Chinese, Papuan, or San samples. Migration and diversity surfaces have separate scales. | Published maps. Exact ascertainment-specific filters, sample sets, and posterior outputs needed. |
| S2 | AEA trough mask and posterior migration variance, with matching annotation to 1a. Trough cutoff is more than 95% of retained iterations below the mean. | Published maps. Posterior rates and grid needed. |
| S3 | Regional trough masks for WEA, CEA, AFR, southern Africa (caption label SAHG), and SEA. | Published maps. Posterior rates and grids needed. |
| S4 | Regional posterior variance and mapped grid-fitted sample locations. | Published maps. Posterior rates and projection needed. |
| S5 | Population-pair genetic dissimilarity against geography, EEMS and PCA with 2, 10, 100 PCs. Hexbin plot and simple regression R². | Replot of 30 printed R² labels. No hexbin or regression reconstructed from pairs. Archived `dist_all` lists 2 and 10 PCs, so the route for 100-PC input requires confirmation. |
| S6 | Median absolute fit error within ten equal-count bins of observed genetic distance for EEMS and 10-PC PCA. | Digitized replot of 120 bars. Archived `dist_decile_rsq.R` computes residuals but its released output writes overall R² and does not emit the published bins. Pair-distance matrices and fit/binning details are needed to resolve the caption mismatches. |
| S7 | Genetic distance against geographic distance for six sets of adjacent language groups. | Published panels. Needs harmonized language assignments and pair distances. |
| S8 | Population median absolute EEMS residual normalized by median distance, with categories for selected histories and subsistence. | Published scatterplots. Requires observed and fitted distances and group annotations. |
| S9 | Africa refit after omitting selected samples, including Hadza and Sandawe, with corresponding trough panel. | Published maps. Exact exclusion manifest and posterior draws needed. |
| Table S1 | 27 source studies and counts. | Transcribed rows and sum check. Need exact merged-panel roster to reconcile the text. |
| Table S2 | Panel size, grid, empirical and model-implied FST, and fit comparison against constant migration. | Rounding-aware torus calculation and transcription of the reported fit comparison. Raw genotype and chain files needed for empirical FST and independent model comparison. |

## Author code and full-fit prerequisites

- [Merging pipeline, pinned revision](https://github.com/NovembreLab/eems-merge/tree/584b6a79c04bffe49d70eb9d05ad689853a78070) documents the source files and additional permissions. Public `gvar3` metadata has 8,337 individual records and 482 geographic rows. It describes a broader pool and does not establish the paper panel roster.
- [Analysis pipeline, pinned revision](https://github.com/NovembreLab/eems-around-the-world/tree/c1443ef034f447cc41e1ff90c3b067e04d6f8fa0) contains panels, filter logic, maps, and plotting rules. It does not supply the permission-controlled genotype data or the final chains. The author README calls for `snakemake all` after building the master data and adapting paths. This command was not run. The checked-in Snakefile requests `config/config.yaml` and `config/subset.yaml` while this archive provides their JSON counterparts. Reconciling schema and panel settings is required before a dry run. Configured binaries include PLINK 1.9, FlashPCA, EEMS, a fixed-migration EEMS variant, and R. Retrieve or identify the original EEMS build with external geodesic grid support and the constant-rate variant before treating the pipeline as equivalent.
- Methods describe SNP harmonization, panel-specific filtering (more than 5% sample or 1% SNP missingness removed, plus 200 kb regions around extreme loading SNPs), geodesic grids of roughly 120, 240 and 500 km, four pilots of 2–8 million iterations, and four longer chains of 4–10 million with 500,000 burn-in and 20,000 thinning. The public EEMS YAML defaults specify six pilots, 400,000 burn-in, 4.4 million iterations, and `numThinIter=39999`. The archived JSON has panel overrides and continuations, including 800,000 burn-in for the AEA continuation. Grid filename suffixes are archive keys, not published distances. Exact final settings and sampler seeds require original run files.
- [Released comparison code](https://github.com/NovembreLab/eems-around-the-world/blob/c1443ef034f447cc41e1ff90c3b067e04d6f8fa0/scripts/bf.R) subtracts mean logged quantities from chain files. The supplement labels the figures log Bayes factors. A difference of mean log quantities does not by itself establish a marginal-likelihood ratio. The checked-in script and absent run artifacts do not establish how the final table was produced.

## Source files and attribution

The [Max Planck repository record](https://hdl.handle.net/21.11116/0000-0000-F130-9) hosts the publisher article and supplement. The PDFs are in `sources/`. The article is CC BY 4.0 and the figures are attributed to Peter, Petkova, and Novembre. Supplement figures are direct raster extracts. Tables and labels were transcribed into CSV. The analyses and interactive charts use those local inputs. The companion uses the Peter 2010 reader and bundled Plotly.

| Public PDF | SHA-256 |
| --- | --- |
| Article | `b8cce2706d4b6f4524f70bdc5762fc798a84fcdec5135179342747205547b174` |
| Supplement | `b188660dd2a31fa62294211032a5630dc2703be203e6e71e7e1b956c48ac8e04` |

To rebuild the annotated companion and offline ZIP, run `python annotation/build.py --output /tmp/peter-2019-site --zip /tmp/peter-2019-site.zip` from the project root. Use a new output directory and archive filename. The former figure-only builder remains in `analysis/build_companion.sh`.
