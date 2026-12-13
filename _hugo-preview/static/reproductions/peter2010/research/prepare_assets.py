"""Refresh the local web app from the replication project."""
from pathlib import Path
from statistics import mean
from string import Template
import argparse
import ast
import csv
import json
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageChops
import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
DIST = Path(__file__).resolve().parent / "dist"
ASSETS = DIST / "assets"
RESEARCH = DIST / "research"
sys.path.insert(0, str(ROOT))
from analysis_config import DATA, SIMULATION

PAPER = DATA["paper"]
FIGURE_DIR = ROOT / "figures"
READER = ROOT / "hypertext-paper"
PROJECT_FILES = ("README.md", "requirements.txt", "reproduce.py", "island.py",
                 "supplement.py", "chimpanzees.py", "analysis_config.py", "Snakefile",
                 "config/data.json", "config/simulation.json", "config/workflow.json",
                 "config/run-100k.json", "config/run-1m.json",
                 "workflow/package.py", "workflow/extend_reference.py")
GENERATED = {"research", "workflow.zip", "overview-data.js", "background-data.js",
             "tables-data.js", "legends-data.js", "run-data.js", "original", "replicate",
             "content.js", "plots-data.js", ".snakemake_timestamp"}
# Coordinates measured on the 85 dpi page images.
CROPS = {
    "1": (3, (68, 542, 346, 726)),
    "2": (6, (155, 517, 544, 724)),
    "3": (8, (154, 77, 537, 214)),
    "4": (8, (88, 286, 605, 546)),
    "5": (9, (68, 77, 612, 251)),
}
SUP = "figures/supplement/"
CHIMP = "figures/chimpanzees/"
MAIN = "figures/"
FIGURES = [
    ("1", "The two demographic models", "Schematic",
     "A population changes size over time in PSC. In RFI, migration connects a set of demes descended from one ancestral deme.",
     "In the paper we drew population size as width. In the reproduction we used a size curve and a deme-line diagram to show the same model structure.",
     "Draw exponential size change followed by a constant ancestral size. Draw present-day demes, migration arrows, and a common ancestor at time T. The coordinates are illustrative.",
     "reproduce.py", ["figure1"], None),
    ("2", "When structure looks like size change", "Parameter inference",
     "Fit PSC to data generated under the island model and compare single-deme with dispersed sampling.",
     "$expansion_note",
     "Use 300 sets of 200 loci per sampling endpoint. Fit a local linear regression on log-tan-transformed size ratios, retain 100 PSC neighbors, and compute a weighted fraction with a < 1. Smooth on the log-Nm and log-T grid. The interactive view shows the underlying simulations.",
     "reproduce.py", ["expansion_figure", "expansion_probabilities", "figure2"], MAIN+"figure-2-expansion.csv"),
    ("3", "Model choice across locus counts", "Model choice",
     "Compare the posterior probability of population size change under known PSC and RFI simulations.",
     "In the reproduction, we used 250 holdouts per model and fit logistic ABC with kernel weights and a small ridge penalty. In our paper we used 1,000 datasets per box.",
     "Use $reference_count references per model. Evaluate 5, 10, 20, 50, 100 and 200 loci. Compare logistic ABC over 300 pooled neighbors with the fraction among the 200 nearest simulations. Boxplots use quartiles and 2.5%–97.5% whiskers.",
     "reproduce.py", ["model_choice", "figure3"], MAIN+"figure-3-model-probabilities.csv"),
    ("4", "Beaumont assignment accuracy", "Model choice",
     "See how the confidence threshold trades off correct, incorrect and unresolved assignments.",
     "$assignment_note In the paper we reported 89.5% and 95.1%.",
     "Use the logistic ABC probabilities from Figure 3. Assign a model only when its probability exceeds k. Evaluate k between 0.5 and 0.99 on an odds scale, separately for PSC and RFI at 10, 20, 50 and 200 loci.",
     "reproduce.py", ["model_choice", "figure4"], MAIN+"figure-4-assignments.csv"),
    ("5", "Bayes factor calibration", "Calibration",
     "Compare how often the island model generated the data with the probabilities implied by the Bayes factor.",
     "In the reproduction, we used 500 holdouts per model and assumed 200 loci. Our original legend gives 10,000 datasets per model and leaves the locus count unspecified.",
     "Use equal prior model odds. Bin the log₁₀ odds for RFI, compute the fraction of RFI datasets in each bin, and compare it with the probability implied by the mean odds in that bin.",
     "reproduce.py", ["model_choice", "figure5"], MAIN+"figure-5-calibration.csv"),
    ("S1", "Population size change estimates", "Parameter inference",
     "Compare posterior modes for scaled time, scaled population size and the ancestral-to-current size ratio.",
     "We reproduced the nine scenarios with 100 replicates apiece, using $reference_count reference datasets per model and a different posterior density estimate.",
     "Cross N₀ = 100, 1,000, 10,000 with a = 1, 10, 100 at t = 100. Use 10, 50 and 200 loci. Fit bounded log-tan local regressions and take the peak of the smoothed density over adjusted draws.",
     "supplement.py", ["fixed_scenarios", "parameter_coordinates", "posterior_summaries"], SUP+"figure-S1-modes.csv"),
    ("S2", "Island model parameter estimates", "Parameter inference",
     "Compare posterior modes for migration, island age and the sampling fraction.",
     "We reproduced the 12 scenarios with 100 replicates apiece and estimated the modes from 100 nearby reference datasets.",
     "Cross S = 0, 1 with Nm = 0.3, 3, 30 and T = 1,000, 50,000. Use 10, 50 and 200 loci. Fit local regressions and estimate modes over log₁₀(Nm), log₁₀(T) and linear S.",
     "supplement.py", ["fixed_scenarios", "parameter_coordinates", "posterior_summaries"], SUP+"figure-S2-modes.csv"),
    ("S3", "Credible-region coverage", "Calibration",
     "Check whether the true parameter falls inside its nominal posterior region across the range of estimated modes.",
     "$coverage_note Table S1 gives every comparison.",
     "Use 500 holdouts per model at 200 loci. Rank smoothed posterior bins by density to approximate 50%, 90% and 95% highest-density regions. Group the holdouts into 20 equal-count bins sorted by mode.",
     "supplement.py", ["coverage", "posterior_summaries"], SUP+"figure-S3-coverage-bins.csv"),
    ("S4", "Pritchard assignment accuracy", "Model choice",
     "Repeat the confidence-threshold analysis with rejection ABC.",
     "We used the same 250 holdouts per model as in Figure 4. Rejection probabilities are discrete because they count 200 retained simulations.",
     "Compute the RFI fraction among the 200 nearest standardized summary vectors. Use the same 10, 20, 50 and 200 loci, odds-scale thresholds and assignment rule as in Figure 4.",
     "reproduce.py", ["model_choice", "figure4"], SUP+"figure-S4-assignments.csv"),
    ("S5", "Eastern chimpanzee summaries", "Empirical analysis",
     "Compare observed summary statistics with eastern-sample simulations under PSC and RFI.",
     "In the reproduction, we used six individuals and 158 loci. We used 233 loci in the paper. The red marker shows the eastern sample.",
     "Filter autosomal loci for missingness and expected heterozygosity; flag off-phase repeat lengths. Simulate the observed missing-copy counts. Plot 100 random and 100 nearest simulations per model from 400 reference datasets each.",
     "chimpanzees.py", ["observed_statistics", "summary_matrix"], CHIMP+"east_6-simulations.npz"),
    ("S6", "Western chimpanzee summaries", "Empirical analysis",
     "Compare observed summary statistics with western-sample simulations under PSC and RFI.",
     "In the reproduction, we recovered 49 individuals and 177 loci. In the paper we used 50 individuals and 236 loci. We could only partially reconstruct the original western sample list.",
     "Exclude the known admixed individual 54, select western genetic assignments, and apply the same locus filters and missing-copy simulation as in S5. Plot 100 random and 100 nearest simulations per model from 400 references each.",
     "chimpanzees.py", ["observed_statistics", "summary_matrix"], CHIMP+"west_49-simulations.npz"),
    ("S7", "Model choice across island parameters", "Model choice",
     "Explore correct assignment under RFI as migration, island age and sampling change.",
     "$island_note We saw high accuracy for both across that region in the paper.",
     "Simulate 500 datasets at each sampling endpoint and evaluate 10, 50 and 200 loci. Classify at probability > 0.5. Estimate the local success rate from 12 neighbors in scaled log coordinates. The interactive view shows the raw outcomes.",
     "supplement.py", ["choice_surfaces", "model_choice_surface"], SUP+"figure-S7-classification.csv"),
    ("S8", "Model choice across size-change parameters", "Model choice",
     "Explore when PSC simulations are more easily mistaken for the island model.",
     "We used 250 PSC holdouts per locus count. Our smoothing differs from the published analysis.",
     "At 10, 50 and 200 loci, classify at probability > 0.5. Project the results onto initial size and size ratio or change time and size ratio; smooth using 12 nearby simulations in scaled log coordinates.",
     "supplement.py", ["choice_surfaces", "model_choice_surface"], SUP+"figure-S8-classification.csv"),
    ("S9", "Robustness to island configuration", "Sensitivity",
     "Compare assignment under different numbers and sizes of demes using the same inference reference.",
     "For the reproduction, we interpreted the baseline as 100 diploids per deme, corresponding to the 200 gene copies in our paper. We set ancestral size equal to deme size.",
     "Use 250 test datasets for each configuration: 100/100, 200/100, 200/50, 50/100 and 50/200 demes/diploids. Score each against the standard reference at 10, 50 and 200 loci.",
     "supplement.py", ["simulation_bank", "robustness"], SUP+"figure-S9-probabilities.csv"),
    ("S10", "Sensitivity to reference bank size", "Sensitivity",
     "Compare model choice for the same held-out datasets with progressively larger ABC reference banks.",
     "The reproduction evaluates $s10_sizes reference datasets per model. Our original legend leaves the locus count unspecified.",
     "Use nested reference prefixes at 50 loci, 250 holdouts per model and 300 retained neighbors. $s10_note",
     "supplement.py", ["larger_reference_banks", "reference_size_figure"], SUP+"figure-S10-probabilities.csv"),
    ("S11", "Effect of the inbreeding coefficient", "Sensitivity",
     "Compare PSC probabilities with and without the FIS summary.",
     "In the reproduction, we used 250 holdouts per model and showed the two generating models in separate panels.",
     "Rerun logistic ABC on each held-out dataset with all six summaries, then remove FIS from the reference and target before standardization and fitting. Repeat at 5, 10, 20, 50, 100 and 200 loci.",
     "supplement.py", ["render", "reference_choices", "fis_boxplots"], SUP+"figure-S11-probabilities.csv"),
]


