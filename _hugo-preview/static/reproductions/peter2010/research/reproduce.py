#!/usr/bin/env python3
"""Recompute the main simulation figures of Peter, Wegmann & Excoffier (2010)."""
import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib
import numba

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import msprime
import numpy as np
import scipy
import tskit
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from scipy.special import expit

from analysis_config import SIMULATION
from island import island_genotypes

LOCI = tuple(SIMULATION["loci"])
MAIN = SIMULATION["main"]
ABC = SIMULATION["abc"]
PRIORS = SIMULATION["priors"]
SAMPLE_SIZE = SIMULATION["sample_size"]
ENDPOINTS = tuple(round(SAMPLE_SIZE * fraction) for fraction in MAIN["sampling_endpoints"])
STATS = ("mean_k", "sd_k", "mean_h", "sd_h", "mean_m", "fis")
FIGURE_5_LOCI = MAIN["calibration_loci"]


def log_uniform(rng, lower, upper):
    return np.exp(rng.uniform(np.log(lower), np.log(upper)))


def psc(n0, ratio, time, individuals):
    demography = msprime.Demography()
    demography.add_population(name="population", initial_size=n0,
                              growth_rate=-np.log(ratio) / time)
    demography.add_population_parameters_change(
        time, initial_size=n0 * ratio, growth_rate=0, population="population"
    )
    return demography, {"population": individuals}


def island_sample(rng, focal, individuals, demes=PRIORS["RFI"]["demes"]):
    # The archived sampler assigns the remaining diploids among nonfocal demes.
    counts = np.bincount(rng.integers(1, demes, individuals - focal), minlength=demes)
    counts[0] = focal
    return counts


def mutate(tree_sequence, rate, rng):
    # On each branch, independent Poisson counts of +1 and -1 mutations
    # yield the net change under an unbounded symmetric stepwise model.
    tree = tree_sequence.first()
    parents = tree.parent_array[:tree_sequence.num_nodes]
    children = np.flatnonzero(parents >= 0)
    times = tree_sequence.nodes_time
    lambdas = (times[parents[children]] - times[children]) * (rate / 2)
    steps = np.zeros(tree_sequence.num_nodes, dtype=int)
    steps[children] = rng.poisson(lambdas) - rng.poisson(lambdas)
    alleles = np.zeros_like(steps)
    for node in tree.nodes(order="preorder"):
        parent = parents[node]
        if parent >= 0:
            alleles[node] = alleles[parent] + steps[node]
    return alleles[tree_sequence.samples()].reshape(-1, 2)


def locus_statistics(genotypes, missing=None):
    observed_copies = genotypes if missing is None else genotypes[~missing]
    pairs = genotypes if missing is None else genotypes[~missing.any(axis=1)]
    alleles, counts = np.unique(observed_copies, return_counts=True)
    copies = observed_copies.size
    frequencies = counts / copies
    heterozygosity = (1 - frequencies @ frequencies) * copies / (copies - 1)
    observed_heterozygosity = np.mean(pairs[:, 0] != pairs[:, 1])
    garza_williamson = len(alleles) / (np.ptp(alleles) + 1)
    return len(alleles), heterozygosity, garza_williamson, observed_heterozygosity


def summarize(per_locus):
    k, h, m, observed = per_locus.T
    fis = 1 - observed.sum() / h.sum() if h.sum() else 0
    return k.mean(), k.std(ddof=1), h.mean(), h.std(ddof=1), m.mean(), fis


