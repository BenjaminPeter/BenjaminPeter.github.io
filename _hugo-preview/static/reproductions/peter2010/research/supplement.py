#!/usr/bin/env python3
"""Recreate the supplementary simulation figures and coverage table."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import cycle, product
from pathlib import Path

import numpy as np
from matplotlib.colors import BoundaryNorm, ListedColormap
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

from analysis_config import DATA, SIMULATION
from reproduce import (ABC, LOCI, PRIORS, SAMPLE_SIZE, Neighbors, figure4, island_genotypes, model_choice,
                       plt, save, simulate, simulate_batch, write_csv)

SUP = SIMULATION["supplement"]
S10 = SIMULATION["s10"]
SUPPLEMENT_LOCI = tuple(SUP["loci"])
psc_scenarios, rfi_scenarios = SUP["psc_scenarios"], SUP["rfi_scenarios"]
PSC_CASES = tuple(product(psc_scenarios["current_sizes"], psc_scenarios["ratios"],
                          psc_scenarios["change_times"]))
RFI_CASES = tuple((m, t, round(SAMPLE_SIZE * s)) for s, m, t in
                  product(rfi_scenarios["sampling_fractions"], rfi_scenarios["migration"],
                          rfi_scenarios["ages"]))
ISLAND_CASES = SUP["island_scenarios"]
LEVELS = tuple(SUP["coverage_levels"])
PSC_PRIORS, RFI_PRIORS = PRIORS["PSC"], PRIORS["RFI"]
n0_low, n0_high = PSC_PRIORS["current_size"]
t_low, t_high = PSC_PRIORS["change_time"]
mutation_mean = PRIORS["mutation"]["mean"]
PARAMETERS = {
    "PSC": (("tau", np.log10(t_low / n0_high), np.log10(t_high / n0_low), True),
            ("theta", np.log10(2 * mutation_mean * n0_low),
             np.log10(2 * mutation_mean * n0_high), True),
            ("a", *np.log10(PSC_PRIORS["ancestral_ratio"]), True)),
    "RFI": (("Nm", *np.log10(RFI_PRIORS["migration"]), True),
            ("T", *np.log10(RFI_PRIORS["island_age"]), True), ("S", 0, 1, False)),
}


def draw(pool, rng, model, count, focal=None, fixed=None,
         demes=PRIORS["RFI"]["demes"], size=PRIORS["RFI"]["deme_gene_copies"]):
    seeds = rng.integers(1, 2**63, size=count)
    jobs = ((int(seed), model, SUPPLEMENT_LOCI, focal) for seed in seeds)
    worker = partial(simulate, fixed=fixed, demes=demes, deme_size=size)
    parameters, statistics = zip(*pool.map(worker, jobs, chunksize=4), strict=True)
    return np.asarray(parameters), np.asarray(statistics)


def simulation_bank(output, workers, replicates, endpoints, island_replicates):
    rng = np.random.default_rng(SUP["seed"])
    arrays = {}
    island_genotypes(1, np.array([1, 1]), 200, 200, 1.0, 1.0, np.array([0.0005]))
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for model, cases in (("PSC", PSC_CASES), ("RFI", RFI_CASES)):
            print(f"{model}: {len(cases)} fixed scenarios", flush=True)
            simulations = [draw(pool, rng, model, replicates, fixed=case)[1] for case in cases]
            arrays[f"fixed_{model}"] = np.asarray(simulations)
        for focal in (0, SAMPLE_SIZE):
            print(f"RFI model choice at S={focal / SAMPLE_SIZE:g}", flush=True)
            params, stats = draw(pool, rng, "RFI", endpoints, focal=focal)
            arrays[f"endpoint_{focal}_params"] = params
            arrays[f"endpoint_{focal}_stats"] = stats
        for number, (demes, diploids) in enumerate(ISLAND_CASES[1:], start=1):
            print(f"RFI robustness scenario: {demes} demes of {diploids} diploids", flush=True)
            _, arrays[f"islands_{number}"] = draw(pool, rng, "RFI", island_replicates,
                                                   demes=demes, size=2 * diploids)
    bank = output / "supplement-simulation-bank.npz"
    np.savez_compressed(bank, **arrays)
    return bank


def parameter_coordinates(model, values):
    if model == "PSC":
        n0, ratio, time = values[:, :3].T
        return np.log10(np.column_stack((time / n0, 2 * PRIORS["mutation"]["mean"] * n0, ratio)))
    return np.column_stack((np.log10(values[:, 3:5]), values[:, 5]))


def posterior_summaries(reference_stats, reference_params, targets, specs, retained=ABC["parameter_neighbors"],
                        truths=None):
    neighbors = Neighbors(reference_stats)
    limits = np.array([(low, high) for _, low, high, _ in specs])
    low, high = limits.T
    scaled = np.clip((reference_params - low) / (high - low), 1e-6, 1 - 1e-6)
    transformed = np.log(np.tan(np.pi * scaled / 2))
    modes = np.empty((len(targets), len(specs)))
    covered = np.zeros((len(targets), len(specs), len(LEVELS)), dtype=bool)
    edges = np.linspace(0, 1, 81)
    centers = (edges[1:] + edges[:-1]) / 2
    for index, target in enumerate(targets):
        selected, design, weights = neighbors.query(target, retained)
        root_weights = np.sqrt(weights)[:, None]
        coefficients = np.linalg.lstsq(design * root_weights,
                                        transformed[selected] * root_weights, rcond=None)[0]
        adjusted = (2 / np.pi) * np.arctan(np.exp(np.clip(
            transformed[selected] - design[:, 1:] @ coefficients[1:], -700, 700)))
        for column in range(len(specs)):
            density = np.histogram(adjusted[:, column], bins=edges, weights=weights)[0]
            density = gaussian_filter1d(density, 1.4, mode="reflect")
            modes[index, column] = low[column] + centers[density.argmax()] * (high[column] - low[column])
            if truths is not None:
                truth = (truths[index, column] - low[column]) / (high[column] - low[column])
                if 0 <= truth <= 1:
                    truth_bin = min(int(truth * len(density)), len(density) - 1)
                    greater_mass = density[density > density[truth_bin]].sum() / density.sum()
                    covered[index, column] = greater_mass < np.asarray(LEVELS)
    return modes, covered


def grouped_boxes(ax, groups, labels, colors):
    offsets = (np.arange(len(colors)) - (len(colors) - 1) / 2) * .23
    for index, (offset, color) in enumerate(zip(offsets, colors, strict=True)):
        ax.boxplot([group[index] for group in groups],
                   positions=np.arange(len(groups)) + offset, widths=.20, whis=(2.5, 97.5),
                   showfliers=False, patch_artist=True, boxprops={"facecolor": color},
                   medianprops={"color": "black"})
    ax.set_xticks(range(len(labels)), labels)
    ax.tick_params(axis="x", labelsize=8)


def fixed_scenarios(output, model, base, bank):
    cases = PSC_CASES if model == "PSC" else RFI_CASES
    specs = PARAMETERS[model]
    ncols = 1 if model == "PSC" else len(rfi_scenarios["sampling_fractions"])
    fig, axes = plt.subplots(3, ncols, figsize=(10, 8), squeeze=False, layout="constrained")
    fig.suptitle(f"Figure {'S1' if model == 'PSC' else 'S2'}. Posterior modes under {model}")
    reference = base[f"reference_{model}_stats"]
    params = parameter_coordinates(model, base[f"reference_{model}_parameters"])
    targets = bank[f"fixed_{model}"]
    estimates = []
    for index, loci in enumerate(SUPPLEMENT_LOCI):
        observations = targets[:, :, index].reshape(-1, targets.shape[-1])
        modes, _ = posterior_summaries(reference[:, LOCI.index(loci)], params, observations, specs)
        estimates.append(modes.reshape(len(cases), targets.shape[1], len(specs)))
    estimates = np.stack(estimates, axis=1)
    if model == "PSC":
        truths = np.array([(time / n0, 2 * PRIORS["mutation"]["mean"] * n0, a) for n0, a, time in cases])
        labels = [f"{n0:,}\n{a:g}" for n0, a, _ in cases]
        order = (1, 0, 2)
    else:
        truths = np.array([(m, t, focal / SAMPLE_SIZE) for m, t, focal in cases])
        per_column = len(rfi_scenarios["migration"]) * len(rfi_scenarios["ages"])
        labels = [f"{m:g}\n{t:,}" for m, t, _ in cases[:per_column]]
        order = (0, 1, 2)
    rows = []
    for column, (parameter, _, _, logged) in enumerate(specs):
        values = estimates[..., column]
        if logged:
            values = 10 ** values
        for case_num, case in enumerate(cases):
            for loci, run in zip(SUPPLEMENT_LOCI, values[case_num], strict=True):
                rows.extend((case_num, *case, parameter, loci, replicate, truths[case_num, column], v)
                            for replicate, v in enumerate(run, start=1))
        row = order.index(column)
        for panel, ax in enumerate(axes[row]):
            selected = slice(None) if model == "PSC" else slice(per_column * panel, per_column * (panel + 1))
            shades = (".90", ".65", ".42") if len(SUPPLEMENT_LOCI) == 3 else tuple(
                str(shade) for shade in np.linspace(.90, .42, len(SUPPLEMENT_LOCI)))
            grouped_boxes(ax, values[selected], labels, shades)
            for i, true in enumerate(truths[selected, column]):
                ax.hlines(true, i - .38, i + .38, color=".4", linestyles=":", linewidth=1)
            ax.set_ylabel(f"Estimated {parameter}")
            if logged:
                ax.set_yscale("log")
            if model == "RFI" and row == 0:
                ax.set_title(f'S = {rfi_scenarios["sampling_fractions"][panel]:g}')
            if row == 2:
                ax.set_xlabel("Current size / size ratio" if model == "PSC" else "Nm / T (generations)")
    axes[0, -1].plot([], [], color=".65",
                    label=f"{', '.join(map(str, SUPPLEMENT_LOCI))} loci from left to right")
    axes[0, -1].legend(loc="upper left", fontsize="small")
    number = "S1" if model == "PSC" else "S2"
    write_csv(output / f"figure-{number}-modes.csv",
              ("scenario", *(("N0", "a", "t") if model == "PSC" else ("Nm", "T", "focal_diploids")),
               "parameter", "loci", "replicate", "true_value", "posterior_mode"), rows)
    save(fig, output, number)


def coverage(output, base):
    published = DATA["published_coverage"]
    fig, axes = plt.subplots(2, 3, figsize=(10, 6.4), sharey=True, layout="constrained")
    fig.suptitle("Figure S3. Coverage of posterior credible regions")
    bins, table = [], []
    for row, model in enumerate(("PSC", "RFI")):
        specs = PARAMETERS[model]
        reference = base[f"reference_{model}_stats"][:, LOCI.index(SUP["coverage_loci"])]
        params = parameter_coordinates(model, base[f"reference_{model}_parameters"])
        observations = base[f"calibration_{model}_stats"][:, 0]
        truth = parameter_coordinates(model, base[f"calibration_{model}_parameters"])
        modes, covered = posterior_summaries(reference, params, observations, specs, truths=truth)
        for column, (name, _, _, logged) in enumerate(specs):
            ax = axes[row, column]
            groups = np.array_split(np.argsort(modes[:, column]), min(SUP["coverage_bins"], len(modes)))
            x = np.array([np.median(modes[g, column]) for g in groups])
            values = np.array([covered[g, column].mean(axis=0) for g in groups])
            for idx, (level, color) in enumerate(zip(LEVELS, cycle(("#333333", "#2762aa", "#bc3e34", "#386b5c")))):
                ax.plot(x, values[:, idx], color=color, lw=1.3, label=f"{level:.0%}")
                ax.axhline(level, color=color, ls=":", lw=.9)
                bins.extend((model, name, i + 1, xx, level, len(g), rate)
                            for i, (xx, g, rate) in enumerate(zip(x, groups, values[:, idx], strict=True)))
                table.append((model, name, level, len(truth), 100 * covered[:, column, idx].mean(),
                              published[model][name].get(str(level), "")))
            ax.set(title=f"{model} · {name}", ylim=(0, 1.03),
                   xlabel=f"log₁₀({name}) posterior mode" if logged else f"{name} posterior mode")
        axes[row, 0].set_ylabel("Coverage")
    axes[0, -1].legend(ncol=3, loc="lower center", frameon=False, fontsize="small")
    write_csv(output / "figure-S3-coverage-bins.csv",
              ("model", "parameter", "bin", "median_mode_coordinate", "hpd", "n", "coverage"), bins)
    write_csv(output / "table-S1-coverage.csv",
              ("model", "parameter", "nominal_hpd", "test_n", "recreated_percent", "published_percent"), table)
    save(fig, output, "S3")


def reference_choices(base, test, loci, include_fis=True):
    columns = slice(None) if include_fis else slice(None, -1)
    index = LOCI.index(loci)
    references = [base[f"reference_{model}_stats"][:, index, columns]
                  for model in ("PSC", "RFI")]
    return score_models(references, test[:, columns])


def score_models(references, test):
    labels = np.repeat((0, 1), [len(ref) for ref in references])
    return model_choice(Neighbors(np.concatenate(references)), labels, test, ABC["model_neighbors"])


def model_choice_surface(ax, x, y, correct, bounds):
    xlim, ylim = bounds
    points = np.column_stack((np.log10(x), np.log10(y)))
    grid_x = np.linspace(*np.log10(xlim), 54)
    grid_y = np.linspace(*np.log10(ylim), 54)
    lo = np.log10((xlim[0], ylim[0]))
    extent = np.log10((xlim[1], ylim[1])) - lo
    grid = np.column_stack([p.ravel() for p in np.meshgrid(grid_x, grid_y)])
    distance, indices = cKDTree((points - lo) / extent).query((grid - lo) / extent, k=SUP["surface_neighbors"])
    weights = np.exp(-2 * (distance / np.maximum(distance[:, [-1]], 1e-12)) ** 2)
    rate = np.average(correct[indices], axis=1, weights=weights)
    cmap = ListedColormap(["#191919", "#4c4c4c", "#838383", "#b7b7b7", "#e0e0e0", "#ffffff"])
    norm = BoundaryNorm([0, .5, .6, .7, .8, .9, 1.000001], cmap.N)
    image = ax.pcolormesh(10 ** grid_x, 10 ** grid_y, rate.reshape(grid_y.size, grid_x.size),
                          cmap=cmap, norm=norm, shading="nearest", rasterized=True)
    ax.set(xscale="log", yscale="log", xlim=xlim, ylim=ylim)
    return image


def choice_surfaces(output, base, bank, standard):
    for model, number in (("RFI", "S7"), ("PSC", "S8")):
        fig, axes = plt.subplots(len(SUPPLEMENT_LOCI), 2, figsize=(8.3, 8.7),
                                 layout="constrained", squeeze=False)
        fig.suptitle(f"Figure {number}. Correct assignment across {model} parameters")
        rows = []
        for row, loci in enumerate(SUPPLEMENT_LOCI):
            for col, ax in enumerate(axes[row]):
                if model == "RFI":
                    focal = (SAMPLE_SIZE, 0)[col]
                    params = bank[f"endpoint_{focal}_params"]
                    choices = reference_choices(base, bank[f"endpoint_{focal}_stats"][:, row], loci)
                    x, y = params[:, 3:5].T
                    bounds, labels = (RFI_PRIORS["migration"], RFI_PRIORS["island_age"]), ("Nm", "T (generations)")
                    title = f"S = {focal / SAMPLE_SIZE:g}"
                    correct = choices[:, 0] > .5
                else:
                    params = base["test_PSC_parameters"]
                    x, y = params[:, (0 if col == 0 else 2)], params[:, 1]
                    bounds = (PSC_PRIORS["current_size"] if col == 0 else PSC_PRIORS["change_time"],
                              PSC_PRIORS["ancestral_ratio"])
                    labels = ("Current size N₀" if col == 0 else "t (generations)", "Size ratio a")
                    title = labels[0]
                    correct = standard[LOCI.index(loci)][:len(params), 0] < .5
                image = model_choice_surface(ax, x, y, correct, bounds)
                ax.set(title=f"{loci} loci · {title}", xlabel=labels[0], ylabel=labels[1])
                rows.extend((loci, title, a, b, int(c)) for a, b, c in zip(x, y, correct, strict=True))
        cb = fig.colorbar(image, ax=axes, ticks=[.25, .55, .65, .75, .85, .95], shrink=.65)
        cb.ax.set_yticklabels(["<50%", "50–60%", "60–70%", "70–80%", "80–90%", "≥90%"])
        cb.set_label("Locally estimated correct assignment")
        write_csv(output / f"figure-{number}-classification.csv",
                  ("loci", "panel", "x_parameter", "y_parameter", "correct"), rows)
        save(fig, output, number)


def robustness(output, base, bank, standard, labels):
    groups, positions, rows = [], [], []
    for index, loci in enumerate(SUPPLEMENT_LOCI):
        groups.append([1 - standard[LOCI.index(loci)][labels == 1, 0]])
        for number in range(1, len(ISLAND_CASES)):
            scores = reference_choices(base, bank[f"islands_{number}"][:, index], loci)
            groups[-1].append(1 - scores[:, 0])
        for number, ((demes, size), probabilities) in enumerate(zip(ISLAND_CASES, groups[-1], strict=True)):
            positions.append(f"{demes}/{size}\n{loci} loci" if number == len(ISLAND_CASES) // 2 else f"{demes}/{size}")
            rows.extend((loci, demes, size, float(p)) for p in probabilities)
    fig, ax = plt.subplots(figsize=(10, 3.6), layout="constrained")
    ax.boxplot([values for group in groups for values in group], whis=(2.5, 97.5), showfliers=False)
    ax.set(xticks=np.arange(1, len(positions) + 1), xticklabels=positions, ylim=(0, 1.02),
           ylabel="Pr(PSC)", xlabel="Demes / diploids per deme", title="Figure S9. Island model robustness")
    for threshold in (index * len(ISLAND_CASES) + .5 for index in range(1, len(groups))):
        ax.axvline(threshold, color=".7", ls=":")
    write_csv(output / "figure-S9-probabilities.csv", ("loci", "demes", "diploids_per_deme", "p_psc"), rows)
    save(fig, output, "S9")


def reference_size_figure(output, references, test, labels, counts):
    fig, ax = plt.subplots(figsize=(7, 3.6), layout="constrained")
    groups, rows = [], []
    for count in counts:
        scores = score_models([ref[:count] for ref in references], test)
        groups.append([1 - scores[labels == label, 0] for label in (1, 0)])
        rows.extend((count, "RFI" if label else "PSC", 1 - p)
                    for label, p in zip(labels, scores[:, 0], strict=True))
    grouped_boxes(ax, groups, [f"{count:,}" for count in counts], (".63", "white"))
    ax.plot([], [], "s", color=".63", label="RFI")
    ax.plot([], [], "s", color="white", markeredgecolor="black", label="PSC")
    ax.legend(frameon=False)
    ax.set(ylabel="Pr(PSC)", xlabel="Reference datasets per model",
           title=f'Figure S10. Reference bank size at {S10["loci"]} loci', ylim=(0, 1.02))
    write_csv(output / "figure-S10-probabilities.csv", ("reference_per_model", "true_model", "p_psc"), rows)
    save(fig, output, "S10")


def fis_boxplots(output, standard, without, labels):
    fig, axes = plt.subplots(2, 1, figsize=(8.5, 6.3), sharex=True, layout="constrained")
    fig.suptitle("Figure S11. Model probabilities with and without the inbreeding coefficient")
    rows = []
    for ax, label in zip(axes, (1, 0), strict=True):
        groups = [[1 - series[col][labels == label, 0] for series in (standard, without)]
                  for col in range(len(LOCI))]
        grouped_boxes(ax, groups, LOCI, (".62", "white"))
        for loci, pair in zip(LOCI, groups, strict=True):
            for has_fis, probabilities in zip((True, False), pair, strict=True):
                rows.extend((loci, "RFI" if label else "PSC", has_fis, p) for p in probabilities)
        ax.set(ylabel="Pr(PSC)", title=f"Simulated under {'RFI' if label else 'PSC'}",
               ylim=(0, 1.02))
    axes[0].plot([], [], "s", color=".62", label="With FIS")
    axes[0].plot([], [], "s", color="white", markeredgecolor="black", label="Without FIS")
    axes[0].legend(frameon=False, ncol=2)
    axes[-1].set_xlabel("Number of loci")
    write_csv(output / "figure-S11-probabilities.csv", ("loci", "true_model", "with_fis", "p_psc"), rows)
    save(fig, output, "S11")


def render(output, base, bank, include_s10=True):
    if min(len(base[f"reference_{model}_stats"]) for model in ("PSC", "RFI")) * 2 <= max(ABC["rejection_neighbors"], ABC["model_neighbors"]):
        raise ValueError("The base bank must exceed the ABC neighbor counts.")
    if min(len(base["test_PSC_parameters"]), *(len(bank[f"endpoint_{s}_params"]) for s in (0, SAMPLE_SIZE))) < SUP["surface_neighbors"]:
        raise ValueError("The surface requires at least as many datasets as neighbors.")
    print("Estimating posterior modes and coverage", flush=True)
    fixed_scenarios(output, "PSC", base, bank)
    fixed_scenarios(output, "RFI", base, bank)
    coverage(output, base)
    print("Estimating supplementary model probabilities", flush=True)
    test = np.concatenate([base[f"test_{model}_stats"] for model in ("PSC", "RFI")])
    labels = np.concatenate([np.full(len(base[f"test_{model}_stats"]), label)
                             for label, model in enumerate(("PSC", "RFI"))])
    standard, without = (np.array([
        reference_choices(base, test[:, col], loci, include_fis)
        for col, loci in enumerate(LOCI)
    ]) for include_fis in (True, False))
    figure4(output, standard, labels, method=1, number="S4")
    choice_surfaces(output, base, bank, standard)
    robustness(output, base, bank, standard, labels)
    if include_s10:
        index = LOCI.index(S10["loci"])
        references = [base[f"reference_{model}_stats"][:, index] for model in ("PSC", "RFI")]
        reference_size_figure(output, references, test[:, index], labels, SUP["legacy_s10_sizes"])
    fis_boxplots(output, standard, without, labels)


def larger_reference_banks(output, base, counts, workers, reuse, simulate_only=False):
    index = LOCI.index(S10["loci"])
    test = [base[f"test_{model}_stats"][:, index] for model in ("PSC", "RFI")]
    labels = np.repeat((0, 1), [len(rows) for rows in test])
    if reuse:
        with np.load(reuse, allow_pickle=False) as existing:
            references = [existing[model] for model in ("PSC", "RFI")]
    else:
        references = [base[f"reference_{model}_stats"][:, index] for model in ("PSC", "RFI")]
        rng = np.random.default_rng(S10["seed"])
        island_genotypes(1, np.array([1, 1]), 200, 200, 1.0, 1.0, np.array([0.0005]))
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for index, model in enumerate(("PSC", "RFI")):
                remaining = max(counts) - len(references[index])
                batches = [references[index]]
                while remaining > 0:
                    count = min(S10["batch_size"], remaining)
                    print(f"Figure S10 {model}: adding {count:,} reference datasets", flush=True)
                    _, values = simulate_batch(pool, rng, count, model, (S10["loci"],))
                    batches.append(values[:, 0])
                    remaining -= count
                references[index] = np.concatenate(batches)
        np.savez_compressed(output / "figure-S10-reference-bank.npz",
                            PSC=references[0], RFI=references[1])
    if min(map(len, references)) < max(counts):
        raise ValueError("The Figure S10 bank is smaller than the largest requested size.")
    if not simulate_only:
        reference_size_figure(output, references, np.concatenate(test), labels, counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-bank", type=Path, default=Path("figures/simulation-bank.npz"))
    parser.add_argument("--output", type=Path, default=Path("figures/supplement"))
    parser.add_argument("--bank", type=Path)
    parser.add_argument("--replicates", type=int, default=SUP["replicates"])
    parser.add_argument("--endpoints", type=int, default=SUP["endpoints"])
    parser.add_argument("--island-replicates", type=int, default=SUP["island_replicates"])
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--simulate-only", action="store_true")
    parser.add_argument("--s10-sizes", type=int, nargs=3, metavar="N",
                        help="Run only Figure S10 at these reference sizes per model")
    parser.add_argument("--s10-bank", type=Path, help="Reuse an extended Figure S10 reference bank")
    parser.add_argument("--skip-s10", action="store_true")
    args = parser.parse_args()
    if args.simulate_only and (args.bank or args.s10_bank):
        parser.error("--simulate-only generates a new bank.")
    if min(args.replicates, args.endpoints, args.island_replicates, args.workers) < 1:
        parser.error("Counts must be positive.")
    args.output.mkdir(parents=True, exist_ok=True)
    if args.s10_sizes is not None:
        minimum = max(ABC["rejection_neighbors"], ABC["model_neighbors"]) // 2 + 1
        if sorted(set(args.s10_sizes)) != args.s10_sizes or args.s10_sizes[0] < minimum:
            parser.error(f"Provide three increasing Figure S10 reference sizes of at least {minimum}.")
        with np.load(args.base_bank, allow_pickle=False) as base:
            larger_reference_banks(args.output, base, args.s10_sizes, args.workers, args.s10_bank, args.simulate_only)
        return
    bank_path = args.bank or simulation_bank(args.output, args.workers, args.replicates,
                                             args.endpoints, args.island_replicates)
    if not args.simulate_only:
        with np.load(args.base_bank, allow_pickle=False) as base, np.load(bank_path, allow_pickle=False) as bank:
            render(args.output, base, bank, include_s10=not args.skip_s10)


if __name__ == "__main__":
    main()
