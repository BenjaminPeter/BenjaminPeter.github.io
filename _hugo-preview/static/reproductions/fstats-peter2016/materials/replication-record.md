# Reproduction of Peter (2016)

Benjamin M. Peter, *Admixture, Population Structure, and F-Statistics*, **Genetics** 202(4), 1485–1501. The [published article](https://doi.org/10.1534/genetics.115.183913) supplies the experiment settings and claims. The [copyedited manuscript](fstat_copyeditor.pdf), [LaTeX source](fstat_copyeditor.tex), [supporting figures](supplementary_material.pdf), and [Figure 5 artwork](figures/5.png) are the local references. Figure and equation numbers below follow the article. The local Snakefile assembles existing artwork. The archive supplies no author-generated Figure 5 replicates, original random seeds, or analysis scripts to run the original TreeMix and plotting pipeline.

## Figure 5

[Figure comparison](results/figure5-comparison.png) · [Numerical diagnostics](results/metrics.json) · [Simulator](reproduce.py) · [Renderer and audit](audit.py)

| Panel | Published setup | Implemented analysis and agreement |
| --- | --- | --- |
| **5A. Divergence** | 100 runs of the 466-chromosome, 12-population model. Ten panel splits from 0.01 to 0.18 in units of 4N generations. The paper assigns each population an error rate drawn uniformly from 0 to 0.05, adding singletons and flipping alleles. | 100 runs per seed. Compute finite-sample-corrected outgroup F₃ and between-population pairwise differences π across sites. For each statistic, regress its mean over runs at each split on split time. Seed 2016 gives R² **0.927 / 0.166** for inverted F₃ / π with errors, versus **0.73 / 0.90** in the paper. Clean data give **0.986 / 0.995**. With the reconstructed errors, F₃ has the higher R² in all **11** seeds, with R² ranges **0.902–0.987** for F₃ and **0.002–0.438** for π. [With errors](results/figure5a-errors.csv) · [Clean](results/figure5a-clean.csv) · [Seed and error-rate sensitivity](results/figure5a-seeds.csv) |
| **5B. Admixture F₃** | 301 simulated chromosomes, mixture fraction α from 0 to 0.5 by 0.025. The command lists 100 runs. The prose specifies 200 datasets per fraction. | Follow the prose and use **200** per fraction. Observed and predicted means first fall below zero at **α = 0.075** on the simulated grid, consistent with the reported transition beyond 0.05. RMSE between the simulated and predicted mean per segregating site is **0.000763** across the 21 points. [Plot data](results/figure5b.csv) |
| **5C. Admixture ratios** | 501 chromosomes, a recombining 10,000-site region, and α from 0 to 1 by 0.1. The command lists 100 runs and the prose specifies 200 datasets per fraction. | With **200 one-region estimates per fraction**, mean grid-point MAE is **0.680 / 0.924** for the F₄ / π ratios. With **24 estimates per fraction**, each pooling **100** independent regions, MAE drops to **0.0207 / 0.0186**, close to the archived artwork’s scale. The pooled π ratio has lower MAE at 8 of 11 fractions, including 0 and 0.2 among the first three. [One region](results/figure5c-single.csv) · [Pooled](results/figure5c-pooled.csv) |

In 5A, the reconstructed error process draws a fresh vector of 12 population error rates for each seed. It holds those rates fixed across 100 replicates, flips existing segregating-site allele calls independently, and adds independent Poisson singleton counts with each chromosome’s assigned error rate as its mean. Before singleton additions, independent flips change the expected per-site pairwise difference from π to eᵤ + eᵢ − 2eᵤeᵢ + (1−2eᵤ)(1−2eᵢ)π. The additive term varies across panel populations, even at the same divergence time. The paper leaves the realized rates, exact singleton process, and regression implementation unspecified. This sensitivity grid varies both the coalescent seed and the population error-rate draw. Its outcome is conditional on this error process. The visualization negates F₃, centers each measure at its first-split mean, scales by its own between-population mean range, and draws the 5th and 95th percentiles as whiskers.

In 5B, the pulse occurs at 0.001, the sampled admixed lineage joins its reference at 0.03, and the source split is at 0.3. The prediction uses the survival probability through the pulse and the interval **0.3 − 0.001** in which ancestry lineages can be in separate sources. The code computes a prediction for the summed statistic and divides by the empirical mean segregating-site count for the plot. This is a ratio-of-expectations approximation to the expected per-site value. The simulation boxplots summarize the per-replicate per-site values and use the 5th and 95th percentiles as whiskers. The reproduced interquartile ranges are visibly wider than the archived ones, especially at larger mixture fractions. The published information supports reproducing the sign transition. Its original replicate-level dispersion remains unresolved.

In 5C, the default mapping uses populations 1–5 as reference, α source, target, alternate source, and outgroup. The saved replicates also include an F₄ ratio using population 6 as the outgroup. The audit uses the raw population-5 ratio and raw π ratio. Pooling sums the numerators and denominators before division. Both runs had finite ratios at all reported points. Small nonzero denominators can still produce large errors. Pooling is an explicit sensitivity analysis because the Methods leave the mapping from simulated regions to ratio estimates unspecified.

The paper names [Hudson’s ms](https://doi.org/10.1093/bioinformatics/18.2.337) for simulation and [TreeMix](https://doi.org/10.1371/journal.pgen.1002967) for statistics. The rerun uses msprime’s ms-compatible simulator and allele-frequency or tskit site statistics. The archive artwork provides the direct visual comparison. Its original plotting inputs remain unavailable.

## Figures and claims

The deterministic figures were independently rendered from the model descriptions and equations. The companion displays each rendering beside its manuscript artwork.

| Figure | Reconstruction and comparison |
| --- | --- |
| **1A–B** | Draw the five-tip population tree and add illustrative gene-flow and ancestry edges. The graph reproduces the topology and functional branch roles with schematic coordinates. |
| **2A–P** | Map the four statistics to branch lengths, signed path pairs, and concordant or discordant internal-edge coefficients. The reconstructed table exposes the calculated gene-tree coefficients in the same panel order. |
| **3A–C** | Plot allele-frequency variance, expected heterozygosity, and coalescence probability using a constant-size example with ancestral heterozygosity 0.5 and scaled time. The variance and heterozygosity-loss identities agree pointwise. |
| **4A–C, S2A–C** | Enumerate sampled pairs on concordant and discordant quartet splits. The internal-edge coefficients for the doubled F₂ and F₃ contrasts are +2 and −1, with zero coefficients on terminal edges. |
| **6A–C** | Illustrate a zero disjoint-contrast matrix on a tree, a rank-one pulse, admixture-ratio equality under a simple mixture, and the implied position along a coalescence-time interval. The numerical examples use stated schematic inputs. |
| **7** | Display the computed contrasts for all seven models and the alternative four- and six-deme first-meeting calculations. The coefficient differences and grouping conventions are recorded below. |
| **S1** | Enumerate two independent ancestry draws, with probabilities α², 2α(1−α), and (1−α)². The render labels the α² case on the α edge and checks that the weights sum to one. |
| **S3A–D** | Sum the Eq. 24c distance terms for all three splits. Terminal coefficients vanish. The doubled contrast gives 0 on AB|CD, +2 on AC|BD, and −2 on AD|BC. The equation drawn in the supplement uses the opposite sign to Eq. 24c. |

The rendering script has explicit checks for terminal-edge cancellation, the quartet coefficients, the drift identities, the ancestry weights, and the illustrative admixture ratio. [Rendering source](render_schematics.py)

| Paper location | Evidence chain and status |
| --- | --- |
| **Table 1, Figures 1–4 and S1–S3. Drift, paths and gene genealogies** | Start with the allele-frequency definitions in Eqs. 1, 20a and 24a. Expanding the products gives the pairwise-distance identities in Eqs. 20b and 24b. For a tree, common edges cancel or contribute with signed overlap, leaving the branches drawn in Figures 1 and 3. On an admixture graph, average the signed edge contributions over the ancestry paths in S1. Eqs. 17, 20c and 24c convert the same contrasts to expected coalescence times. In Figure 4 and S2–S3, grouping four sampled lineages by internal branch makes the cancellations explicit. The companion illustrates those cases, and the deterministic checks verify the allele-frequency identities. [Companion](../index.html) · [Supporting figures](supplementary_material.pdf) · [Checks](check-models.mjs) |
| **Eqs. 20b and 24b–26. Tree metrics** | Rewrite the allele-frequency contrasts as sums of pairwise distances, then replace those distances with an additive tree metric. The three-tip contrast measures the path from one tip to the three-way junction. The quartet contrast compares two of the three distance sums in the four-point condition. The two largest sums tie for an additive tree. Identifying the corresponding zero contrast requires the tip ordering. [Equation audit](../index.html#audit) |
| **Figure 5A. Using π for divergence** | In Eq. 21, the outgroup coalescence terms are constant across panel populations under the stipulated outgroup tree. The remaining term is proportional to pairwise differences. This explains the nearly linear clean curves. The simulated error comparison is discrepant. [Rerun](results/figure5a-seeds.csv) · [Raghavan et al.](https://doi.org/10.1038/nature12736), cited for the empirical outgroup F₃ strategy |
| **Figure 5B and S2. Negative F₃** | Post-mixture drift adds a positive term. Mixed ancestry contributes a negative term weighted by 2α(1−α) and by survival to the pulse. The Eq. 22 sign condition agrees with the grid crossing. S2 offers the separate genealogy interpretation through the weighted discordant internal branches. [Rerun](results/figure5b.csv) · [Patterson et al.](https://doi.org/10.1534/genetics.112.145037), cited for the admixture statistic and empirical applications |
| **Figure 6 and S3. F₄ tests, rank and mixture** | With a symmetric quartet, opposing site patterns have equal expectations, so both the F₄ test contrast and D vanish. S3 shows the opposing internal-branch contributions. In Figure 6A, the rank argument concerns disjoint reference/test contrasts that target shared drift. A rank bound on a full matrix with repeated populations can fail because terminal drift adds rank. In Figure 6B–C, the numerator of Eq. 29 is a linear ancestry-weighted contrast under the indicated graph. With contemporaneous sampling and the stated outgroup, the common outgroup coalescence term cancels, giving Eq. 31. The C rerun supports small MAE with pooling. Published applications are citation-based. [Green et al.](https://doi.org/10.1126/science.1188021) · [Reich et al.](https://doi.org/10.1038/nature11258) · [Equation audit](../index.html#audit) |
| **Figure 7. Population structure** | Solve for expected two-lineage meeting or coalescence times, average across pooled demes, and form Eqs. 20c and 24c contrasts. Panmixia gives zero for all statistics. The symmetric island examples have zero F₄. The finite line gives nonzero F₄, and pooling demes on a line can give negative F₃. These signs support the paper’s warning about interpreting admixture tests under population structure. The checks also expose several coefficient differences. [Figure 7 artwork](figures/7.png) · [Model outputs](results/model-checks.json) |

For Figure 7, solving the printed four-deme first-meeting system yields v₁₂, v₁₃, v₁₄ and v₂₃ equal to (13, 25, 32, 16)/(14M). Reflection gives v₂₄ = v₁₃. The F₄ contrast v₁₄ + v₂₃ − v₁₃ − v₂₄ is therefore −1/(7M), and the F₃ contrast v₁₂ + v₂₃ − v₁₃ is 2/(7M). The archived artwork gives −8/(7M) for F₄. On the six-deme line, grouping the demes into three pairs as drawn gives F₃ = −61/(990M), consistent with the artwork’s rounded −0.06/M. An [earlier manuscript](fstat5.tex#L1007) explicitly describes three pooled pairs for F₃. The prose defines a fourth population for F₄ by taking the last two demes separately. That yields F₄ = −14/(55M), opposite the artwork’s sign. Applying that four-population grouping to F₃ gives −17/(90M). Here M is the per-lineage, per-neighbor migration rate. The full coalescent calculations in the model outputs retain same-deme states and confirm the qualitative signs at the stated inputs.

## Rerun

Run from the `interactive` directory. The verified environment used Python 3.12.7, msprime 1.3.3, tskit 0.6.0, NumPy 2.0.2, Matplotlib 3.10.8, Poppler 26.05.0 and Node 24.15.0. The renderer uses Poppler’s `pdftoppm` for the manuscript art.

Replot the bundled replicates and rerun the 11-seed assessment. Drop `--extra-seeds 10` to regenerate only the plots and diagnostics from the bundled replicates.

```sh
python -m pip install -r requirements-reproduction.txt
python replication/audit.py --extra-seeds 10
node replication/check-models.mjs > replication/results/model-checks.json
python replication/render_schematics.py --out rendered-figures
```

Resimulate both banks from scratch and compare them with the companion archives. The second command simulates 26,400 C regions.

Both archives were verified byte for byte. For the pooled verification, A and the 24-replicate B prefixes came from the fresh main rerun. C was regenerated in parallel across its 11 mixture fractions using the same per-fraction seeds as the serial command.

```sh
mkdir -p /tmp/peter2016-rerun
python reproduce.py --seed 2016 --replicates-a 100 --replicates-bc 200 --output /tmp/peter2016-rerun/single.json
python reproduce.py --seed 2016 --replicates-a 100 --replicates-bc 24 --regions-c 100 --output /tmp/peter2016-rerun/pooled.json
cmp /tmp/peter2016-rerun/single.json dist/figure5.json
cmp /tmp/peter2016-rerun/pooled.json dist/figure5-pooled.json
```