def simulate(job, fixed=None, demes=PRIORS["RFI"]["demes"],
             deme_size=PRIORS["RFI"]["deme_gene_copies"]):
    seed, model, locus_counts, fixed_focal, *empirical = job
    rng = np.random.default_rng(seed)
    individuals, missing_counts = empirical[0] if empirical else (SAMPLE_SIZE, None)
    parameters = np.full(8, np.nan)
    if model == "PSC":
        size_prior = PRIORS["chimpanzees"]["PSC_current_size"] if empirical else PRIORS["PSC"]["current_size"]
        n0 = log_uniform(rng, *size_prior)
        ratio = log_uniform(rng, *PRIORS["PSC"]["ancestral_ratio"])
        time = log_uniform(rng, *PRIORS["PSC"]["change_time"])
        if fixed is not None:
            n0, ratio, time = fixed
        demography, samples = psc(n0, ratio, time, individuals)
        parameters[:3] = n0, ratio, time
    else:
        migrants = log_uniform(rng, *PRIORS["RFI"]["migration"])
        time = log_uniform(rng, *PRIORS["RFI"]["island_age"])
        focal = fixed_focal if fixed_focal is not None else rng.integers(individuals + 1)
        if fixed is not None:
            migrants, time, focal = fixed
        sample_counts = island_sample(rng, focal, individuals, demes)
        parameters[3:6] = migrants, time, focal / individuals
    shape = rng.uniform(*(PRIORS["chimpanzees"]["mutation_shape"] if empirical else PRIORS["mutation"]["shape"]))
    mean_rate = rng.uniform(*PRIORS["chimpanzees"]["mutation_mean"]) if empirical else PRIORS["mutation"]["mean"]
    parameters[6:] = shape, rng.integers(1, 2**32)
    rates = rng.gamma(shape, mean_rate / shape, size=max(locus_counts))
    if model == "PSC":
        # SampleSet ploidy preserves diploid pairs. Global ploidy sets
        # the demographic scale to gene copies.
        sample_sets = [msprime.SampleSet(count, population=population, ploidy=2)
                       for population, count in samples.items()]
        trees = msprime.sim_ancestry(
            sample_sets, demography=demography, ploidy=1, num_replicates=len(rates),
            random_seed=int(parameters[7]), record_provenance=False
        )
        genotypes = (mutate(ts, rate, rng) for ts, rate in zip(trees, rates, strict=True))
    else:
        size = rng.integers(*PRIORS["chimpanzees"]["RFI_deme_gene_copies"], endpoint=True) if empirical else deme_size
        ancestor = log_uniform(rng, *PRIORS["chimpanzees"]["RFI_ancestral_size"]) if empirical else deme_size
        genotypes = island_genotypes(int(parameters[7]), sample_counts, size, ancestor,
                                     migrants, time, rates)
    if empirical:
        per_locus = []
        for locus, missing_count in zip(genotypes, missing_counts, strict=True):
            missing = np.zeros(locus.size, dtype=bool)
            missing[rng.choice(locus.size, missing_count, replace=False)] = True
            per_locus.append(locus_statistics(locus, missing.reshape(locus.shape)))
        per_locus = np.asarray(per_locus)
    else:
        per_locus = np.array([locus_statistics(locus) for locus in genotypes])
    return parameters, [summarize(per_locus[:count]) for count in locus_counts]


def simulate_batch(executor, rng, count, model, loci, focal=None):
    seeds = rng.integers(1, 2**63, size=count)
    jobs = ((int(seed), model, loci, focal) for seed in seeds)
    rows = list(executor.map(simulate, jobs, chunksize=4))
    parameters, statistics = zip(*rows, strict=True)
    return np.array(parameters), np.array(statistics)


class Neighbors:
    def __init__(self, statistics):
        self.scale = statistics.std(axis=0, ddof=1)
        self.scale[self.scale == 0] = 1
        self.standardized = statistics / self.scale
        self.index = cKDTree(self.standardized)

    def query(self, observed, count):
        scaled = observed / self.scale
        distances, indices = self.index.query(scaled, k=count + 1)
        if distances[-1] > 0:
            weights = np.maximum(0, 1 - (distances[:-1] / distances[-1]) ** 2)
        else:
            weights = np.ones(count)
        if not weights.any():
            weights.fill(1)
        design = np.column_stack((np.ones(count), self.standardized[indices[:-1]] - scaled))
        return indices[:-1], design, weights


def model_choice(references, labels, observed, retained):
    rejection, logistic = [], []
    penalty = ABC["logistic_penalty"]
    count = ABC["rejection_neighbors"]
    for target in observed:
        indices, _, _ = references.query(target, count)
        rejection.append(labels[indices].mean())
        indices, design, weights = references.query(target, retained)
        y = labels[indices]
        if np.all(y == y[0]):
            logistic.append(float(y[0]))
            continue

        def loss(beta):
            linear = design @ beta
            value = weights @ (np.logaddexp(0, linear) - y * linear)
            gradient = design.T @ (weights * (expit(linear) - y))
            return value + penalty * (beta @ beta) / 2, gradient + penalty * beta

        fit = minimize(loss, np.zeros(design.shape[1]), method="BFGS", jac=True)
        if not fit.success and np.linalg.norm(fit.jac, ord=np.inf) > 1e-4:
            raise RuntimeError(f"Local logistic regression failed: {fit.message}")
        logistic.append(expit(fit.x[0]))
    return np.column_stack((logistic, rejection))