PUBLISHED_METHODS = {
    '1': 'We drew exponential population size change from the current size N₀ to N₁ over t generations. The recent finite island model uses equal-sized demes, symmetric migration, and one ancestral population at time T.',
    '2': 'We simulated 20,000 island datasets at each sampling endpoint, with 200 unlinked microsatellites per dataset. We fitted the population size-change model and displayed the posterior probability of expansion over Nm and T.',
    '3': 'We used 1,000 replicate datasets per model and reported the median, middle 50% and central 95% of model probabilities across locus counts, using both Beaumont and Pritchard model choice.',
    '4': 'We applied Beaumont model choice to 10, 20, 50 and 200 loci. The shaded regions report correct, incorrect and unresolved simulated datasets by threshold and true model.',
    '5': 'We estimated Bayes factors for 10,000 PSC and 10,000 RFI simulations. We grouped results into bins and compared the observed model proportions with the Bayes-factor prediction.',
    'S1': 'We evaluated nine fixed scenarios at t = 100, with 100 replicates for each scenario and each set of 10, 50 and 200 unlinked loci. Boxes represent the distribution of marginal posterior modes.',
    'S2': 'We evaluated 12 scenarios spanning three migration values, two island ages and both sampling endpoints. We used 100 replicates per scenario at 10, 50 and 200 loci, and plotted marginal posterior modes.',
    'S3': 'We used 10,000 simulations per model. We formed 20 bins for each parameter and checked whether the true value fell within the estimated 50%, 90% and 95% highest posterior density regions.',
    'S4': 'We repeated the confidence-threshold analysis using the Pritchard rejection procedure to estimate model probabilities.',
    'S5': 'We plotted 500 randomly chosen and 500 nearest simulations from each model with the observed eastern sample summaries. Diagonal panels show marginal densities.',
    'S6': 'We plotted 500 randomly chosen and 500 nearest simulations from each model with the observed western sample summaries. Diagonal panels show marginal densities.',
    'S7': 'We plotted the fraction of correct RFI model assignments across island age and migration for S = 1 and S = 0 at 10, 50 and 200 loci. Dark regions indicate less than 50% correct and white regions more than 90%.',
    'S8': 'We plotted PSC assignment accuracy against size ratio and either current population size or time of change, at 10, 50 and 200 loci.',
    'S9': 'We compared prior-predictive datasets for five deme count and population size combinations while holding the reference model at the standard configuration.',
    'S10': 'We compared Beaumont model choice using reference counts of 10,000, 100,000 and 1,000,000. We drew 1,000 replicate evaluations from our priors.',
    'S11': 'We compared distributions of relative PSC probability with and without FIS for both true models, using 1,000 replicates from the priors across the six tested locus counts.',
}


