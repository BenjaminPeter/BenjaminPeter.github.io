"""Replot printed fit summaries and recover S6 bar heights from the embedded raster."""
import csv
import json
from pathlib import Path
from statistics import median

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
PANELS = ("AEA", "WEA", "CEA", "SEA", "AFR", "SAKS")
METHODS = ("geographic_km", "EEMS", "PCA_2", "PCA_10", "PCA_100")
COLORS = ("#bb4d4b", "#007e82")


def read_rows(name):
    with (ROOT / "data" / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def save_json(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + "\n")


def digitize():
    image = Image.open(ROOT / "artwork/s6.png").convert("RGB")
    if image.size != (2100, 450):
        raise ValueError("Expected the 2100 × 450 raster embedded on supplement page 7")
    pixels = image.load()
    # Printed tick centers for 0, .04, .08 and .12 are y=352, 262, 172, 82.
    baseline, scale = 352, 0.12 / 270
    rows = []
    for panel, first_x in zip(PANELS, (127, 418, 709, 1000, 1291, 1582), strict=True):
        for bin_number in range(1, 11):
            center = first_x + round((bin_number - 1) * 27.15)
            row = {"panel": panel, "bin": bin_number}
            for method, offset in zip(("EEMS", "PCA_10"), (-6, 6), strict=True):
                tops = []
                for x in range(center + offset - 2, center + offset + 3):
                    hits = []
                    for y in range(73, baseline):
                        red, green, blue = pixels[x, y]
                        is_eems = red > 215 and green < 166 and blue < 160
                        is_pca = red < 77 and green > 125 and blue > 130
                        if (method == "EEMS" and is_eems) or (method == "PCA_10" and is_pca):
                            hits.append(y)
                    if hits and hits[-1] == baseline - 1:
                        tops.append(hits[0])
                if len(tops) < 3 or max(tops) - min(tops) > 1:
                    raise ValueError(f"Unresolved bar at {panel} bin {bin_number}, {method}")
                row[method] = round((baseline - median(tops)) * scale, 6)
            rows.append(row)
    return rows, scale


def render(r2, residuals):
    fig, ax = plt.subplots(figsize=(8.8, 4.4), layout="constrained")
    matrix = [[float(row[method]) for method in METHODS] for row in r2]
    image = ax.imshow(matrix, cmap="YlGnBu", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(5), ["Geographic", "EEMS", "2 PCs", "10 PCs", "100 PCs"])
    ax.set_yticks(range(6), PANELS)
    for y, row in enumerate(matrix):
        for x, value in enumerate(row):
            ax.text(x, y, f"{value:.2f}", ha="center", va="center", color="white" if value > .60 else "#172933")
    ax.set_title("Supplementary Figure 5 · Published R² annotations")
    fig.colorbar(image, ax=ax, label="R²")
    fig.savefig(OUT / "s5-r2.png", dpi=165)
    plt.close(fig)

    fig, axes = plt.subplots(2, 3, figsize=(11, 6), sharey=True, layout="constrained")
    for ax, panel in zip(axes.flat, PANELS, strict=True):
        rows = [row for row in residuals if row["panel"] == panel]
        for method, shift, color in zip(("EEMS", "PCA_10"), (-.20, .20), COLORS, strict=True):
            ax.bar([row["bin"] + shift for row in rows], [row[method] for row in rows], .39,
                   color=color, label="EEMS" if method == "EEMS" else "PCA (10 PCs)")
        ax.set_title(panel)
        ax.set_xticks(range(1, 11))
        ax.grid(axis="y", alpha=.2)
        ax.set_axisbelow(True)
    axes.flat[0].legend(frameon=False)
    fig.supxlabel("Genetic distance bin")
    fig.supylabel("Residual error (published axis)")
    fig.suptitle("Supplementary Figure 6 · Digitized published bars")
    fig.savefig(OUT / "s6-residuals.png", dpi=165)
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    r2 = read_rows("published-r2.csv")
    if tuple(row["panel"] for row in r2) != PANELS or any(
        not 0 <= float(row[method]) <= 1 for row in r2 for method in METHODS
    ):
        raise ValueError("Invalid S5 transcription")
    residuals, scale = digitize()
    with (OUT / "s6-residuals.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["panel", "bin", "EEMS", "PCA_10"])
        writer.writeheader()
        writer.writerows(residuals)
    comparisons = {}
    for panel in PANELS:
        comparisons[panel] = {"EEMS_lower": [], "PCA_10_lower": [], "within_two_pixels": []}
        for row in (entry for entry in residuals if entry["panel"] == panel):
            delta = row["EEMS"] - row["PCA_10"]
            if abs(delta) <= 2 * scale + 0.000001:
                label = "within_two_pixels"
            else:
                label = "EEMS_lower" if delta < 0 else "PCA_10_lower"
            comparisons[panel][label].append(row["bin"])
    studies = read_rows("studies.csv")
    save_json("checks.json", {
        "published_study_counts": {
            "studies": len(studies),
            "sum_individuals": sum(int(row["individuals"]) for row in studies),
            "sum_study_location_counts": sum(int(row["locations"]) for row in studies),
            "paper_reports_individuals": 6066, "paper_reports_unique_locations": 419,
        },
        "s6_bar_count": len(residuals) * 2, "s6_units_per_pixel": scale,
        "s6_max_recovered_residual": max(max(row["EEMS"], row["PCA_10"]) for row in residuals),
        "s6_bin_comparisons": comparisons,
        "s5_eems_r2_minus_pca10_r2": {
            row["panel"]: round(float(row["EEMS"]) - float(row["PCA_10"]), 2) for row in r2
        },
        "published_panel_checks": {
            "rows": len(read_rows("panels.csv")),
            "reported_support_positive": all(int(row["reported_log_BF"]) > 0 for row in read_rows("panels.csv")),
        },
    })
    render(r2, residuals)


if __name__ == "__main__":
    main()