def expansion_probabilities(references, ratios, observed, retained):
    lower, upper = np.log10(PRIORS["PSC"]["ancestral_ratio"])
    if upper <= 0 or lower >= 0:
        return np.full(len(observed), float(upper <= 0))
    midpoint = (upper + lower) / 2
    span = upper - lower
    transformed = np.arcsinh(np.tan(np.pi * (np.log10(ratios) - midpoint) / span))
    threshold = np.arcsinh(np.tan(-np.pi * midpoint / span))
    probabilities = []
    for target in observed:
        indices, design, weights = references.query(target, retained)
        y = transformed[indices]
        root_weights = np.sqrt(weights)
        slopes = np.linalg.lstsq(design * root_weights[:, None], y * root_weights,
                                 rcond=None)[0][1:]
        adjusted = y - design[:, 1:] @ slopes
        probabilities.append(np.average(adjusted < threshold, weights=weights))
    return np.asarray(probabilities)


def write_csv(path, header, rows):
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def save(figure, output, number):
    for extension in ("pdf", "png"):
        figure.savefig(output / f"figure-{number}.{extension}", dpi=175)
    plt.close(figure)


def figure1(output):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3), layout="constrained")
    ax = axes[0]
    time = np.linspace(0, 3, 200)
    size = np.exp(np.log(3) * np.minimum(time, 1.8) / 1.8)
    ax.plot(time, size, color="black")
    ax.axvline(1.8, linestyle=":", color=".55")
    ax.set(xticks=[0, 1.8], xticklabels=["0", "$t$"], yticks=[1, 3],
           yticklabels=["$N_0$", "$N_1$"], xlabel="Generations before present",
           ylabel="Population size", title="(a) Population size change")
    ax = axes[1]
    for y, label in zip((.2, .45, .7, .95), ("$d_1$", "$d_2$", "$d_3$", "$d_D$")):
        ax.plot([0, 1.75, 2.07, 3], [y, y, .575, .575], color="black")
        ax.text(.04, y + .025, label)
    ax.text(2.19, .62, "Ancestral deme")
    for bottom in (.2, .45, .7):
        ax.annotate("", xy=(.9, bottom + .24), xytext=(.9, bottom + .01),
                    arrowprops={"arrowstyle": "<->", "color": ".4"})
    ax.text(.95, .575, "$m'$")
    ax.set(xlim=(0, 3.1), ylim=(.08, 1.1), xticks=[0, 2.07],
           xticklabels=["0", "$T$"], yticks=[], xlabel="Generations before present",
           title="(b) Recent finite island model")
    save(fig, output, 1)


def figure2(output, endpoints):
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.6), layout="constrained", sharey=True)
    for panel, (ax, (focal, parameters, probability)) in enumerate(zip(axes, endpoints, strict=True)):
        x, y = np.log10(parameters[:, 3]), np.log10(parameters[:, 4])
        xy = np.column_stack((x, y))
        grid_x = np.linspace(*np.log10(PRIORS["RFI"]["migration"]), 70)
        grid_y = np.linspace(*np.log10(PRIORS["RFI"]["island_age"]), 70)
        grid = np.column_stack([coord.ravel() for coord in np.meshgrid(grid_x, grid_y)])
        neighbors = min(len(x), max(2, int(np.sqrt(len(x)))))
        distance, indices = cKDTree(xy).query(grid, k=np.arange(1, neighbors + 1))
        weights = np.exp(-2 * (distance / np.maximum(distance[:, -1:], 1e-12)) ** 2)
        surface = np.average(probability[indices], weights=weights, axis=1)
        image = ax.pcolormesh(10 ** grid_x, 10 ** grid_y,
                              surface.reshape(len(grid_y), len(grid_x)),
                              cmap="Greys_r", vmin=0, vmax=1, shading="nearest",
                              rasterized=True)
        ax.set(xscale="log", yscale="log", xlabel="Immigrant gene copies per generation ($Nm$)",
               title=f"({chr(ord('a') + panel)}) $S={focal / SAMPLE_SIZE:g}$")
    axes[0].set_ylabel("Island model age ($T$, generations)")
    fig.colorbar(image, ax=axes, label=r"$\Pr(\alpha < 1)$ under PSC")
    save(fig, output, 2)


