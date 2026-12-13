#!/usr/bin/env python3
"""Build the offline annotated companion from the project inputs and saved FEEMS results."""
import argparse
import ast
import csv
import json
import re
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from trace import ARTICLE, AUDIT, DOI, FEEMS, LICENSE, MERGE, SHASTRY, SUPPLEMENT, WORKFLOW
from trace import bibliography, build_trace, link, text

HERE = Path(__file__).resolve().parent
TABLE_DATA = "feems-rerun/results/summaries/"
ASSETS = {
    "sources/article.pdf", "sources/supplement.pdf", "README.md", "data-access.md",
    "data/studies-access.csv", "data/verified-downloads.csv", "data/ebc-id-matches.csv",
    "data/panels.csv", "outputs/table2-torus.csv", "outputs/table2-torus.png",
    "outputs/s5-r2.png", "outputs/s6-residuals.png", "analysis/audit_study_access.py",
    "analysis/check_table2.R", "analysis/make_manifest.py", "analysis/requirements.txt",
    TABLE_DATA + "panel-summary.csv", TABLE_DATA + "fit-r2.csv",
}
FIGURE_CODE = {
    "1": ("render.py", "figures_1_2"), "2": ("render.py", "figures_1_2"),
    "S1": ("fit_ascertainment.py", "main"),
    "S2": ("render.py", "sensitivity_figures"), "S3": ("render.py", "sensitivity_figures"),
    "S4": ("render.py", "sensitivity_figures"), "S5": ("diagnostics.py", "correlations_and_bins"),
    "S6": ("render.py", "distance_figures"), "S7": ("render.py", "language_and_residuals"),
    "S8": ("diagnostics.py", "main"), "S9": ("render.py", "africa_and_ascertainment"),
}
LEGEND_NOTES = {
    "1": "The main text reports 19 of 25 topographic alignments and then describes seven remaining troughs.",
    "S5": "The artwork shows five predictors per panel. The legend names geographic distance, EEMS and 10-PC PCA.",
    "S6": "Digitizing the published bars gives lower EEMS errors in SEA bins 1–5 and lower PCA errors in bins 6–10. In SAKS, EEMS is lower in bin 4.",
}


def load(name):
    return json.loads((HERE / name).read_text())


def js(target, name, value):
    target.write_text(f"globalThis.{name} = " + json.dumps(value, ensure_ascii=False, separators=(",", ":")) + ";\n")


def local_url(source):
    if source.startswith(("https://", "http://", "#")):
        return source
    return "research/" + source


def csv_rows(project, path):
    with (project / path).open(newline="") as origin:
        return list(csv.DictReader(origin))


def figure_content(manifest, project, article):
    legends = load("supplement-legends.json")
    for figure in article.findall("./body/fig"):
        legends[figure.get("id").rsplit("F", 1)[1]] = text(figure.find("caption"))
    figures, plots, evidence = [], {}, {}
    assets = set(ASSETS)
    for entry in manifest["figures"]:
        figure_id = entry["id"]
        for key in ("original", "replica"):
            for field in ("image", "document"):
                if target := entry[key].get(field):
                    if local_url(target).startswith("research/"):
                        assets.add(target.split("#")[0])
                    entry[key][field] = local_url(target)
        evidence[figure_id] = entry
        if figure_id.startswith("T"):
            continue
        resources = []
        for source in entry["resources"]:
            href = local_url(source["path"])
            if href.startswith("research/"):
                assets.add(source["path"].split("#")[0])
            resources.append(dict(label=source["label"], path=href))
        filename, function = FIGURE_CODE[figure_id]
        source = "feems-rerun/" + filename
        assets.add(source)
        code = (project / source).read_text()
        node = next(node for node in ast.parse(code).body
                    if isinstance(node, ast.FunctionDef) and node.name == function)
        resources.append(dict(label=filename, path=local_url(source)))
        figures.append(dict(id=figure_id, title=entry["title"], kind=entry["kind"], summary=entry["summary"],
                            publishedMethod=entry["published"], method=entry["method"], note=entry["difference"],
                            original=entry["original"]["document"], replica=entry["replica"]["document"],
                            originalImage=entry["original"]["image"], replicaImage=entry["replica"]["image"],
                            plotDescription=entry["method"], resources=resources,
                            command="\n".join(command["command"] for command in entry["commands"]),
                            code=[dict(name=f"{filename} · {function}, line {node.lineno}",
                                       text=ast.get_source_segment(code, node))]))
        plots[figure_id] = entry.get("plots", [])
    legends = {
        key: dict(original=legends[key], replica=figure["method"], note=LEGEND_NOTES.get(key))
        for key, figure in evidence.items() if not key.startswith("T")
    }
    return figures, plots, evidence, legends, assets


