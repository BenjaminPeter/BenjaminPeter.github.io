"""Independently render the deterministic figures from their described models."""
import argparse
import json
from itertools import product
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

INK, TEAL, RUST, LINE = "#152e2b", "#075f53", "#a05636", "#bccbc6"
PAIR_TERMS = {
    "4": [("1,2", 1), ("1,2", 1), ("1,1", -1), ("2,2", -1)],
    "S2": [("1,X", 1), ("2,X", 1), ("1,2", -1), ("X,X", -1)],
    "S3": [("1,4", 1), ("2,3", 1), ("1,3", -1), ("2,4", -1)],
}
CASES = {
    "4": [("B · Concordant", ("1", "1", "2", "2")), ("C · Discordant", ("1", "2", "1", "2"))],
    "S2": [("B · Concordant", ("1", "2", "X", "X")), ("C · Discordant", ("1", "X", "2", "X"))],
    "S3": [("B · Concordant", ("1", "2", "3", "4")), ("C · BABA", ("1", "3", "2", "4")),
           ("D · ABBA", ("1", "4", "2", "3"))],
}


def stroke(ax, points, color=INK, width=1.9, style="-"):
    ax.plot(*zip(*points), color=color, lw=width, ls=style, solid_capstyle="round")


def quartet(ax, tips, height=1, color=TEAL, weight=0):
    for x, root in zip([0, 1, 2, 3], [.5, .5, 2.5, 2.5]):
        stroke(ax, [(x, .17), (root, height)], LINE)
    stroke(ax, [(.5, height), (2.5, height)], color if weight else LINE, 3 if weight else 1.9)
    for x, label in enumerate(tips):
        ax.text(x, 0, label, ha="center", va="top", color=INK)
    ax.set(xlim=(-.28, 3.28), ylim=(-.25, 1.3))
    ax.axis("off")


def path_fraction(tips, pair, cut):
    left, right = pair.split(",")
    pairs = [(i, j) for i, j in product(range(4), repeat=2)
             if i != j and tips[i] == left and tips[j] == right]
    return np.mean([bool(i in cut) != bool(j in cut) for i, j in pairs])


def contributions(tips, terms, cut):
    return [sign * path_fraction(tips, pair, cut) for pair, sign in terms]


def gene_figure(figure_id, save):
    terms = PAIR_TERMS[figure_id]
    cases = CASES[figure_id]
    title = {"4": "F₂ within gene genealogies", "S2": "F₃ within gene genealogies",
             "S3": "F₄ within gene genealogies"}[figure_id]
    fig, axes = plt.subplots(len(cases), 2, figsize=(11.4, 2.35 * len(cases) + .55),
                             width_ratios=[1, 2.5], layout="constrained")
    fig.suptitle(title, color=INK, x=.02, ha="left", fontweight="bold")
    totals = []
    for (label, tips), (tree, bars) in zip(cases, axes):
        coefficients = contributions(tips, terms, {0, 1})
        total = sum(coefficients)
        totals.append(total)
        assert all(abs(sum(contributions(tips, terms, {tip}))) < 1e-12 for tip in range(4))
        quartet(tree, tips, color=TEAL if total > 0 else RUST, weight=total)
        tree.set_title(label, loc="left", color=INK)
        bars.bar(range(4), coefficients, color=[TEAL if value >= 0 else RUST for value in coefficients], width=.55)
        bars.axhline(0, color=LINE)
        bars.set(xticks=range(4), xticklabels=[f"{'+' if sign > 0 else '−'}T[{pair}]" for pair, sign in terms],
                 ylim=(-1.12, 1.12), ylabel="Internal-edge coefficient")
        bars.set_title(f"Sum {total:+g}", loc="left", color=INK, fontsize=11)
    expected = {"4": [2, -1], "S2": [2, -1], "S3": [0, 2, -2]}
    assert np.allclose(totals, expected[figure_id])
    save(fig, figure_id)
    return totals


def population_graph(ax, admixed):
    point = {"r": (2, 3.3), "L": (.55, 1.2), "R": (3.55, 1.25),
             "1": (0, 0), "2": (1.2, 0), "X": (2.35, 0), "3": (3.0, 0), "4": (4.1, 0)}
    for start, end, color in [("r", "L", TEAL), ("r", "R", TEAL), ("L", "1", "#68883e"),
                              ("L", "2", "#68883e"), ("R", "3", LINE), ("R", "4", LINE)]:
        stroke(ax, [point[start], point[end]], INK if admixed else color, 2.5)
    if admixed:
        for parent in ("L", "R", "2"):
            ax.annotate("", xy=point["X"], xytext=point[parent],
                        arrowprops={"arrowstyle": "->", "color": RUST, "lw": 1.8,
                                    "linestyle": "--" if parent != "2" else "-"})
    else:
        stroke(ax, [(2, 3.3), (2.45, 2.68), point["X"]], RUST)
    for name in ("1", "2", "X", "3", "4"):
        x, y = point[name]
        ax.text(x, y - .1, f"P{name}", ha="center", va="top", color=INK)
    ax.set(xlim=(-.25, 4.35), ylim=(-.5, 3.55))
    ax.axis("off")