def expansion_figure(output, bank, retained):
    psc_neighbors = Neighbors(bank["reference_PSC_stats"][:, -1])
    ratios = bank["reference_PSC_parameters"][:, 1]
    endpoints = []
    endpoint_rows = []
    for focal in ENDPOINTS:
        params = bank[f"endpoint_{focal}_parameters"]
        probs = expansion_probabilities(psc_neighbors, ratios,
                                        bank[f"endpoint_{focal}_stats"][:, 0],
                                        retained)
        endpoints.append((focal, params, probs))
        endpoint_rows.extend(zip(params[:, 5], params[:, 3], params[:, 4], probs, strict=True))
    write_csv(output / "figure-2-expansion.csv", ("S", "Nm", "T", "p_expansion"), endpoint_rows)
    figure2(output, endpoints)


def figure3(output, choices, labels):
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.8), layout="constrained", sharex=True)
    positions = np.arange(len(LOCI))
    for ax, model, subset in zip(axes, ("PSC", "RFI"), (labels == 0, labels == 1), strict=True):
        values = 1 - choices[:, subset, :]
        for method, offset, color in ((0, -.17, ".70"), (1, .17, "white")):
            ax.boxplot(values[:, :, method].T, positions=positions + offset, widths=.28,
                       whis=(2.5, 97.5), showfliers=False, patch_artist=True,
                       boxprops={"facecolor": color}, medianprops={"color": "black"},
                       label=("Beaumont" if method == 0 else "Pritchard"))
        ax.axhline(.5, color=".65", linestyle=":")
        ax.set(ylim=(-.03, 1.03), ylabel="Pr(PSC)", title=f"Simulated under {model}")
    axes[0].legend(loc="lower right")
    axes[-1].set(xticks=positions, xticklabels=LOCI, xlabel="Number of loci")
    save(fig, output, 3)


def figure4(output, choices, labels, method=0, number="4"):
    selected_loci = MAIN["assignment_loci"]
    fig, axes = plt.subplots(2, len(selected_loci), figsize=(11, 5.4),
                             layout="constrained", squeeze=False,
                             sharex=True, sharey=True)
    odds = np.geomspace(1, 99, 160)
    thresholds = odds / (1 + odds)
    rows = []
    for row, model in enumerate(("RFI", "PSC")):
        subset = labels == (model == "RFI")
        for col, loci in enumerate(selected_loci):
            ax = axes[row, col]
            probability = choices[LOCI.index(loci), subset, method]
            correct_prob = probability if model == "RFI" else 1 - probability
            correct = (correct_prob[:, None] > thresholds).mean(axis=0)
            wrong = ((1 - correct_prob[:, None]) > thresholds).mean(axis=0)
            rows.extend((model, loci, k, right, incorrect, 1 - right - incorrect)
                        for k, right, incorrect in zip(thresholds, correct, wrong, strict=True))
            ax.fill_between(odds, 0, correct, color=".68", label="Correct")
            ax.fill_between(odds, 1 - wrong, 1, color="black", label="Incorrect")
            ax.set(xscale="log", ylim=(0, 1), xlim=(1, 99))
            ax.set_xticks([1, 4, 19, 99], [".5", ".8", ".95", ".99"])
            if row == 0:
                ax.set_title(f"{loci} loci")
    for row, model in enumerate(("RFI", "PSC")):
        axes[row, 0].set_ylabel(f"{model} simulated fraction")
    fig.supxlabel("Posterior probability threshold ($k$)")
    axes[0, 0].legend(loc="center right", frameon=False)
    write_csv(output / f"figure-{number}-assignments.csv",
              ("true_model", "loci", "threshold", "correct", "incorrect", "unassigned"), rows)
    save(fig, output, number)