def overview_content(manifest):
    notes = load("overview.json")
    topics = []
    for topic in manifest["overview"]["topics"]:
        if topic["id"] not in notes:
            continue
        detail = notes[topic["id"]]
        topic["takeaway"] = detail["takeaway"]
        for result, published in zip(topic["sections"], detail["published"], strict=True):
            result["original"]["text"] = published
            for version in ("original", "replica"):
                for source in result[version]["links"]:
                    if "path" in source:
                        source["href"] = local_url(source.pop("path"))
                    if source.get("figure", "").startswith("T"):
                        source["href"] = "#tables/" + source.pop("figure")
        topics.append(topic)
    return dict(summary="We ask how the relationship between genetic and geographic distance varies across Africa and Eurasia.",
                topics=topics, landing=dict(
                    design="We combine SNP data from 27 studies and use effective migration surfaces and PCA to compare genetic differentiation across seven geographic panels.",
                    findings={topic["id"]: topic["takeaway"] for topic in topics},
                    discussion=dict(entries=[
                        dict(title="Fast estimation of effective migration surfaces", type="Methodological follow-up",
                             text="FEEMS estimates relative edge weights on a spatial graph using a penalized fit. The later reanalysis uses public genotypes and FEEMS for the comparison figures.",
                             link=link("FEEMS · Marcus et al. (2021)", "https://doi.org/10.7554/eLife.61927")),
                        dict(title="Long-distance gene flow and spatial genetic structure", type="Later analysis",
                             text="Shastry and colleagues extend FEEMS to model long-distance gene flow, and provide the public Afro-Eurasian data used for the companion’s rerun.",
                             link=link("Shastry et al. (2025)", SHASTRY)),
                    ], scope="The original analyses use EEMS. The companion’s later FEEMS run uses a public subset and different fitting and uncertainty summaries.",
                        sources=[link("Published article", DOI), link("FEEMS run and results", FEEMS)])))


def background_content(article):
    def card(title, description, *links):
        return dict(title=title, text=description, links=links)
    return dict(topics=[
        dict(id="eems", title="Effective migration surfaces",
             intro="The maps describe where human genetic differentiation rises more or less rapidly with geographic distance.",
             cards=[
                 card("Isolation by distance", "Nearby populations often share more genetic variation than distant populations. Spatial models describe how that relationship changes across a landscape.",
                      link("Claim · isolation by distance", "#claim-isolation")),
                 card("Estimated Effective Migration Surfaces", "EEMS fits a triangular graph with local effective migration and within-deme diversity. A trough marks an area where differentiation rises quickly with distance relative to the panel.",
                      link("Claim · effective migration", "#claim-effective"), link("Figure 1", "#1")),
                 card("FEEMS and the public-data run", "FEEMS estimates relative edge weights by optimizing a penalized likelihood. In the companion, changing the penalty quantifies sensitivity to smoothing.",
                      link("FEEMS run record", FEEMS), link("Figure S4", "#S4")),
             ]),
        dict(id="models", title="Models and procedures", cards=[
            card("PCA and fit", "Principal components summarize major directions of genetic variation. EEMS incorporates location, which can help identify local changes that are subtle in a biplot.",
                 link("Claim · EEMS and PCA", "#claim-pca"), link("Explore Figure S6", "#S6/explore")),
            card("Panel-level differentiation", "Panel-wide FST measures absolute differentiation. EEMS and FEEMS maps show fitted rates relative to the panel.",
                 link("Claim · FST", "#claim-fst"), link("Table S2", "#tables/T2")),
        ]),
        dict(id="data", title="Data sources", cards=[
            card("Original genotype inputs", "We obtained SNP genotypes from 27 studies. The source table records study-release availability and the extent of overlap with the public AEA dataset.",
                 link("Supplementary Table S1", "#tables/T1"), link("Source access audit", AUDIT),
                 link("Published merge workflow", MERGE)),
            card("Analysis code and public data", "The published analysis archive specifies regional filters and plotting rules. The later FEEMS workflow bundles the public genotypes, scripts and saved fits.",
                 link("Original analysis workflow", WORKFLOW), link("Public Shastry et al. data", "https://zenodo.org/records/15007585"),
                 link("FEEMS workflow (ZIP)", "workflow.zip")),
        ]),
    ], references=bibliography(article))


