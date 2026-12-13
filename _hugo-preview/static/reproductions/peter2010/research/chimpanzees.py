#!/usr/bin/env python3
"""Explore the chimpanzee comparison using the public Becquet et al. input."""
import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import subprocess

import numpy as np
from scipy.stats import gaussian_kde

from analysis_config import DATA, ROOT, SIMULATION
from island import island_genotypes
from reproduce import (ABC, Neighbors, STATS, locus_statistics, model_choice, plt, save,
                       simulate, summarize, write_csv)

CHIMP = SIMULATION["chimpanzees"]
SAMPLES = DATA["samples"]

def genotype_input():
    with (ROOT / DATA["genotypes"]).open(newline="") as stream:
        rows = list(csv.reader(stream, delimiter="\t"))
    markers = rows[0][1:]
    alleles = [row for row in rows[1:] if row and row[0]]
    assert all(a[0] == b[0] for a, b in zip(alleles[::2], alleles[1::2], strict=True))
    assert [int(row[0].split("-")[0]) for row in alleles[::2]] == list(range(1, 85))
    data = np.asarray([list(map(int, row[1:])) for row in alleles]).reshape(-1, 2, len(markers))
    return markers, data


def marker_metadata():
    table = subprocess.check_output(
        ["pdftotext", "-layout", ROOT / DATA["marker_table"], "-"],
        text=True
    )
    metadata = {}
    for line in table.splitlines():
        fields = line.split()
        if len(fields) in (8, 9) and fields[-5].isdigit() and fields[-6].isdigit():
            for name in [fields[0]] + ([fields[2]] if len(fields) == 9 else []):
                metadata[name.upper()] = fields[1], int(fields[-6])
    return metadata