def source_path(relative):
    path = Path(relative)
    if path.parts[0] == "figures":
        return FIGURE_DIR.joinpath(*path.parts[1:])
    return ROOT / path


def copy(relative):
    dest = RESEARCH / relative
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_path(relative), dest)
    return "research/" + relative


def original_image(figure, temp):
    supplemental = figure.startswith("S")
    relative = f"original_supplement/figs{figure[1:]}.pdf" if supplemental else PAPER
    page, box = (1, None) if supplemental else CROPS[figure]
    prefix = temp / figure
    subprocess.run(["pdftoppm", "-f", str(page), "-l", str(page), "-r", "235",
                    "-png", "-singlefile", ROOT / relative, prefix],
                   check=True, stderr=subprocess.DEVNULL)
    with Image.open(prefix.with_suffix(".png")) as source:
        image = source.convert("RGB")
    if box:
        image = image.crop(tuple(round(x * 235 / 85) for x in box))
    else:
        diff = ImageChops.difference(image, Image.new("RGB", image.size, "white")).convert("L")
        bbox = diff.point(lambda x: 255 if x > 34 else 0).getbbox()
        image = image.crop(bbox)
    image.thumbnail((1800, 1500), Image.Resampling.LANCZOS)
    dest = ASSETS / "original" / f"{figure}.png"
    image.save(dest, optimize=True)
    return "research/" + relative + (f"#page={page}" if not supplemental else "")


