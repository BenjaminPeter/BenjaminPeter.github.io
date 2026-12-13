#!/usr/bin/env python3
"""Re-run Figure 5 with msprime's Hudson ms-compatible simulator."""
import argparse
import json
from pathlib import Path

import msprime
from msprime.cli import create_simulation_runner, get_mspms_parser
import numpy as np

A = ("466 {n} -t 100 -r 10 100000 -I 12 22 6 61 49 57 33 43 34 40 84 13 24 "
     "-en 0 2 7.2 -en 0 3 .2 -en 0 4 .4 -en 0 5 .2 -en 0 6 4.4 -en 0 7 3.2 "
     "-en 0 8 4.8 -en 0 9 .2 -en 0 10 3.2 -en 0 11 .2 -en 0 12 .7 "
     "-ej .01 2 1 -ej .02 3 1 -ej .04 4 1 -ej .06 5 1 -ej .08 6 1 "
     "-ej .1 7 1 -ej .12 8 1 -ej .14 9 1 -ej .16 10 1 -ej .18 11 1 -ej .3 12 1")
B = ("301 {n} -t 10 -I 4 100 100 100 1 -es .001 2 {alpha} "
     "-ej .03 2 1 -ej .03 5 3 -ej .3 3 1 -ej .31 4 1")
C = ("501 {n} -t 50 -r 50 10000 -I 6 100 100 100 100 100 1 -es .001 3 {alpha} "
     "-ej .03 3 2 -ej .03 7 4 -ej .1 2 1 -ej .2 4 1 -ej .3 5 1 -ej .31 6 1")
SIZES_A = [22, 6, 61, 49, 57, 33, 43, 34, 40, 84, 13, 24]


def tree_sequences(command, n, rng, alpha=0):
    seeds = rng.integers(1, 2**30, size=3)
    args = command.format(n=n, alpha=alpha).split() + ["-seeds", *map(str, seeds)]
    runner = create_simulation_runner(get_mspms_parser(), args)
    yield from runner.simulator.run_replicates(n, mutation_rate=runner.mutation_rate)


def replicates(command, n, rng, alpha=0):
    for ts in tree_sequences(command, n, rng, alpha):
        yield ts.genotype_matrix()


def frequencies(genotypes, sizes):
    chunks = np.split(genotypes, np.cumsum(sizes)[:-1], axis=1)
    return np.asarray([group.mean(axis=1) for group in chunks])


def f3(x, a, b, n):
    return (x - a) * (x - b) - x * (1 - x) / (n - 1)


def pi(x, y):
    return x + y - 2 * x * y


def ratio(num, den):
    return float(num / den) if abs(den) > 1e-12 else None


def panel_a(n, seed, error_max):
    rng = np.random.default_rng([seed, 1])
    rates = rng.uniform(0, error_max, len(SIZES_A))
    sample_rates = np.repeat(rates, SIZES_A)
    clean, errors = [], []

    def statistics(genotypes):
        u, *panel, o = frequencies(genotypes, SIZES_A)
        return [[float(x.sum()), float(y.sum())]
                for x, y in [(f3(o, u, p, SIZES_A[-1]), pi(u, p)) for p in panel]]

    for genotypes in replicates(A, n, rng):
        clean.append(statistics(genotypes))
        noisy = genotypes ^ (rng.random(genotypes.shape) < sample_rates)
        singleton_samples = np.repeat(np.arange(len(sample_rates)), rng.poisson(sample_rates))
        singletons = np.zeros((len(singleton_samples), len(sample_rates)), dtype=np.int8)
        singletons[np.arange(len(singleton_samples)), singleton_samples] = 1
        errors.append(statistics(np.vstack((noisy, singletons))))
    return {
        "times": [.01, .02, .04, .06, .08, .1, .12, .14, .16, .18],
        "errorRates": rates.tolist(), "clean": clean, "errors": errors,
    }


def panel_b(n, seed):
    rng = np.random.default_rng([seed, 2])
    rows = []
    for step in range(21):
        alpha = step / 40
        values = []
        for g in replicates(B, n, rng, alpha):
            a, x, b, _ = frequencies(g, [100, 100, 100, 1])
            values.append([float(f3(x, a, b, 100).sum()), len(g)])
        # Time is in units of 4N generations; mutation rate per branch is theta.
        # The admixed lineages separate at .001; reference populations join at .03.
        expected_sum = 10 * (.03 - 2 * alpha * (1 - alpha) * np.exp(-2 * .001) * (.3 - .001))
        rows.append({"alpha": alpha, "values": values, "expectedSum": expected_sum})
    return rows


def panel_c(n, seed, regions):
    rng = np.random.default_rng([seed, 3])
    rows = []
    samples = np.split(np.arange(501), [100, 200, 300, 400, 500])
    f4_indexes = [(4, 0, 2, 3), (4, 0, 1, 3), (5, 0, 2, 3), (5, 0, 1, 3)]
    pi_indexes = [(0, 3), (0, 2), (0, 1)]
    for step in range(11):
        alpha = step / 10
        values = []
        accumulated = np.zeros(6)
        for j, ts in enumerate(tree_sequences(C, n * regions, rng, alpha), 1):
            est = ts.f4(samples, indexes=f4_indexes, span_normalise=False)
            ib, ix, ia = ts.divergence(samples, indexes=pi_indexes, span_normalise=False)
            accumulated += [*est, ib - ix, ib - ia]
            if j % regions == 0:
                v = accumulated
                values.append([ratio(v[0], v[1]), ratio(v[4], v[5]), ratio(v[2], v[3])])
                accumulated.fill(0)
        rows.append({"alpha": alpha, "values": values})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=2016)
    parser.add_argument("--replicates-a", type=int, default=100)
    parser.add_argument("--replicates-bc", type=int, default=200)
    parser.add_argument("--regions-c", type=int, default=1)
    parser.add_argument("--error-max", type=float, default=.05)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("dist") / "figure5.json")
    args = parser.parse_args()
    if args.seed < 0 or min(args.replicates_a, args.replicates_bc, args.regions_c) < 1 or not 0 <= args.error_max <= 1:
        parser.error("Use a nonnegative seed, positive replicate counts and an error rate in [0,1].")
    data = {
        "seed": args.seed, "msprime": msprime.__version__,
        "replicatesA": args.replicates_a, "replicatesBC": args.replicates_bc,
        "errorMax": args.error_max, "regionsC": args.regions_c, "commands": [A, B, C],
        "a": panel_a(args.replicates_a, args.seed, args.error_max),
        "b": panel_b(args.replicates_bc, args.seed),
        "c": panel_c(args.replicates_bc, args.seed, args.regions_c),
    }
    args.output.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