def observed_statistics(markers, data, metadata):
    kept, per_locus = [], []
    for name, genotype in zip(markers, data.transpose(2, 0, 1), strict=True):
        chromosome, motif = metadata[name.upper()]
        if not chromosome.isdigit() or not np.any(genotype >= 0):
            continue
        phase = np.bincount(genotype[genotype >= 0] % motif).argmax()
        missing = (genotype < 0) | (genotype % motif != phase)
        if missing.sum() > CHIMP["max_missing_fraction"] * genotype.size:
            continue
        stats = locus_statistics((genotype - phase) // motif, missing)
        if stats[1] < CHIMP["min_heterozygosity"]:
            continue
        kept.append((name, chromosome, motif, int(missing.sum())))
        per_locus.append(stats)
    return kept, summarize(np.asarray(per_locus))


def summary_matrix(output, number, sample, stats, references, labels, count):
    names = ("K", "SD(K)", "H", "SD(H)", "M", "$F_{IS}$")
    rng = np.random.default_rng(CHIMP["plot_seed"])
    groups = []
    for label, model, color, closest_color in (
        (0, "PSC", "#242424", "#9a9a9a"), (1, "RFI", "#236dc4", "#7924a5")
    ):
        values = references[labels == label]
        neighbors = Neighbors(values)
        selected, _, _ = neighbors.query(np.asarray(stats), count)
        groups.extend([(f"{model} random", color, values[rng.choice(len(values), count, replace=False)]),
                       (f"{model} closest", closest_color, values[selected])])
    fig, axes = plt.subplots(6, 6, figsize=(10.8, 10.8), layout="constrained")
    fig.suptitle(f"Figure {number}. {sample.title()} chimpanzee summaries")
    for row, col in np.ndindex(axes.shape):
        ax = axes[row, col]
        if row == col:
            for _, color, data in groups:
                x = data[:, col]
                if np.ptp(x) > 0:
                    grid = np.linspace(x.min(), x.max(), 80)
                    ax.plot(grid, gaussian_kde(x)(grid), color=color, lw=1)
            ax.axvline(stats[col], color="#bf2222", lw=1.2)
        else:
            for _, color, data in groups:
                ax.scatter(data[:, col], data[:, row], c=color, s=4, alpha=.42, linewidths=0)
            ax.scatter(stats[col], stats[row], facecolors="none", edgecolors="#bf2222",
                       s=27, lw=1.25, zorder=4)
        ax.tick_params(labelsize=7, labelbottom=row == 5, labelleft=col == 0 and row != col)
        if row == 5:
            ax.set_xlabel(names[col])
        if col == 0:
            ax.set_ylabel(names[row])
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color=color, marker="o", linestyle="", label=label)
               for label, color, _ in groups]
    handles.append(Line2D([], [], color="#bf2222", marker="o", markerfacecolor="none",
                          linestyle="", label="Observed"))
    fig.legend(handles=handles, loc="outside lower center", ncol=5, frameon=False)
    save(fig, output, number)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-per-model", type=int, default=CHIMP["reference_per_model"])
    parser.add_argument("--neighbors", type=int, default=CHIMP["neighbors"])
    parser.add_argument("--plot-per-group", type=int, default=CHIMP["plot_per_group"])
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, default=Path("figures/chimpanzees"))
    parser.add_argument("--bank-directory", type=Path)
    parser.add_argument("--simulate-only", action="store_true")
    args = parser.parse_args()
    if args.simulate_only and args.bank_directory:
        parser.error("--simulate-only generates new banks.")
    if args.reference_per_model * 2 <= max(args.neighbors, ABC["rejection_neighbors"]) or args.neighbors < 8:
        parser.error("The simulation bank must exceed each nearest-neighbor count.")
    if not 2 <= args.plot_per_group < args.reference_per_model:
        parser.error("The plot sample size must be smaller than the reference bank per model.")
    args.output.mkdir(parents=True, exist_ok=True)
    markers, data = genotype_input()
    metadata = marker_metadata()
    rng = np.random.default_rng(CHIMP["seed"])
    if not args.bank_directory:
        island_genotypes(1, np.array([1, 1]), 200, 200, 1.0, 1.0, np.array([0.0005]))
    rows, probabilities = [], []
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for sample, entry in SAMPLES.items():
            ids = entry["ids"]
            loci, stats = observed_statistics(markers, data[np.asarray(ids) - 1], metadata)
            filename = f"{sample}-simulations.npz"
            print(f"{sample}: {len(loci)} retained loci", flush=True)
            if args.bank_directory:
                with np.load(args.bank_directory / filename, allow_pickle=False) as bank:
                    references, labels = bank["reference"], bank["labels"]
                    if not np.allclose(stats, bank["observed"], rtol=0, atol=1e-12):
                        raise ValueError(f"Archived summaries do not match the configured data for {sample}.")
            else:
                missing = tuple(row[-1] for row in loci)
                labels = np.repeat([0, 1], args.reference_per_model)
                models = np.repeat(["PSC", "RFI"], args.reference_per_model)
                seeds = rng.integers(1, 2**63, size=len(models))
                jobs = ((int(seed), model, (len(loci),), None, (len(ids), missing))
                        for seed, model in zip(seeds, models, strict=True))
                results = list(pool.map(simulate, jobs, chunksize=4))
                references = np.array([result[1][0] for result in results])
                np.savez_compressed(args.output / filename, reference=references,
                                    labels=labels, observed=stats)
            if args.simulate_only:
                continue
            write_csv(args.output / f"{sample}-loci.csv",
                      ("marker", "chromosome", "repeat_length", "missing_copies"), loci)
            rows.append((sample, len(ids), len(loci), *stats))
            choice = model_choice(Neighbors(references), labels, [np.asarray(stats)], args.neighbors)
            probabilities.append((sample, int((labels == 0).sum()), *choice[0]))
            summary_matrix(args.output, entry["figure"], entry["population"], stats,
                           references, labels, args.plot_per_group)
    if not args.simulate_only:
        write_csv(args.output / "observed.csv", ("sample", "individuals", "loci", *STATS), rows)
        write_csv(args.output / "model-probabilities.csv",
                  ("sample", "reference_per_model", "p_rfi_beaumont", "p_rfi_pritchard"), probabilities)


if __name__ == "__main__":
    main()