def read_rows(file):
    if not file:
        return None
    if file.endswith(".npz"):
        with np.load(source_path(file), allow_pickle=False) as bank:
            # Preserve the exact plotting groups from chimpanzees.summary_matrix.
            rng = np.random.default_rng(SIMULATION["chimpanzees"]["plot_seed"])
            count = SIMULATION["chimpanzees"]["plot_per_group"]
            groups = []
            for label, model in ((0, "PSC"), (1, "RFI")):
                values = bank["reference"][bank["labels"] == label]
                scale = values.std(axis=0, ddof=1)
                scale[scale == 0] = 1
                _, nearest = cKDTree(values / scale).query(bank["observed"] / scale, k=count + 1)
                groups.extend([(model+" random", values[rng.choice(len(values), count, replace=False)].tolist()),
                               (model+" closest", values[nearest[:count]].tolist())])
            return {"observed": bank["observed"].tolist(), "groups": groups}
    with source_path(file).open(newline="") as stream:
        return list(csv.DictReader(stream))


def run_presentation(run, plots, coverage):
    """Summarize the displayed outputs, using the same subsets as the figure notes."""
    def percent(value):
        return f"{100 * value:.1f}%"

    old_islands = [row for row in plots["2"] if float(row["T"]) > 10000 and float(row["Nm"]) < 1]
    expansion = [mean(float(row["p_expansion"]) for row in old_islands if float(row["S"]) == s)
                 for s in (1, 0)]
    accuracy = [
        mean(float(row["p_rfi_beaumont"]) > .5 if row["true_model"] == "RFI"
             else float(row["p_rfi_beaumont"]) < .5
             for row in plots["3"] if int(row["loci"]) == loci)
        for loci in (10, 200)
    ]
    age = next(row for row in coverage if row["model"] == "RFI" and row["parameter"] == "T"
               and float(row["nominal_hpd"]) == .5)
    odds = next(row for row in plots["5"] if float(row["bin_center"]) == .25)
    low_migration = [row for row in plots["S7"] if row["loci"] == "200" and float(row["x_parameter"]) < 1]
    correct_island = [mean(int(row["correct"]) for row in low_migration if row["panel"] == f"S = {s}")
                      for s in (1, 0)]
    s10 = {}
    for size in sorted({int(row["reference_per_model"]) for row in plots["S10"]}):
        s10[size] = mean(float(row["p_psc"]) > .5 if row["true_model"] == "PSC" else float(row["p_psc"]) < .5
                         for row in plots["S10"] if int(row["reference_per_model"]) == size)
    fis_rows = [row for row in plots["S11"] if row["true_model"] == "RFI" and row["loci"] == "50"]
    fis = [sum(1 - float(row["p_psc"]) > .8 for row in fis_rows if row["with_fis"] == value)
           for value in ("True", "False")]
    count = run["reference_per_model"]
    holdouts = run["test_per_model"]
    return {
        "reference_count": f"{count:,}",
        "test_count": f"{holdouts:,}",
        "expansion_note": (f"For T > 10,000 and Nm < 1, mean expansion probability with "
                           f"{run['parameter_neighbors']} neighbors was {expansion[0]:.3f} for single-deme "
                           f"samples and {expansion[1]:.3f} for dispersed samples."),
        "assignment_note": (f"At a threshold of 0.5, {percent(accuracy[0])} and {percent(accuracy[1])} "
                            "of holdouts were correctly assigned at 10 and 200 loci, respectively."),
        "coverage_note": (f"At nominal 50% coverage, the island-age region contained the true value "
                          f"in {float(age['recreated_percent']):g}% of reproduced datasets and "
                          f"{float(age['published_percent']):g}% in the published table."),
        "calibration_note": (f"In the bin centered at log₁₀ odds 0.25, {odds['rfi_count']} of "
                             f"{int(odds['rfi_count']) + int(odds['psc_count'])} datasets came from RFI "
                             f"({percent(float(odds['observed_rfi']))}), versus {percent(float(odds['expected_rfi']))} expected."),
        "island_note": (f"At 200 loci and Nm < 1, {percent(correct_island[0])} of single-deme datasets "
                        f"and {percent(correct_island[1])} of dispersed datasets were correctly assigned."),
        "s10_sizes": ", ".join(f"{size:,}" for size in s10),
        "s10_note": "At 50 loci, correct assignment by reference count was " +
                    ", ".join(f"{percent(rate)} with {size:,}" for size, rate in s10.items()) + ".",
        "fis_note": (f"At 50 loci and k = 0.8, {fis[0]} of {holdouts} RFI holdouts were correctly assigned with "
                     f"Fᵢₛ and {fis[1]} without it."),
        "extended": "reference_extension" in run,
    }


