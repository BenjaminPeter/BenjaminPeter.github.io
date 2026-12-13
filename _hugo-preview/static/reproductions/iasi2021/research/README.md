# Iasi, Ringbauer & Peter (2021) reproduction

This workflow reconstructs the extended-pulse theory plots, reruns the ideal power experiment, replots the reported CEU coefficients, refits one archived ALD dataset and evaluates two related diagnostics. The [replication record](REPLICATION.md) identifies the evidence and gaps for every figure. [Alternative derivations](THEORY.md) gives the model assumptions and four derivation routes.

The numerical run used Python 3.12.7 and the pinned dependencies in `requirements.txt`. Install the requirements, then run these commands from the extracted workflow folder.

```sh
python -m pip install -r requirements.txt
python reproduce.py --out results
```

A quick check is `python reproduce.py --replicates 2 --max-segments 1000 --out smoke-results`. Default settings run 100 replicates per combination with up to 100,000 tracts per replicate. The plots cap the likelihood-ratio statistic at 10 as in the paper. The CSV preserves the uncapped values. The full run includes 8,800 fits per model, with the null estimated analytically. Setting `OPENBLAS_NUM_THREADS=1` can reduce thread overhead on shared machines.

To reproduce the archived-data and map comparisons, obtain the authors' repository at revision `c184b4f`. The original matrices, maps and example files remain at the source.

```sh
git clone https://github.com/LeonardoIasi/Extended_Admixture_Pulse.git author-src
git -C author-src checkout --detach c184b4f
python diagnostics.py --author author-src --out results
```

Required author inputs are `Extended_Admixture_Pulse_inferrence/Example_ALD.txt`, `Simulations/Fig_2_Results_corrected/*.txt`, and `Simulations/Recombination_Maps/Scaled_HapMap.txt` and `Scaled_Genetic_AAMap.txt`. The S1 sketch uses the parameter values pictured in `Simulations/config/sim_parameters_new.yaml`. The Figure 5 script embeds the rounded values in published Tables S3–S4.

The scripts write PNG and PDF comparisons, CSV data and JSON checks. A source listing and saved outputs are included in the archive. The separate offline companion opens at `index.html`.

Published article by Leonardo N. M. Iasi, Harald Ringbauer and Benjamin M. Peter, Molecular Biology and Evolution 38(11), 5156–5174, November 2021. [DOI](https://doi.org/10.1093/molbev/msab210) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The paper prose, original published figures and captions used in the companion are attributed to them. The alternate derivations and annotations are editorial additions.
