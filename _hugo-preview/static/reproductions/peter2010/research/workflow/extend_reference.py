"""Extend the archived reference bank while preserving the original comparisons."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from reproduce import LOCI, SIMULATION, island_genotypes, simulate_batch, versions_record


def require_simulator_versions(configuration):
    if versions_record() != configuration["simulation_versions"]:
        raise ValueError("Extending the archived bank requires its recorded simulator versions.")


def simulate_chunk(args):
    with np.load(args.archive, allow_pickle=False) as archive:
        configuration = json.loads(archive["configuration"].item())
    require_simulator_versions(configuration)
    if configuration["reference_per_model"] != args.base_count:
        raise ValueError("The source bank does not match the configured starting reference count.")
    extension = configuration.get("reference_extension")
    while extension:
        if extension["seed"] == args.seed:
            raise ValueError("Use a new extension seed for an already extended bank.")
        extension = extension.get("previous_extension")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    model_index = ("PSC", "RFI").index(args.model)
    rng = np.random.default_rng(np.random.SeedSequence((args.seed, model_index, args.batch)))
    if args.model == "RFI":
        island_genotypes(1, np.array([1, 1]), 200, 200, 1.0, 1.0, np.array([0.0005]))
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        parameters, statistics = simulate_batch(pool, rng, args.count, args.model, LOCI)
    np.savez_compressed(args.output, parameters=parameters, statistics=statistics)


def assemble(args):
    with np.load(args.archive, allow_pickle=False) as archive:
        bank = dict(archive)
    target = SIMULATION["main"]["reference_per_model"]
    archived = json.loads(bank["configuration"].item())
    base_count = archived["reference_per_model"]
    require_simulator_versions(archived)
    for model, paths in (("PSC", args.psc), ("RFI", args.rfi)):
        fields = {name: [bank[f"reference_{model}_{name}"]] for name in ("parameters", "stats")}
        if any(len(values[0]) != base_count for values in fields.values()):
            raise ValueError(f"The archived {model} reference data do not match the declared size.")
        for path in paths:
            with np.load(path, allow_pickle=False) as chunk:
                fields["parameters"].append(chunk["parameters"])
                fields["stats"].append(chunk["statistics"])
        for name, parts in fields.items():
            values = np.concatenate(parts)
            if len(values) != target:
                raise ValueError(f"Expected {target} {model} reference data sets, got {len(values)}.")
            bank[f"reference_{model}_{name}"] = values
    extension = {
        "seed": args.seed, "batch_size": args.batch_size, "archived_per_model": base_count,
    }
    if previous := archived.get("reference_extension"):
        extension["previous_extension"] = previous
    archived.update(reference_per_model=target, reference_extension=extension)
    bank["configuration"] = json.dumps(archived)
    args.output.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(args.output / "simulation-bank.npz", **bank)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subcommands = parser.add_subparsers(dest="command", required=True)
    simulate = subcommands.add_parser("simulate")
    simulate.add_argument("--output", type=Path, required=True)
    simulate.add_argument("--model", choices=("PSC", "RFI"), required=True)
    simulate.add_argument("--archive", type=Path, required=True)
    for name in ("seed", "batch", "count", "workers", "base-count"):
        simulate.add_argument("--" + name, type=int, required=True)
    combine = subcommands.add_parser("assemble")
    combine.add_argument("--output", type=Path, required=True)
    combine.add_argument("--archive", type=Path, required=True)
    combine.add_argument("--seed", type=int, required=True)
    combine.add_argument("--batch-size", type=int, required=True)
    combine.add_argument("--psc", type=Path, nargs="+", required=True)
    combine.add_argument("--rfi", type=Path, nargs="+", required=True)
    args = parser.parse_args()
    if args.command == "simulate":
        simulate_chunk(args)
    else:
        assemble(args)


if __name__ == "__main__":
    main()