def figure_1(save):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for ax, admixed, title in zip(axes, (False, True), ("A · Population phylogeny", "B · Admixture graph")):
        population_graph(ax, admixed)
        ax.set_title(title, loc="left", color=INK)
    for i, (color, label) in enumerate([("#68883e", "F₂ path"), (RUST, "F₃ branch"), (TEAL, "F₄ branch")]):
        axes[0].text(.35 + 1.35*i, 3.12, label, ha="center", color=color, fontsize=10)
    fig.suptitle("Population relationships and gene-flow edges", color=INK, x=.02, ha="left", fontweight="bold")
    save(fig, "1")


def figure_2(save, totals):
    rows = [
        ["F₂", "Path P₁–P₂", "Same path twice", f"+{totals['4'][0]/2:g}", f"{totals['4'][1]/2:g}"],
        ["F₃", "Edge leading to Pₓ", "Pₓ–P₁ with Pₓ–P₂", f"+{totals['S2'][0]/2:g}", f"{totals['S2'][1]/2:g}"],
        ["F₄ (branch)", "Internal edge", "Two crossed paths", "+1", "0 or −1"],
        ["F₄ (test)", "Absent edge", "Two disjoint paths", f"{totals['S3'][0]:g}", "±1"],
    ]
    def f4_coefficient(tips, permutation):
        membership = dict(zip(tips, [1, 1, 0, 0]))
        a, b, c, d = [membership[label] for label in permutation]
        return (a - b) * (c - d)
    topologies = [case[1] for case in CASES["S3"]]
    assert [f4_coefficient(tips, "1324") for tips in topologies] == [1, 0, -1]
    assert [f4_coefficient(tips, "1234") for tips in topologies] == [0, 1, -1]
    fig, ax = plt.subplots(figsize=(13, 4.5))
    ax.axis("off")
    columns = ["Branch length", "Signed path overlap", "Concordant genealogy", "Discordant genealogy"]
    table = ax.table(cellText=[[f"{chr(65+4*i+j)} · {value}" for j, value in enumerate(row[1:])]
                              for i, row in enumerate(rows)], rowLabels=[row[0] for row in rows],
                     colLabels=columns, loc="center", colWidths=[.19, .23, .24, .23], cellLoc="left")
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 2.75)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor(LINE)
        cell.set_facecolor("#eef5f2" if row == 0 or col < 0 else "white")
    ax.set_title("F-statistics as branch lengths, path overlaps, and gene-tree contrasts",
                 loc="left", color=INK, pad=8, fontweight="bold")
    fig.text(.125, .07, "Gene-tree values are coefficients of the internal edge, per unit mutation-rate factor.", color=INK)
    save(fig, "2")


def figure_3(save):
    time = np.linspace(0, 3, 101)
    probability = -np.expm1(-time)
    initial_heterozygosity = .5
    heterozygosity = initial_heterozygosity * (1 - probability)
    drift = (initial_heterozygosity - heterozygosity) / 2
    assert np.allclose(drift, probability * initial_heterozygosity / 2)
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6), layout="constrained")
    for ax, x, y, xlabel, ylabel, title in zip(axes, [time,time,probability],
                                               [drift,heterozygosity,drift],
                                               ["Scaled time","Scaled time","Coalescence probability"],
                                               ["Frequency variance","Expected heterozygosity","F₂"],
                                               ["A · Variance","B · Heterozygosity","C · Coalescence"]):
        ax.plot(x, y, color=TEAL, lw=2)
        ax.set(xlabel=xlabel, ylabel=ylabel, ylim=(0, None))
        ax.set_title(title, loc="left", color=INK)
    save(fig, "3")


