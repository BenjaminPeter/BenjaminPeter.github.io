"""Audit and render the Figure 5 simulations and test Panel A across seeds."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
INTERACTIVE = HERE.parent
REFERENCE = INTERACTIVE.parent / "figures" / "f3_sims-eps-converted-to.pdf"
QUANTILES = [0.05, 0.25, 0.5, 0.75, 0.95]
COLORS = ("#9b5106", "#146b70")


def a_points(panel, condition):
    values = np.asarray(panel[condition]) * [-1, 1]
    means = values.mean(axis=0)
    scaled = (values - means[0]) / np.ptp(means, axis=0)
    times = np.asarray(panel["times"])
    r_squared = np.corrcoef(times, means.T)[0, 1:] ** 2
    return np.quantile(scaled, QUANTILES, axis=0).transpose(1, 2, 0), means, r_squared


def b_points(panel):
    rows = []
    for row in panel:
        sums, sites = np.asarray(row["values"]).T
        observed = sums[sites > 0] / sites[sites > 0]
        rows.append([row["alpha"], *np.quantile(observed, QUANTILES),
                     observed.mean(), row["expectedSum"] / sites.mean(),
                     sums.mean(), row["expectedSum"]])
    return np.asarray(rows)


def c_points(run):
    rows = []
    for row in run["c"]:
        ratios = np.asarray(row["values"], dtype=float)[:, :2]
        summary = []
        for estimates in ratios.T:
            valid = estimates[np.isfinite(estimates)]
            summary.extend([np.mean(abs(valid - row["alpha"])) if len(valid) else np.nan, len(valid)])
        rows.append([row["alpha"], *summary])
    return np.asarray(rows)


def save_csv(path, header, rows):
    with path.open("w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(header)
        writer.writerows(rows)


def boxes(ax, x, data, width, color):
    values = [dict(whislo=a, q1=b, med=c, q3=d, whishi=e)
              for a, b, c, d, e in data]
    ax.bxp(values, positions=x, widths=width, manage_ticks=False, showfliers=False,
           patch_artist=True, boxprops={"facecolor": color, "alpha": 0.26},
           medianprops={"color": color, "linewidth": 1.5},
           whiskerprops={"color": color}, capprops={"color": color})


def comparison(path, positions, a_data, b_data, c_data, metrics, primary, pooled):
    figure = plt.figure(figsize=(12.8, 9.0), layout="constrained")
    layout = figure.add_gridspec(2, 3, height_ratios=[1.2, 1])
    original = figure.add_subplot(layout[0, :])
    with TemporaryDirectory() as temporary:
        prefix = Path(temporary) / "reference"
        subprocess.run(["pdftoppm", "-r", "215", "-singlefile", "-png",
                        str(REFERENCE), str(prefix)], check=True)
        original.imshow(plt.imread(prefix.with_suffix(".png")))
    original.set_title("Figure 5 artwork from the manuscript archive", loc="left", fontweight="bold")
    original.axis("off")
    a, b, c = [figure.add_subplot(layout[1, column]) for column in range(3)]

    for idx, (offset, color) in enumerate(zip([-0.16, 0.16], COLORS)):
        boxes(a, positions + offset, a_data[:, idx], 0.26, color)
    for name, color in zip(["Inverted outgroup $F_3$", "Pairwise differences"], COLORS):
        a.plot([], [], color=color, label=name)
    a.set(xticks=positions, xlabel="Panel population (split order)", ylabel="Scaled distance")
    a.legend(loc="upper left", fontsize=8)
    clean = metrics["panel_a_r_squared"]["clean"]
    noisy = metrics["panel_a_r_squared"]["errors"]
    a.set_title(f"A   Reconstructed errors\n$R^2$ {noisy[0]:.3f} / {noisy[1]:.3f}"
                f"  (clean {clean[0]:.3f} / {clean[1]:.3f})", loc="left")

    boxes(b, b_data[:, 0], b_data[:, 1:6], 0.016, COLORS[1])
    b.plot(b_data[:, 0], b_data[:, 7], color=COLORS[0], label="Expected")
    b.axhline(0, color="#999999", linewidth=0.8, linestyle=":")
    b.set(xlabel="Admixture fraction", ylabel="$F_3$ per segregating site")
    b.set_title(f"B   Simulated admixture $F_3$\n{primary['replicatesBC']} replicates per fraction", loc="left")
    b.legend(fontsize=8)

    for idx, symbol, label, color in zip([1, 3], ["^", "o"], ["$F_4$ ratio", "Pairwise ratio"], COLORS):
        c.plot(c_data[:, 0], c_data[:, idx], marker=symbol, markersize=4, color=color, label=label)
    c.set(xlabel="Admixture fraction", ylabel="Mean absolute error", ylim=(0, None))
    c.set_title(f"C   Pooled-region sensitivity\n{pooled['regionsC']} regions × "
                f"{pooled['replicatesBC']} estimates per fraction", loc="left")
    c.legend(fontsize=8)
    figure.savefig(path, dpi=150)
    plt.close(figure)


def seed_sensitivity(primary, first_seed, count, out):
    sys.path.insert(0, str(INTERACTIVE))
    from reproduce import panel_a

    seeds = [primary["seed"], *range(first_seed, first_seed + count)]
    rows = []
    for seed in dict.fromkeys(seeds):
        data = primary["a"] if seed == primary["seed"] else panel_a(
            primary["replicatesA"], seed, primary["errorMax"])
        clean = a_points(data, "clean")[2]
        noisy = a_points(data, "errors")[2]
        rows.append([seed, *clean, *noisy, *data["errorRates"]])
    save_csv(out / "figure5a-seeds.csv",
             ["seed", "clean_f3_r2", "clean_pi_r2", "error_f3_r2", "error_pi_r2",
              *[f"population_{i}_error" for i in range(1, 13)]], rows)
    values = np.asarray(rows)
    return {"seeds": list(dict.fromkeys(seeds)), "pi_r2_higher_with_errors": int(
        (values[:, 4] > values[:, 3]).sum()),
        "f3_r2_error_range": [float(values[:, 3].min()), float(values[:, 3].max())],
        "pi_r2_error_range": [float(values[:, 4].min()), float(values[:, 4].max())]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--primary", type=Path, default=INTERACTIVE / "dist" / "figure5.json")
    parser.add_argument("--pooled", type=Path, default=INTERACTIVE / "dist" / "figure5-pooled.json")
    parser.add_argument("--extra-seeds", type=int, default=0, help="Run this many additional seeds starting at 2017.")
    parser.add_argument("--out", type=Path, default=HERE / "results")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    primary = json.loads(args.primary.read_text())
    pooled = json.loads(args.pooled.read_text())

    metrics = {"panel_a_r_squared": {}, "panel_c": {}}
    times = np.asarray(primary["a"]["times"])
    positions = np.arange(1, len(times) + 1)
    percentiles = ["p5", "q1", "median", "q3", "p95"]
    a_results = {}
    for condition in ("clean", "errors"):
        points, means, r_squared = a_points(primary["a"], condition)
        a_results[condition] = points
        metrics["panel_a_r_squared"][condition] = r_squared.tolist()
        save_csv(args.out / f"figure5a-{condition}.csv",
                 ["population", "split_time_4N", "mean_inverted_f3_sum", "mean_pi_sum",
                  *[f"scaled_{name}_{q}" for name in ("inverted_f3", "pi") for q in percentiles]],
                 np.column_stack([positions, times, means, points.reshape(len(times), -1)]))

    b_data = b_points(primary["b"])
    lower_expected = b_data[b_data[:, 7] < 0, 0]
    lower_observed = b_data[b_data[:, 6] < 0, 0]
    metrics["panel_b"] = {
        "first_negative_expected": float(lower_expected[0]) if len(lower_expected) else None,
        "first_negative_observed_mean": float(lower_observed[0]) if len(lower_observed) else None,
        "per_site_rmse": float(np.sqrt(np.mean((b_data[:, 6] - b_data[:, 7]) ** 2))),
        "sum_rmse": float(np.sqrt(np.mean((b_data[:, 8] - b_data[:, 9]) ** 2))),
    }
    save_csv(args.out / "figure5b.csv",
             ["alpha", *percentiles, "observed_mean_per_site", "expected_per_site",
              "observed_sum_mean", "expected_sum"], b_data)

    c_results = {}
    for name, run in (("single", primary), ("pooled", pooled)):
        c_data = c_points(run)
        c_results[name] = c_data
        metrics["panel_c"][name] = {
            "regions_per_estimate": run["regionsC"], "replicates_per_alpha": run["replicatesBC"],
            "grid_mean_mae": [float(np.nanmean(values)) if np.any(np.isfinite(values)) else None
                              for values in c_data[:, [1, 3]].T],
            "undefined_ratios": (run["replicatesBC"] - c_data[:, [2, 4]]).sum(axis=0).astype(int).tolist(),
            "pairwise_lower_mae_grid_points": int((c_data[:, 3] < c_data[:, 1]).sum()),
        }
        save_csv(args.out / f"figure5c-{name}.csv",
                 ["alpha", "f4_mae", "f4_count", "pi_mae", "pi_count"], c_data)

    if args.extra_seeds:
        metrics["panel_a_seed_sensitivity"] = seed_sensitivity(primary, 2017, args.extra_seeds, args.out)

    comparison(args.out / "figure5-comparison.png", positions, a_results["errors"], b_data,
               c_results["pooled"], metrics, primary, pooled)
    (args.out / "metrics.json").write_text(json.dumps(metrics, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
