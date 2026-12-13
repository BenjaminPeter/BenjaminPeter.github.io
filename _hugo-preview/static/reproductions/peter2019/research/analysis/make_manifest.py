"""Construct the paper-reproduction starter manifest from the checked outputs."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTICLE = "sources/article.pdf"
SUP = "sources/supplement.pdf"
AUTHOR = "https://github.com/NovembreLab/eems-around-the-world/blob/c1443ef034f447cc41e1ff90c3b067e04d6f8fa0/"
PAGES = {"1": 2, "2": 3, "S1": 3, "S2": 4, "S3": 5, "S4": 6, "S5": 7, "S6": 7, "S7": 8, "S8": 9, "S9": 10, "T1": 1, "T2": 3}


def rows(path):
    with (ROOT / path).open(newline="") as stream:
        return list(csv.DictReader(stream))


def link(label, path):
    return {"label": label, "path": path}


def figure_link(fid):
    label = f"Table S{fid[1:]}" if fid.startswith("T") else f"Figure {fid}"
    return {"label": label, "figure": fid}


def doc(fid):
    return f"{ARTICLE if fid.isdigit() else SUP}#page={PAGES[fid]}"


def plot(label, traces, **layout):
    return {"label": label, "data": traces, "layout": {
        "margin": {"l": 56, "r": 28, "t": 32, "b": 60}, "autosize": True, **layout
    }}


def item(fid, title, kind, published, gap, script):
    table = fid.startswith("T")
    image = {"1": "artwork/figure-000.jpg", "2": "artwork/figure-001.jpg"}.get(fid, f"artwork/{fid.lower()}.png")
    original = {"document": doc(fid), "image": image, "note": "Published artwork · Peter, Petkova and Novembre"}
    return {
        "id": fid, "group": "Supplementary tables" if table else ("Main figures" if fid.isdigit() else "Supplementary figures"),
        "title": title, "kind": kind, "summary": published,
        "original": original, "replica": {"note": gap}, "published": published,
        "method": "Checked the published setup against the author archive and traced the inputs and outputs.",
        "difference": gap, "resources": [link("Published source", doc(fid)), link("Author workflow", AUTHOR + script), link("Reproduction record", "README.md")],
        "plot_note": gap,
    }


figures = [
    item("1", "Afro-Eurasian population structure", "EEMS and PCA",
         "Panel a maps the Afro-Eurasian EEMS posterior mean over 686 demes at roughly 500 km spacing. Panel b shows individual PC scores and location medians for the same study panel of 4,697 individuals from 370 locations.",
         "A refit requires the final AEA PLINK files, grid assignments and EEMS chains or PCA scores.",
         "sfiles/paper_figures.snake"),
    item("2", "Regional genetic structure", "EEMS and PCA",
         "Panel a supplies the scale. EEMS maps appear in b/e/g/h/k/l (WEA, CEA, AFR, SEA, SAKS and SAB). PCA appears in c/d/f/i/j/m (WEA, Europeans in WEA, CEA, SEA, AFR and combined southern African samples).",
         "Regional genotype sets, saved EEMS draws and PC scores are unavailable for a direct rerun.",
         "config/paper.yaml"),
    item("S1", "Ascertainment sensitivity", "EEMS sensitivity",
         "Four Human Origins SNP ascertainment groups are shown in migration panels a–d and diversity panels f–i. Panels e and j give the scales.",
         "The figure is available for comparison. Ascertainment-specific SNP inputs and posterior output are needed to quantify stability.",
         "sfiles/eems.snake"),
    item("S2", "Afro-Eurasian troughs and variance", "Posterior diagnostics",
         "Panel a marks cells with below-average effective migration in more than 95% of retained draws. Panel b shows posterior variance.",
         "A numerical reconstruction needs the grid and retained posterior draws.",
         "sfiles/eems.snake"),
    item("S3", "Regional troughs", "Posterior diagnostics",
         "Trough masks for WEA (a), CEA (b), AFR (c), southern Africa (d, labeled SAHG), and SEA (e).",
         "The exact masks require the regional grid and retained posterior draws.",
         "sfiles/eems.snake"),
    item("S4", "Regional migration variance", "Posterior diagnostics",
         "Panel a gives the scale. The regional panels b–f give the posterior variance with grid-fitted sample locations.",
         "The regional grid, draws and projection are needed to reproduce the variance maps.",
         "sfiles/eems.snake"),
    item("S5", "Observed and fitted genetic distances", "Published-label replot",
         "Hexbins and printed simple-regression R² compare geographic, EEMS, and 2-, 10- and 100-PC PCA distances in six panels.",
         "The redraw uses printed R² values. Regression estimates and hexbins require the original pair-distance matrices.",
         "scripts/dists.R"),
    item("S6", "Fit across genetic-distance bins", "Digitized bars",
         "Median absolute fit error for EEMS and 10-PC PCA is shown within ten equal-count bins of observed genetic distance.",
         "The Southeast Asian bars split at bin 5 and the KhoeSan bars favor EEMS in bin 4, in tension with the caption's claims of uniform rankings.",
         "scripts/dist_decile_rsq.R"),
    item("S7", "Genetic distance and language groups", "Pairwise distances",
         "Six sets of adjacent language groups are compared using genetic dissimilarity against geographic distance.",
         "Recreating the curves requires the study's pair-distance matrices and harmonized language assignments.",
         "sfiles/distances.snake"),
    item("S8", "EEMS fit residuals by population", "Model diagnostic",
         "The figure shows population median absolute residuals scaled by each population's median distance and highlights groups by reported history and subsistence.",
         "Observed and fitted population distance matrices and matching annotations are required.",
         "sfiles/eems.snake"),
    item("S9", "Africa after sample exclusions", "EEMS sensitivity",
         "Panel a shows the alternative EEMS surface and panel b shows troughs. The eastern trough breaks up after selected populations are excluded.",
         "The alternative run requires the exact exclusions, genotype matrix and posterior output.",
         "config/subset.json"),
    item("T1", "Source study counts", "Count audit",
         "The supplement tabulates sample and location counts for each of 27 source studies.",
         "The 27 sample counts sum to 6,030 versus 6,066 in the main text. The final roster is needed to reconcile the two.",
         "sfiles/paper_figures.snake"),
    item("T2", "Panel settings and differentiation", "Torus calculation",
         "Seven panels are listed with individual, location and SNP counts, grid sizes, empirical and model-implied FST, and reported support versus constant migration.",
         "Four of seven ~500 km values agree within rounding from the published adjacent-deme values. CEA, WEA and SAB differ.",
         "scripts/get_induced_fst.R"),
]
by_id = {figure["id"]: figure for figure in figures}
by_id["T1"]["summary"] = "All 27 source studies with published counts, genotype access status and verified coverage in the public Afro-Eurasian release."
by_id["T1"]["resources"].extend([
    link("Annotated Table S1 (CSV)", "data/studies-access.csv"),
    link("Downloaded file inventory and checksums", "data/verified-downloads.csv"),
    link("Estonian Biocentre sample-ID checks", "data/ebc-id-matches.csv"),
    link("Public Afro-Eurasian deposit", "https://zenodo.org/records/15007585"),
    link("Acquisition notes", "data-access.md"),
    link("Acquisition audit code", "analysis/audit_study_access.py"),
])

r_squared = rows("data/published-r2.csv")
residuals = rows("outputs/s6-residuals.csv")
torus = rows("outputs/table2-torus.csv")

for fid, image, source, command, detail, data in [
    ("S5", "outputs/s5-r2.png", "analysis/replot.py", "python analysis/replot.py",
     "Transcribed all 30 printed R² labels into CSV and generated the heatmap directly from those values.", "data/published-r2.csv"),
    ("S6", "outputs/s6-residuals.png", "analysis/replot.py", "python analysis/replot.py",
     "Extracted 120 bar heights from the original raster using the published y-axis. The ranking comparison allows a two-pixel tolerance (~0.00089 residual units).", "outputs/s6-residuals.csv"),
    ("T1", None, "analysis/replot.py", "python analysis/replot.py",
     "Transcribed the study-level counts and summed the 27 rows. Location counts can repeat across studies.", "data/studies.csv"),
    ("T2", "outputs/table2-torus.png", "analysis/check_table2.R", "Rscript analysis/check_table2.R",
     "Evaluated the torus integral from the released R code. Using the printed adjacent FST values, inferred the predicted ~500 km values with rounding bounds.", "outputs/table2-torus.csv"),
]:
    figure = by_id[fid]
    figure["replica"] = {"image": image, "document": data, "note": detail}
    figure["method"] = detail
    figure["run_context"] = "Run from the extracted app’s research directory. The reproduction notes list verified dependencies."
    figure["commands"] = [{"label": "Regenerate the check", "command": command}]
    figure["resources"].extend([link("Data CSV", data), link("Executed script", source), link("Numerical checks", "outputs/checks.json")])

methods = ["geographic_km", "EEMS", "PCA_2", "PCA_10", "PCA_100"]
labels = ["Geography", "EEMS", "2 PCs", "10 PCs", "100 PCs"]
by_id["S5"]["plots"] = [plot("Printed R² labels by panel and predictor", [{
    "type": "heatmap", "z": [[float(row[method]) for method in methods] for row in r_squared],
    "x": labels, "y": [row["panel"] for row in r_squared], "zmin": 0, "zmax": 1,
    "colorscale": "YlGnBu", "hovertemplate": "%{y} · %{x}<br>Published R² %{z:.2f}<extra></extra>",
}], yaxis={"autorange": "reversed"})]

by_id["S6"]["plots"] = [
    plot(f"{row['panel']} · digitized residuals", [{
        "type": "bar", "name": label, "marker": {"color": color}, "x": list(range(1, 11)),
        "y": [float(r[key]) for r in residuals if r["panel"] == row["panel"]],
        "hovertemplate": "Bin %{x}<br>%{y:.4f}<extra>%{fullData.name}</extra>",
    } for key, label, color in [("EEMS", "EEMS", "#bb4d4b"), ("PCA_10", "PCA · 10 PCs", "#007e82")]],
        barmode="group", xaxis={"title": "Genetic distance bin", "dtick": 1},
        yaxis={"title": "Residual error", "range": [0, 0.13]}, legend={"orientation": "h", "y": 1.12})
    for row in r_squared
]
by_id["T2"]["plots"] = [plot("Published and calculated model-implied FST at ~500 km", [
    {"type": "scatter", "mode": "markers", "name": "Published", "x": [row["panel"] for row in torus],
     "y": [float(row["published_500km_percent"]) for row in torus], "marker": {"size": 10, "color": "#007e82"}},
    {"type": "scatter", "mode": "markers", "name": "Calculated", "x": [row["panel"] for row in torus],
     "y": [float(row["predicted_500km_percent"]) for row in torus], "marker": {"size": 10, "color": "#bb4d4b", "symbol": "diamond"},
     "error_y": {
         "type": "data", "symmetric": False,
         "array": [float(row["upper_from_rounding"]) - float(row["predicted_500km_percent"]) for row in torus],
         "arrayminus": [float(row["predicted_500km_percent"]) - float(row["lower_from_rounding"]) for row in torus],
     }},
], yaxis={"title": "Model-implied FST (%)"}, legend={"orientation": "h", "y": 1.12})]


def section(label, original, check, published_links=(), check_links=()):
    return {"label": label, "original": {"text": original, "links": list(published_links)},
            "replica": {"text": check, "links": list(check_links)}}


def topic(id_, title, takeaway, ids, parts):
    return {"id": id_, "short": title, "title": title, "takeaway": takeaway, "figures": ids, "sections": parts}


topics = [
    topic("spatial-patterns", "Effective migration varies across space",
          "The authors found troughs and corridors across the seven fitted panels, with low absolute population differentiation.",
          ["1", "2", "S2", "S3", "S4", "T1", "T2"], [
        section("Motivation", "Local spatial structure can depart from the usual increase in genetic differentiation with geographic distance.",
                "The audit examines how that departure is represented and which quantitative results can be checked.",
                [link("EEMS methods", "https://doi.org/10.1038/ng.3464")]),
        section("Assumptions", "EEMS models relative migration and within-deme diversity on a stepping-stone grid. A trough uses a posterior threshold and an annotation of connected low-rate regions.",
                "The available archive exposes the workflow and grid assets. Original chain outputs and exact final input files are needed to apply the posterior threshold independently.",
                [figure_link("S2"), figure_link("S4")], [link("Sampler rules", AUTHOR + "sfiles/eems.snake")]),
        section("Evidence", "Summarize the SNP panel, fit variable and constant migration models, then inspect posterior maps and reported support.",
                "Source counts sum to 6,030 rather than 6,066. The reported support values are positive, but the checked-in script contrasts mean log quantities and does not establish the published marginal-likelihood calculation. The torus distance check agrees in four panels.",
                [figure_link("1"), figure_link("2"), figure_link("T2")],
                [figure_link("T1"), link("Torus results", "outputs/table2-torus.csv"), link("Archived comparison script", AUTHOR + "scripts/bf.R"), link("Public genotype availability", "data/studies-access.csv")]),
        section("Connections", "Low absolute differentiation gives context for conspicuous colors on a relative migration scale.",
                "See the distance-fit audit and review missing inputs in the reproduction record.",
                [link("Slatkin (1991)", "https://pubmed.ncbi.nlm.nih.gov/1765264/")], [link("Reproduction record", "README.md")]),
    ]),
    topic("geography-and-history", "Troughs and corridors align with geography and history",
          "The authors identify broad topographic alignments and propose regional connections to language, subsistence, and migration history.",
          ["1", "2", "S3", "S7"], [
        section("Motivation", "A single Afro-Eurasian map can show broad features, while smaller panels can resolve narrower zones of divergence.",
                "The comparison keeps visual alignment, genetic evidence, and historical interpretation distinct.", [figure_link("1"), figure_link("2")]),
        section("Assumptions", "Alignments with barriers and language boundaries are interpreted from mapped features and depend on sampling and resolution.",
                "The published artwork supports checking displayed labels. A formal overlap test would require specified geography and fitted mask inputs.", [figure_link("S3"), figure_link("S7")]),
        section("Evidence", "The authors report 19 of 25 AEA troughs near plausible geographic obstacles. The regional results discuss language contact zones and candidate Central Eurasian and Island Southeast Asian corridors.",
                "The text also describes seven remaining troughs (A19–A25), so the counts need reconciliation. The cited studies support historical plausibility, while the EEMS maps supply the spatial pattern.",
                [link("Article results", ARTICLE + "#page=2"), figure_link("2")],
                [link("Yunusbayev et al. on Turkic-speaking populations", "https://doi.org/10.1371/journal.pgen.1005068"),
                 link("Duggan and Stoneking on Austronesian expansion", "https://doi.org/10.1016/j.ajhg.2014.03.014")]),
        section("Connections", "The spatial alignments motivate hypotheses about population history.",
                "The Africa exclusion comparison illustrates how sample composition changes features used to motivate those hypotheses.", [figure_link("S9")]),
    ]),
    topic("fit-comparison", "EEMS and PCA emphasize different patterns",
          "The study compares broad PC gradients with localized EEMS departures. The fit ranking depends on region, distance bin, and measure.",
          ["1", "2", "S5", "S6"], [
        section("Motivation", "The paper asks how much geographic structure is exposed by incorporating geography directly.",
                "The two checks use the same published panels where both comparisons are available.", [figure_link("1"), figure_link("2")]),
        section("Assumptions", "S5 uses global R² for population pairs. S6 bins pairs by observed genetic distance and compares median absolute fit error.",
                "The S5 values inherit the printed precision. S6 uses the published axis and raster calibration. Neither metric supplies an out-of-sample test.",
                [figure_link("S5"), figure_link("S6")], [link("Extraction script", "analysis/replot.py")]),
        section("Evidence", "The biplots expose broad gradients, while the EEMS maps resolve selected troughs. Supplemental fits compare observed to modeled distances.",
                "WEA favors EEMS in all S6 bins. SEA favors EEMS in bins 1–5 and PCA in 6–10. In SAKS, EEMS has lower error in bin 4. The SEA and SAKS patterns differ from their caption summaries.",
                [figure_link("2"), figure_link("S6")], [link("Digitized bars", "outputs/s6-residuals.csv"), link("Fit checks", "outputs/checks.json")]),
        section("Connections", "Different fit measures capture different aspects of structure.",
                "SEA favors EEMS by 0.02 in the printed global R² against 10-PC PCA even though PCA has lower error in five S6 bins.",
                [figure_link("S5")], [link("Printed R² values", "data/published-r2.csv")]),
    ]),
    topic("robustness", "Ascertainment, sampling and model limits",
          "The paper reports stable migration surfaces across ascertainment panels and illustrates sensitivity to population inclusion.",
          ["S1", "S2", "S4", "S8", "S9"], [
        section("Motivation", "The paper considers whether marker ascertainment and population selection alter the map interpretation.",
                "The published sensitivity panels show what changed in those runs."),
        section("Assumptions", "EEMS represents nearby migration between demes. Overlapping groups and long-distance admixture can create difficult-to-fit cases.",
                "Matching a population to a map location and resolution is part of the model fit, particularly near sparsely sampled boundaries.", [link("Discussion", ARTICLE + "#page=5")]),
        section("Evidence", "Human Origins diversity surfaces vary with ascertainment. Removing selected African populations changes the eastern trough. Posterior variance and residual plots mark uncertainty and poor fit.",
                "These panels can be inspected side by side with the main results. A refit or a numerical map difference requires the missing panel definitions, pair distances, and posterior draws.",
                [figure_link("S1"), figure_link("S8"), figure_link("S9")], [figure_link("S2"), figure_link("S4")]),
        section("Connections", "The authors interpret local effective rates as a description of genetic similarity relative to geography. Historical claims draw on external evidence.",
                "The evidence for geographic and historic alignments is documented in the corresponding topic.", [link("Discussion", ARTICLE + "#page=5")]),
    ]),
    topic("build", "How this was built",
          "The offline companion combines publisher artwork, primary-source provenance, and deterministic checks on recoverable results.",
          [], [
        section("Sources", "The article and supplement were obtained through the Max Planck repository. The two author workflows were inspected at identified Git revisions.",
                "The PDFs are bundled and the figures were extracted from their embedded rasters. The article is attributed to the original authors.",
                [link("Repository record", "https://hdl.handle.net/21.11116/0000-0000-F130-9")], [link("Article", ARTICLE), link("Supplement", SUP)]),
        section("Executed analysis", "The supplement provides printed fit summaries and the model-implied differentiation table.",
                "The AI-assisted companion transcribes R², digitizes S6, then evaluates the torus conversion with the archived formula and rounded Table S2 inputs.",
                [figure_link("S5"), figure_link("S6"), figure_link("T2")], [link("Python analysis", "analysis/replot.py"), link("R analysis", "analysis/check_table2.R")]),
        section("Rerunning", "The authors' full workflow needs the permission-controlled merged genotype inputs and original configuration details.",
                "The packaged methods pages give commands for the checks shown here. The reproduction notes document the full-fit prerequisites.",
                [link("Author analysis repository", AUTHOR.split("/blob/")[0])],
                [link("Reproduction notes", "README.md"), link("Python dependencies", "analysis/requirements.txt")]),
    ]),
]

manifest = {
    "title": "Genetic Landscapes Reveal How Human Genetic Diversity Aligns with Geography",
    "citation": "Benjamin M. Peter, Desislava Petkova and John Novembre",
    "venue": "Molecular Biology and Evolution · Online 2019 · April 2020 issue",
    "paper": ARTICLE, "notes": "README.md",
    "bundle": [SUP, "analysis/requirements.txt", "data/panels.csv", "analysis/make_manifest.py"],
    "figures": figures, "overview": {
        "summary": "The paper uses estimated effective migration surfaces and PCA to describe spatial genetic variation across Africa and Eurasia. This companion links the published figures to their methods and checks recoverable fit summaries and the differentiation table.",
        "topics": topics,
    },
}
(ROOT / "figure-manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