def command(figure, run):
    if figure in ("S5", "S6"):
        stage = "chimpanzees"
    elif figure == "S10":
        stage = "s10"
    elif figure.startswith("S"):
        stage = "supplement"
    else:
        stage = "main"
    if "reference_extension" not in run:
        return f"snakemake --cores 4 build/render/{stage}"
    base = "snakemake --cores 16 --rerun-incomplete --configfile config/run-100k.json"
    if run["reference_extension"]["archived_per_model"] == 100000:
        return base + "\n" + base.replace("run-100k.json", "run-1m.json")
    return base


def copy_annotated_paper():
    source = READER
    target = DIST / "annotated-paper"
    target.mkdir(parents=True, exist_ok=True)
    for name in ("paper.js", "original.js", "reader.js", "styles.css"):
        shutil.copy2(source / name, target / name)
    html = (source / "index.html").read_text()
    (target / "index.html").write_text(html.replace("../figure-compare/dist/index.html", "../index.html"))


def make_workflow_archive():
    workflow = json.loads((ROOT / "config" / "workflow.json").read_text())
    banks = [Path("figures") / entry["subdirectory"] / name
             for entry in workflow["stages"].values() for name in entry["banks"]]
    with ZipFile(DIST / "workflow.zip", "w", compression=ZIP_DEFLATED) as archive:
        for filename in PROJECT_FILES:
            archive.write(source_path(filename), filename)
        for filename in banks:
            archive.write(ROOT / filename, filename)
        for directory in DATA["source_directories"]:
            for path in sorted((ROOT / directory).rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(ROOT))
        for directory, target in ((READER, "hypertext-paper"), (DIST, "figure-compare/dist")):
            for path in sorted(directory.rglob("*")):
                relative = path.relative_to(directory)
                if path.is_file() and not GENERATED.intersection(relative.parts):
                    archive.write(path, Path(target) / relative)
        for path in (*sorted(Path(__file__).parent.glob("*.json")), Path(__file__)):
            archive.write(path, Path("figure-compare") / path.name)