def fis_comparison(output, choices, without_fis, labels):
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.7), layout="constrained", sharey=True)
    rows = []
    for ax, model in zip(axes, ("RFI", "PSC"), strict=True):
        subset = labels == (model == "RFI")
        for threshold, color in ((.5, ".20"), (.8, ".55")):
            for method, outcomes, style in (("With FIS", choices, "-"),
                                             ("Without FIS", without_fis, "--")):
                probs = outcomes[:, subset, 0]
                correct = probs if model == "RFI" else 1 - probs
                rates = (correct > threshold).mean(axis=1)
                rows.extend((model, loci, threshold, method, rate)
                            for loci, rate in zip(LOCI, rates, strict=True))
                ax.plot(LOCI, rates, linestyle=style, marker="o", markersize=3,
                        color=color, label=f"{method}, $k={threshold:g}$")
        ax.set(xscale="log", xticks=LOCI, xticklabels=LOCI, ylim=(0, 1.04),
               xlabel="Number of loci", title=f"Simulated under {model}")
    axes[0].set_ylabel("Fraction correctly assigned")
    axes[0].legend(loc="lower right", fontsize="small")
    write_csv(output / "figure-S11-fis-comparison.csv",
              ("true_model", "loci", "threshold", "statistics", "correct"), rows)
    save(fig, output, "S11")


def figure5(output, probabilities, labels):
    boundaries = np.arange(-3, 3.5, .5)
    centers = np.arange(-3.25, 3.5, .5)
    edges = np.r_[-np.inf, boundaries, np.inf]
    finite_probabilities = np.clip(probabilities, 1e-12, 1 - 1e-12)
    odds_rfi = finite_probabilities / (1 - finite_probabilities)
    log_bf = np.log10(odds_rfi)
    groups = np.digitize(log_bf, edges[1:-1])
    rows = []
    for index, center in enumerate(centers):
        subset = groups == index
        rfi_count = int(labels[subset].sum())
        total = subset.sum()
        mean_odds = odds_rfi[subset].mean() if total else np.nan
        expected = mean_odds / (1 + mean_odds)
        rows.append((center, rfi_count, total - rfi_count,
                     rfi_count / total if total else np.nan, expected))
    data = np.asarray(rows)
    fig, ax = plt.subplots(figsize=(8.5, 3.5), layout="constrained")
    ax.bar(centers, data[:, 3], width=.48, color=".72", label="Simulated fraction")
    ax.plot(centers, data[:, 4], "k--o", markersize=3, label="Prediction from mean odds")
    ax.set(xticks=np.r_[-3.5, boundaries, 3.5],
           xticklabels=["<−3"] + [f"{x:g}" for x in boundaries] + [">3"],
           ylim=(0, 1.05), xlabel=r"$\log_{10}$ Bayes factor for RFI",
           ylabel="Fraction generated under RFI")
    ax.legend()
    write_csv(output / "figure-5-calibration.csv",
              ("bin_center", "rfi_count", "psc_count", "observed_rfi", "expected_rfi"), rows)
    save(fig, output, 5)