def build(project, output):
    article = ET.parse(HERE / "paper.xml")
    manifest = json.loads((project / "figure-manifest.json").read_text())
    figures, plots, metadata, legends, assets = figure_content(manifest, project, article)
    overview = overview_content(manifest)
    for topic in overview["topics"]:
        for section in topic["sections"]:
            for version in ("original", "replica"):
                for ref in section[version]["links"]:
                    if ref.get("href", "").startswith("research/"):
                        assets.add(ref["href"][len("research/"):].split("#")[0])
    paper, original = build_trace(article, load("claims.json"), metadata)
    paper["license"] = link("Article text license (CC BY 4.0)", LICENSE)
    tables = dict(studies=csv_rows(project, "data/studies-access.csv"),
                  panels=csv_rows(project, "data/panels.csv"),
                  feems=[row for row in csv_rows(project, TABLE_DATA + "panel-summary.csv")
                         if row["name"] in {"AEA","WEA","CEA","SEA","AFR","SAKS","SAB","AFR-exclusions"}],
                  fit={row["panel"]: row for row in csv_rows(project, TABLE_DATA + "fit-r2.csv")})
    for path in assets:
        if not (project / path).is_file():
            raise FileNotFoundError(project / path)
    shutil.copytree(HERE / "template", output)
    for path in sorted(assets):
        dest = output / "research" / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(project / path, dest)
    source_dir = output / "research" / "annotation"
    source_dir.mkdir()
    # The exact browser template is already at the root of the companion.
    for path in HERE.iterdir():
        if path.is_file():
            shutil.copy2(path, source_dir / path.name)
    for path, name, value in [
        ("assets/content.js", "ATLAS", figures), ("assets/plots-data.js", "FIGURE_PLOTS", plots),
        ("overview-data.js", "PAPER_OVERVIEW", overview), ("background-data.js", "PAPER_BACKGROUND", background_content(article)),
        ("tables-data.js", "PAPER_TABLES", tables), ("legends-data.js", "FIGURE_LEGENDS", legends),
        ("annotated-paper/paper.js", "paper", paper), ("annotated-paper/original.js", "originalPaper", original),
    ]:
        js(output / path, name, value)
    (output / "START-HERE.txt").write_text(
        "Open index.html in a browser. The annotated paper, figures, and tables work offline.\n"
        "workflow.zip contains the FEEMS analysis, public data and fitted outputs.\n")
    (output / "annotated-paper" / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Annotated paper</title>'
        '<script>location.replace("../index.html" + (location.hash || "#article"))</script>'
        '<a href="../index.html#article">Read the annotated paper</a>\n')
    shutil.copy2(project / "peter-2019-feems-workflow.zip", output / "workflow.zip")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=HERE.parent)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--zip", type=Path)
    args = parser.parse_args()
    build(args.project, args.output)
    if args.zip:
        with ZipFile(args.zip, "x", ZIP_DEFLATED, compresslevel=3) as archive:
            for file in sorted(args.output.rglob("*")):
                if file.is_file():
                    archive.write(file, Path("peter-companion") / file.relative_to(args.output))


if __name__ == "__main__":
    main()