def configure_paths(args):
    global FIGURE_DIR, DIST, READER, ASSETS, RESEARCH
    FIGURE_DIR, DIST, READER = args.figures, args.dist, args.reader
    ASSETS, RESEARCH = DIST / "assets", DIST / "research"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figures", type=Path, default=FIGURE_DIR)
    parser.add_argument("--dist", type=Path, default=DIST)
    parser.add_argument("--template", type=Path)
    parser.add_argument("--reader", type=Path, default=READER)
    args = parser.parse_args()
    configure_paths(args)
    if args.template:
        shutil.copytree(args.template, args.dist, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns(*GENERATED))

    for directory in (ASSETS/"original", ASSETS/"replicate"):
        directory.mkdir(parents=True, exist_ok=True)
    for directory in DATA["source_directories"]:
        shutil.copytree(ROOT/directory, RESEARCH/directory, dirs_exist_ok=True)
    run = json.loads(source_path(MAIN+"run.json").read_text())
    extended = "reference_extension" in run
    bulky_banks = (MAIN+"simulation-bank.npz", SUP+"figure-S10-reference-bank.npz")
    for file in (*PROJECT_FILES, MAIN+"run.json", SUP+"supplement-simulation-bank.npz",
                 *(() if extended else bulky_banks), SUP+"table-S1-coverage.csv",
                 MAIN+"recreated-figures.pdf", CHIMP+"observed.csv",
                 CHIMP+"model-probabilities.csv", CHIMP+"east_6-loci.csv", CHIMP+"west_49-loci.csv"):
        copy(file)
    for setting in ("simulation", "data"):
        effective = MAIN+f"config/{setting}.json"
        if source_path(effective).is_file():
            copy(effective)
        else:
            path = RESEARCH / "figures" / "config" / f"{setting}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / "config" / f"{setting}.json", path)
    if extended:
        for bank in bulky_banks:
            (RESEARCH / bank).unlink(missing_ok=True)
    items = []
    plots = {}
    with tempfile.TemporaryDirectory() as td:
        for fig, title, kind, summary, note, method, script, functions, data in FIGURES:
            folder = CHIMP if fig in ("S5", "S6") else SUP if fig.startswith("S") else MAIN
            replicate = folder+f"figure-{fig}"
            shutil.copy2(source_path(replicate+".png"), ASSETS/"replicate"/f"{fig}.png")
            source = (ROOT/script).read_text().splitlines()
            definitions = {node.name: node for node in ast.parse("\n".join(source)).body
                           if isinstance(node, ast.FunctionDef)}
            code = [{"name": name, "line": definitions[name].lineno,
                     "text": "\n".join(source[definitions[name].lineno-1:definitions[name].end_lineno])}
                    for name in functions]
            items.append(dict(id=fig,title=title,kind=kind,summary=summary,note=note,method=method,
                              publishedMethod=PUBLISHED_METHODS[fig],
                              original=original_image(fig,Path(td)),replica=copy(replicate+".pdf"),
                              file=copy(data) if data else None,script=script,
                              command=command(fig, run),code=code))
            plots[fig] = read_rows(data)
    coverage = read_rows(SUP+"table-S1-coverage.csv")
    metrics = run_presentation(run, plots, coverage)
    for item in items:
        for field in ("note", "method"):
            item[field] = Template(item[field]).substitute(metrics)
    (DIST/"run-data.js").write_text("globalThis.REPRODUCTION_RUN = " + json.dumps(metrics, ensure_ascii=False) + ";\n")
    (ASSETS/"content.js").write_text("window.ATLAS = " + json.dumps(items, ensure_ascii=False) + ";\n")
    (ASSETS/"plots-data.js").write_text("window.FIGURE_DATA = " + json.dumps(plots, separators=(",",":")) + ";\n")
    legends = json.loads(Path(__file__).with_name("figure-legends.json").read_text())
    if set(legends) != {item["id"] for item in items}:
        raise ValueError("The published and reproduced legends must cover all figures.")
    for item in legends.values():
        item["replica"] = Template(item["replica"]).substitute(metrics)
    (DIST/"legends-data.js").write_text("window.FIGURE_LEGENDS = " + json.dumps(legends) + ";\n")
    overview = json.loads(Path(__file__).with_name("overview.json").read_text())
    for topic in overview["topics"]:
        for section in topic["sections"]:
            section["replica"]["text"] = Template(section["replica"]["text"]).substitute(metrics)
    (DIST/"overview-data.js").write_text("window.PAPER_OVERVIEW = " + json.dumps(overview) + ";\n")
    background = {
        "topics": json.loads(Path(__file__).with_name("background.json").read_text()),
        "references": json.loads(Path(__file__).with_name("references.json").read_text()),
    }
    if extended:
        for topic in background["topics"]:
            for group in topic.get("groups", [topic]):
                for card in group["cards"]:
                    for source in card.get("links", []):
                        if source.get("path") == MAIN+"simulation-bank.npz":
                            source.pop("path")
                            source.update(label="How to regenerate the extended reference banks", href="#paper/build")
    (DIST/"background-data.js").write_text("window.PAPER_BACKGROUND = " + json.dumps(background) + ";\n")
    tables = {
        "priors": json.loads(Path(__file__).with_name("table-priors.json").read_text()),
        "coverage": coverage,
        "chimpanzees": read_rows(CHIMP+"model-probabilities.csv"),
    }
    (DIST/"tables-data.js").write_text("window.PAPER_TABLES = " + json.dumps(tables) + ";\n")
    copy_annotated_paper()
    make_workflow_archive()
    shutil.copy2(__file__, RESEARCH / "prepare_assets.py")




if __name__ == "__main__":
    main()