def figure_6(save):
    fig, axes = plt.subplots(1, 3, figsize=(11.8, 3.8), layout="constrained")
    reference = np.zeros((3, 3))
    pulse = np.outer([.1, .3, .5], [1, .7, .3])
    assert np.linalg.matrix_rank(reference) == 0 and np.linalg.matrix_rank(pulse) == 1
    axes[0].imshow(np.column_stack((reference, pulse)), cmap="Greens", vmin=0, vmax=.5)
    axes[0].axvline(2.5, color=RUST)
    axes[0].set(xticks=[1,4], xticklabels=["Tree · rank 0","+ pulse · rank 1"], yticks=[])
    axes[0].set_title("A · Disjoint quartet contrasts", loc="left", color=INK)
    alpha = np.linspace(0, 1, 51)
    source_1, source_2 = .3, .7
    target = (1 - alpha) * source_1 + alpha * source_2
    ratios = (.8 - .1) * (target - source_1) / ((.8 - .1) * (source_2 - source_1))
    assert np.allclose(ratios, alpha)
    axes[1].plot(alpha, ratios, color=TEAL)
    axes[1].set(xlabel="Source 2 ancestry", ylabel="F₄ ratio")
    axes[1].set_title("B · Ratio under a pulse", loc="left", color=INK)
    expected_time = (1 - alpha) * 3 + alpha * 2
    axes[2].plot(expected_time, (3 - expected_time) / (3 - 2), color=RUST)
    axes[2].set(xlabel="Mean time to reference (model units)", ylabel="Position along branch")
    axes[2].set_title("C · Coalescence-time interpretation", loc="left", color=INK)
    save(fig, "6")


def figure_7(save, results):
    report = json.loads((results / "model-checks.json").read_text())
    labels = {"firstMeetingFour": "Four demes", "sixDemeText": "Six demes · text groups",
              "sixDemeArtwork": "Six demes · artwork groups"}
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), width_ratios=[1.18, 1], layout="constrained")
    models = list(report["models"].items())[::-1]
    positions = np.arange(len(models))
    for key, offset, color in (("f3", -.17, TEAL), ("f4", .17, RUST)):
        axes[0].barh(positions + offset, [stats[key] for _, stats in models], height=.29, color=color,
                     label=key.upper())
    axes[0].set(yticks=positions, yticklabels=[name for name, _ in models],
                xlabel="Contrast (coalescence-time units)")
    axes[0].set_title("Seven demographic models", loc="left", color=INK)
    axes[0].legend()
    axes[1].axis("off")
    rows = [[labels[key], f"{report[key]['f3']:.4f}",
             "n/a" if report[key]["f4"] is None else f"{report[key]['f4']:.4f}"] for key in labels]
    table = axes[1].table(cellText=rows, colLabels=["First-meeting model", "F₃", "F₄"],
                          colWidths=[.51,.22,.22], loc="center", cellLoc="left")
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)
    for cell in table.get_celld().values():
        cell.set_edgecolor(LINE)
    axes[1].set_title("Stepping-stone coefficient checks", loc="left", color=INK)
    axes[1].text(.015, .22, "M = 0.1 per lineage per destination. θ/2 omitted.", transform=axes[1].transAxes)
    save(fig, "7")


def figure_s1(save):
    alpha = np.linspace(0, 1, 101)
    probabilities = [alpha**2, 2*alpha*(1-alpha), (1-alpha)**2]
    assert np.allclose(sum(probabilities), 1)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
    root, left, right, target = (1.5, 3), (.65, 1.25), (2.45, 1.25), (1.55, .2)
    for ancestor, terminal in ((left, (0, .2)), (right, (3, .2))):
        stroke(axes[0], [root, ancestor, terminal])
        axes[0].annotate("", xy=target, xytext=ancestor,
                         arrowprops={"arrowstyle": "->", "color": RUST, "lw": 2})
    for x, y, label in ((0, -.05, "P₁"), (1.55, -.05, "P₂"), (.95, .91, "α"), (2.2, .91, "1−α")):
        axes[0].text(x, y, label, ha="center", color=INK)
    axes[0].set(xlim=(-.3, 3.3), ylim=(-.3, 3.2))
    axes[0].axis("off")
    axes[0].set_title("Two draws through an ancestry graph", loc="left", color=INK)
    for values, label, style in zip(probabilities, ["Both α edge", "One of each", "Both (1−α) edge"],
                                    ["-", "--", ":"]):
        axes[1].plot(alpha, values, label=label, ls=style, lw=2)
    axes[1].set(xlabel="Ancestry fraction α", ylabel="Path-pair probability")
    axes[1].legend()
    save(fig, "S1")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--results", type=Path, default=Path(__file__).parent / "results")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    def save(fig, label):
        fig.savefig(args.out / f"{label}-rerun.png", dpi=150, facecolor="white")
        plt.close(fig)

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
    totals = {label: gene_figure(label, save) for label in CASES}
    figure_1(save)
    figure_2(save, totals)
    figure_3(save)
    figure_6(save)
    figure_7(save, args.results)
    figure_s1(save)
    (args.out / "schematic-checks.json").write_text(json.dumps(totals, indent=2) + "\n")


if __name__ == "__main__":
    main()