def versions_record():
    return {package.__name__: package.__version__
            for package in (msprime, tskit, np, scipy, numba, matplotlib)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-per-model", type=int, default=MAIN["reference_per_model"])
    parser.add_argument("--test-per-model", type=int, default=MAIN["test_per_model"])
    parser.add_argument("--endpoint-replicates", type=int, default=MAIN["endpoint_replicates"])
    parser.add_argument("--calibration-per-model", type=int, default=MAIN["calibration_per_model"])
    parser.add_argument("--model-neighbors", type=int, default=ABC["model_neighbors"])
    parser.add_argument("--parameter-neighbors", type=int, default=ABC["parameter_neighbors"])
    parser.add_argument("--seed", type=int, default=MAIN["seed"])
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, default=Path("figures"))
    parser.add_argument("--bank", type=Path, help="Reuse a saved simulation bank")
    parser.add_argument("--simulate-only", action="store_true")
    args = parser.parse_args()
    if args.simulate_only and args.bank:
        parser.error("--simulate-only generates a new bank.")
    if min(args.reference_per_model, args.test_per_model, args.endpoint_replicates,
           args.calibration_per_model, args.workers) < 1:
        parser.error("Simulation counts and worker count must be positive.")
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)
    versions = versions_record()
    configuration = {key: value for key, value in vars(args).items()
                     if key not in {"output", "bank", "workers", "simulate_only"}}

    if args.bank:
        with np.load(args.bank, allow_pickle=False) as archive:
            bank = dict(archive)
        simulation_configuration = json.loads(bank["configuration"].item())
        configuration["simulation_versions"] = simulation_configuration.get("simulation_versions")
        if "reference_extension" in simulation_configuration:
            configuration["reference_extension"] = simulation_configuration["reference_extension"]
        for key in ("seed", "reference_per_model", "test_per_model", "endpoint_replicates",
                    "calibration_per_model"):
            configuration[key] = simulation_configuration[key]
    else:
        if (not 8 <= args.parameter_neighbors < args.reference_per_model
            or not 8 <= args.model_neighbors < 2 * args.reference_per_model
            or 2 * args.reference_per_model <= ABC["rejection_neighbors"]):
            parser.error("The simulation bank must exceed each nearest-neighbor count.")
        bank = {}
        configuration["simulation_versions"] = versions
        # Compile once before starting workers.
        island_genotypes(1, np.array([1, 1]), 200, 200, 1.0, 1.0, np.array([0.0005]))
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            for model in ("PSC", "RFI"):
                for group, count, loci in (
                    ("reference", args.reference_per_model, LOCI),
                    ("test", args.test_per_model, LOCI),
                    ("calibration", args.calibration_per_model, (FIGURE_5_LOCI,)),
                ):
                    print(f"Simulating {model} {group}: {count:,} datasets", flush=True)
                    params, stats = simulate_batch(pool, rng, count, model, loci)
                    bank[f"{group}_{model}_parameters"] = params
                    bank[f"{group}_{model}_stats"] = stats
            for focal in ENDPOINTS:
                print(f"Simulating Figure 2, S = {focal / SAMPLE_SIZE:g}", flush=True)
                params, stats = simulate_batch(pool, rng, args.endpoint_replicates, "RFI",
                                               (MAIN["expansion_loci"],), focal)
                bank[f"endpoint_{focal}_parameters"] = params
                bank[f"endpoint_{focal}_stats"] = stats
        bank["configuration"] = json.dumps(configuration)
        np.savez_compressed(output / "simulation-bank.npz", **bank)

    if args.simulate_only:
        return

    figure1(output)
    psc_stats = bank["reference_PSC_stats"]
    rfi_stats = bank["reference_RFI_stats"]
    if (not 8 <= args.parameter_neighbors < len(psc_stats)
        or not 8 <= args.model_neighbors < len(psc_stats) + len(rfi_stats)
        or len(psc_stats) + len(rfi_stats) <= ABC["rejection_neighbors"]):
        parser.error("The simulation bank must exceed each nearest-neighbor count.")
    expansion_figure(output, bank, args.parameter_neighbors)

    reference = np.concatenate((psc_stats, rfi_stats))
    ref_labels = np.r_[np.zeros(len(psc_stats)), np.ones(len(rfi_stats))]
    test = np.concatenate((bank["test_PSC_stats"], bank["test_RFI_stats"]))
    test_labels = np.r_[np.zeros(len(bank["test_PSC_stats"]), dtype=int),
                        np.ones(len(bank["test_RFI_stats"]), dtype=int)]
    references = [Neighbors(reference[:, index]) for index in range(len(LOCI))]
    choices = np.array([model_choice(index, ref_labels, test[:, col], args.model_neighbors)
                        for col, index in enumerate(references)])
    rows = [(loci, "RFI" if label else "PSC", logistic, rejection)
            for loci, results in zip(LOCI, choices, strict=True)
            for label, (logistic, rejection) in zip(test_labels, results, strict=True)]
    write_csv(output / "figure-3-model-probabilities.csv",
              ("loci", "true_model", "p_rfi_beaumont", "p_rfi_pritchard"), rows)
    figure3(output, choices, test_labels)
    figure4(output, choices, test_labels)
    figure4(output, choices, test_labels, method=1, number="S4")
    without_fis = np.array([
        model_choice(Neighbors(reference[:, col, :-1]), ref_labels, test[:, col, :-1],
                     args.model_neighbors)
        for col in range(len(LOCI))
    ])
    fis_comparison(output, choices, without_fis, test_labels)

    calibration = np.concatenate((bank["calibration_PSC_stats"], bank["calibration_RFI_stats"]))
    calibration_labels = np.r_[np.zeros(len(bank["calibration_PSC_stats"]), dtype=int),
                               np.ones(len(bank["calibration_RFI_stats"]), dtype=int)]
    calibration_results = model_choice(references[LOCI.index(FIGURE_5_LOCI)], ref_labels,
                                       calibration[:, 0], args.model_neighbors)
    figure5(output, calibration_results[:, 0], calibration_labels)
    configuration["figure_5_loci"] = FIGURE_5_LOCI
    configuration["versions"] = versions
    (output / "run.json").write_text(json.dumps(configuration, indent=2) + "\n")


if __name__ == "__main__":
    main()
