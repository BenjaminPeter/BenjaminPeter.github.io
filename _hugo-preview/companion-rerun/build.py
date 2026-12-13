"""Build the new readers alongside the original Peter Lab companions."""

import csv
from html import escape
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit

from PIL import Image

from equations import EQUATIONS
from studies import STUDIES, TABLES

HERE = Path(__file__).resolve().parent
STATIC = HERE.parent / "static" / "reproductions"
TABS = {
    "overview": "Overview", "paper": "Paper", "equations": "Equations", "figures": "Figures",
    "tables": "Tables", "background": "Background & references", "build": "How this was built",
}


def link(label, href, attributes=""):
    return f'<a href="{escape(href)}"{attributes}>{escape(label)}</a>'


def list_items(items):
    return "<ul>" + "".join(f"<li>{item}</li>" for item in items) + "</ul>"


class Reader:
    def __init__(self, slug, study):
        self.slug = slug
        self.study = study
        self.directory = STATIC / slug
        self.previous = f"../{slug}/"
        self.doi_url = f"https://doi.org/{study['doi']}"
        self.claims = {claim[0]: claim for claim in study["claims"]}
        self.equations = EQUATIONS[slug]
        self.source = json.loads(subprocess.check_output(
            ["node", HERE / "read-sources.cjs", self.directory], text=True
        ))
        self.figures = {item["id"]: item for item in self.source["figures"]}
        self.reference_ids = {ref["id"] for ref in self.source["references"]}
        self.pdf = self.asset(study["pdf"])

    def asset(self, path):
        if path.startswith(("http://", "https://")):
            return path
        if path.startswith("#"):
            return self.previous + path
        if not (self.directory / urlsplit(path).path).is_file():
            raise FileNotFoundError(f"{self.slug}: {path}")
        return self.previous + path

    def overview(self):
        findings = "".join(
            f'<li><h3>{link(title, "#claim-" + key)}</h3><p>{escape(motivation)}</p>'
            f'<p>{link("Figure " + figures[0], "#" + figures[0] + "/methods?claim=" + key)} · '
            f'{link("Evidence record", self.asset(output))}</p></li>'
            for key, title, motivation, _, _, _, _, figures, output in self.claims.values()
        )
        doi, record = self.study["doi"], self.study["altmetric"]
        details = f"https://www.altmetric.com/details/{record}"
        image = f"https://api.altmetric.com/donut/{record}_64x64.png"
        return f"""
<section aria-labelledby="glance"><h2 id="glance">Study at a glance</h2><p class="lead">{escape(self.study['summary'])}</p></section>
<section aria-labelledby="findings"><h2 id="findings">Main findings</h2><ol class="findings">{findings}</ol></section>
<section aria-labelledby="followup"><div class="attention"><h2 id="followup">Commentary and follow-up</h2>
<div class="altmetric-embed" data-badge-type="donut" data-hide-no-mentions="true" data-doi="{escape(doi)}"></div>
<a class="altmetric-details" href="{details}"><img src="{image}" alt="" width="48" height="48" hidden>Altmetric attention</a></div>
{self.references(self.study["followup"])}
<p class="muted">Title, DOI and forward citations checked on November 29, 2026.</p></section>"""

    def references(self, records):
        return list_items(f"<strong>{link(title, self.asset(href))}</strong><p>{escape(note)}</p>"
                          for title, note, href in records)

    def passage_link(self, passage):
        return "#paper/" + passage

    def rewrite_passage_link(self, match):
        href = match[1]
        figure = re.fullmatch(r"#([0-9]+|S[0-9]+)(?:\?[^\x22]*)?", href)
        if figure and figure[1] in self.figures:
            href = "#" + figure[1]
        elif href.startswith("#background/references/") and href.split("/")[-1] in self.reference_ids:
            pass
        elif href.startswith("#equations/"):
            current = {"20": "gamma-decay"} if self.slug == "iasi2021" else {}
            key = href.split("/")[-1]
            href = "#equations/" + current[key] if key in current else self.previous + href
        elif href.startswith("#"):
            href = self.previous + href
        elif not urlsplit(href).scheme:
            href = self.previous + href
        return f'href="{href}"'

    def paper(self):
        sections = []
        toc = []
        for section in self.source["originalPaper"]:
            toc.append(link(section["title"], "#paper/section-" + section["id"]))
            chunks = []
            for group in section["groups"]:
                if group["title"]:
                    chunks.append(f'<h4>{escape(group["title"])}</h4>')
                for passage in group["passages"]:
                    key = passage["id"]
                    html = passage.get("html") or f'<p>{escape(passage.get("text", ""))}</p>'
                    html = re.sub(r'href="([^"]+)"', self.rewrite_passage_link, html)
                    related = [link(title, "#claim-" + claim)
                               for claim, title, _, _, _, _, source, _, _ in self.claims.values()
                               if source == key]
                    related += [link("Derivation · " + label, "#equations/" + eq)
                                for eq, _, label, source, *_ in self.equations if source == key]
                    note = ('<aside class="annotation">' + " · ".join(related) + "</aside>") if related else ""
                    chunks.append(f'<div id="{escape(self.passage_link(key)[1:])}" tabindex="-1">{html}{note}</div>')
            sections.append(f'<section id="paper/section-{section["id"]}" tabindex="-1">'
                            f'<h3>{escape(section["title"])}</h3>{"".join(chunks)}</section>')
        scope = ("Selected passages from the copyedited manuscript. The full text, equations, and bibliography are in the PDF."
                 if self.slug == "fstats-peter2016" else
                 "Article text from the local transcription. Editorial annotations link to the new claim records.")
        return f"""<h2>Paper</h2><p>{scope}</p>
<p>{link("Read the full paper (PDF)", self.pdf)} · {link("Claim outline", "#claim-outline")}</p>
<nav class="section-links" aria-label="Paper sections">{' '.join(toc)}</nav>
<div class="prose">{''.join(sections)}</div>"""

    def claim_outline(self):
        cards = []
        for key, title, motivation, assumptions, evidence, status, source, figures, output in self.claims.values():
            connections = []
            for a, b, forward, reverse in self.study["connections"]:
                if key in (a, b):
                    target, relation = (b, forward) if key == a else (a, reverse)
                    connections.append(f"{escape(relation)} {link(self.claims[target][1], '#claim-' + target)}")
            compare = " · ".join(link(f"Figure {fig}", f"#{fig}/methods?claim={key}") for fig in figures)
            cards.append(f"""<article id="claim-{key}" class="claim ruled" data-claim tabindex="-1">
<h3>{escape(title)}</h3><p class="status">{escape(status)}</p>
<h4>Motivation</h4><p>{escape(motivation)}</p>
<h4>Assumptions</h4><p>{escape(assumptions)}</p>
<h4>Evidence</h4><p>{escape(evidence)}</p>
<p>{link("Paper passage", self.passage_link(source))} · {link("Saved analysis output", self.asset(output))}</p>
<p>Compare figures · {compare}</p>
<h4>Connections</h4>{list_items(connections)}</article>""")
        return f"""<h2>Claim outline</h2><p>Editorial paraphrases in the author’s or authors’ voice.</p>
<p>{link("Back to the paper", "#paper")}</p>
<label for="claim-search">Search claims and evidence</label>
<input type="search" id="claim-search" placeholder="Search the outline">
<p id="claim-count" role="status">{len(cards)} claims</p>{''.join(cards)}"""

    def equation_view(self):
        cards = []
        toc = []
        for key, title, label, source, page, claim, formula, explanation, symbols in self.equations:
            toc.append(link(title, "#equations/" + key))
            original = self.pdf + f"#page={page}" if page else self.asset(self.study["supplement"])
            cards.append(f"""<article id="equations/{key}" class="ruled" tabindex="-1">
<h3>{escape(title)}</h3><p>{link(label, original)} · {link("Related paper passage", self.passage_link(source))}
· {link("Linked claim", "#claim-" + claim)}</p>
<div class="formula" tabindex="0" aria-label="{escape(title)}"><math display="block">{formula}</math></div>
<p>{escape(explanation)}</p><details class="symbols" open><summary>Symbols</summary><p>{escape(symbols)}</p></details>
</article>""")
        extras = {
            "fstats-peter2016": self.previous + "#equations",
            "iasi2021": self.previous + "research/THEORY.md",
        }
        more = f'<p>{link("Extended derivation record", extras[self.slug])}</p>' if self.slug in extras else ""
        return f'<h2>Equations</h2><nav class="section-links" aria-label="Equation index">{" ".join(toc)}</nav>{"".join(cards)}{more}'

    def figure_image(self, figure, published):
        key = figure["id"]
        original = f"assets/original/{key}.png"
        replica = f"assets/replicate/{key}.png"
        if self.slug == "fstats-peter2016":
            original, replica = f"materials/figures/{key}.png", figure["replica"]
        path = figure.get("originalImage", original) if published else figure.get("replicaImage", replica)
        if (self.directory / path).is_file():
            uri = self.asset(path)
            with Image.open(self.directory / path) as image:
                width, height = image.size
            label = ("Published" if published else "Saved comparison for") + f" Figure {key}"
            return f'<a href="{escape(uri)}"><img loading="lazy" src="{escape(uri)}" width="{width}" height="{height}" alt="{escape(label)}"></a>'
        return '<p>Comparison unavailable. See the analysis record for the missing inputs.</p>'

    def figure_index(self):
        return "<h2>Figures</h2>" + list_items(
            link(f'{key} · {figure["title"]}', "#" + key)
            for key, figure in self.figures.items()
        )

    def figure_view(self, figure):
        key = figure["id"]
        related = [link(title, "#claim-" + claim) for claim, title, *_, figs, _ in self.claims.values() if key in figs]
        links = [link("Published source", self.asset(figure["original"])), link("Analysis record", self.asset(self.study["record"]))]
        if figure.get("file"):
            links.append(link("Saved output", self.asset(figure["file"])))
        for resource in figure.get("resources", []):
            path = resource.get("path") or resource["href"]
            if path and (path.startswith(("#", "https://", "http://")) or (self.directory / urlsplit(path).path).is_file()):
                rendered = link(resource["label"], self.asset(path))
                if rendered not in links:
                    links.append(rendered)
        script = figure.get("script")
        if script and (self.directory / "research" / script).is_file():
            links.append(link("Analysis code", self.asset("research/" + script)))
        if self.slug == "peter2019":
            links.append(link("Render code", self.asset("research/feems-rerun/render.py")))
        if self.slug == "fstats-peter2016" and key == "5":
            links.append(link("Saved Figure 5B data", self.asset("materials/results/figure5b.csv")))
            links.append(link("Simulation code", self.asset("materials/reproduce.py")))
        command = ("python render.py" if self.slug == "peter2019" else figure.get("command"))
        if self.slug == "fstats-peter2016":
            command = ("python replication/audit.py" if key == "5" else
                       "python replication/render_schematics.py --out rendered-figures")
        tool = {
            "peter2010": True,
            "fstats-peter2016": key == "5",
            "peter2019": key in ("1", "S5", "S6"),
            "iasi2021": figure.get("plot"),
        }[self.slug]
        interactive = ""
        if tool:
            interactive = f"""<details class="interactive" data-plot="{key}"><summary>Explore saved results</summary>
<p data-plot-description>Interactive comparison using the archived analysis inputs and outputs.</p>
<div class="plot-controls"></div><div class="chart" aria-label="Figure {key} interactive comparison"></div></details>"""
        return f"""<article id="figure-{key}" data-figure="{key}" hidden>
<div class="study-links">{link("All figures", "#figures")} <span class="return-claim" hidden></span></div>
<h2>Figure {key} · {escape(figure["title"])}</h2>
<p class="status">{escape(figure["kind"])}</p>
<div class="comparison">
<figure><figcaption>Published artwork</figcaption>{self.figure_image(figure, True)}</figure>
<figure><figcaption>Saved comparison</figcaption>{self.figure_image(figure, False)}</figure>
</div>
{interactive}
<section class="ruled" id="figure-methods-{key}" tabindex="-1">
<h3>How it was made</h3>
<p class="return-claim" hidden></p>
<h4>Published setup</h4><p>{escape(figure.get("publishedMethod", figure["summary"]))}</p>
<h4>Archived analysis</h4><p>{escape(figure.get("method", figure["summary"]))}</p>
<h4>Agreement and limits</h4><p>{escape(figure["note"])}</p>
{"<pre><code>" + escape(command) + "</code></pre>" if command else ""}
{list_items(links)}</section>
<section class="ruled"><h3>Linked claims</h3>{list_items(related)}</section>
</article>"""

    def tables(self):
        sections = []
        for title, description, path in TABLES[self.slug]:
            with (self.directory / path).open(newline="", encoding="utf-8-sig") as file:
                heading, *rows = csv.reader(file)
            table_head = "".join(f'<th scope="col">{escape(name.replace("_", " "))}</th>' for name in heading)
            def cell(value):
                try:
                    return escape(f"{float(value):.6g}") if "." in value or "e" in value.lower() else escape(value)
                except ValueError:
                    return escape(value)
            table_rows = "".join("<tr>" + "".join(f"<td>{cell(v)}</td>" for v in row) + "</tr>" for row in rows)
            sections.append(f"""<section class="ruled"><h3>{escape(title)}</h3><p>{escape(description)}</p>
<p>{link("Download full CSV", self.asset(path))}</p>
<div class="table-wrap" tabindex="0" aria-label="{escape(title)}"><table><thead><tr>{table_head}</tr></thead>
<tbody>{table_rows}</tbody></table></div></section>""")
        return '<h2>Tables</h2><p>Values are rounded for display. The CSVs retain their stored precision.</p>' + "".join(sections)

    def background(self):
        references = []
        for item in self.source["references"]:
            citation = escape(item["citation"])
            if item.get("url"):
                citation += " " + link(item.get("link_type") or "Source", self.asset(item["url"]))
            references.append(f'<li id="background/references/{escape(item["id"])}" tabindex="-1">{citation}</li>')
        bibliography = "<h3>Article bibliography</h3><ol>" + "".join(references) + "</ol>" if references else ""
        return ("<h2>Background &amp; references</h2>" + self.references(self.study["background"] + self.study["followup"]) +
                f'<p>{link("Full article bibliography (PDF)", self.pdf)}</p>' + bibliography)

    def build_view(self):
        links = [
            link("Published article", self.doi_url), link("Local paper (PDF)", self.pdf),
            link("Supporting material", self.asset(self.study["supplement"])),
            link("Analysis record and commands", self.asset(self.study["record"])),
            link("Download analysis workflow (ZIP)", self.asset("workflow.zip"), " download"),
        ]
        if self.study.get("extra"):
            links.insert(-1, link("Additional workflow notes", self.asset(self.study["extra"])))
        return f"""<h2>How this was built</h2>
<p>{escape(self.study["provenance"])}</p>
<p>Codex prepared the new claim records, evidence links, derivation guide and reader. The browser presents published artwork beside the saved analysis. Where an interactive chart is available it starts at the archived settings. Controls marked for exploration evaluate other settings.</p>
<p>This is a new static reader dated November 29, 2026. It uses the published materials, existing transcriptions, saved outputs and their associated plotting assets. The original workflows were run for the earlier companion. This reader build did not execute fresh simulations or fits.</p>
<p>The static app and its original analysis assets are served from adjacent Hugo directories. For local file viewing, keep the same directory layout.</p>
{list_items(links)}"""

    def render(self, header):
        views = {
            "overview": self.overview(), "paper": self.paper(), "outline": self.claim_outline(),
            "equations": self.equation_view(),
            "figures": '<div id="figure-index">' + self.figure_index() + "</div>" +
                       "".join(self.figure_view(figure) for figure in self.figures.values()),
            "tables": self.tables(),
            "background": self.background(),
            "build": self.build_view(),
        }
        body = "".join(
            f'<div class="view" data-view="{name}"{" hidden" if name != "overview" else ""}>{content}</div>'
            for name, content in views.items()
        )
        nav = "".join(link(label, "#" + name, ' data-view-link')
                      for name, label in TABS.items())
        title = escape(self.study["title"])
        return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>{title} · Peter Lab</title>
<link rel="stylesheet" href="../../preview.css"><link rel="stylesheet" href="../reader-rerun/reader.css">
<script defer src="../reader-rerun/reader.js"></script>
<script defer src="https://embed.altmetric.com/assets/embed.js"></script>
</head><body data-study="{self.slug}"><a class="skip" href="#main">Skip to content</a>
{header}
<main id="main" class="shell" tabindex="-1">
<header class="study-header">
<p class="citation">{escape(self.study["citation"])}</p><h1>{title}</h1>
<div class="study-links">{link("Published paper", self.doi_url)} {link("Earlier companion", self.previous + "index.html")}</div>
</header>
<nav class="reader-nav" aria-label="Study navigation">{nav}</nav>
{body}</main>
<footer class="site-footer"><div class="shell footer-inner">Peter Lab · UCLA {link("Annotated Papers", "../")}</div></footer>
</body></html>"""


def read_numbers(source):
    return [{name: float(value) for name, value in row.items()} for row in csv.DictReader(source)]


def main():
    # Use the actual Hugo header so menu order and entries track the preview.
    home = Path(sys.argv[1]).read_text(encoding="utf-8")
    header = re.search(r'<header class="site-header">.*?</header>', home, re.S)[0]
    header = re.sub(r'href="/([^"]*)"', r'href="../../\1"', header)
    header = re.sub(r' aria-current="page"', "", header)
    for slug, study in STUDIES.items():
        reader = Reader(slug, study)
        directory = STATIC / f"{slug}-rerun"
        directory.mkdir(exist_ok=True)
        (directory / "index.html").write_text(reader.render(header), encoding="utf-8")
        if slug == "fstats-peter2016":
            with (reader.directory / "materials/results/figure5b.csv").open(newline="") as source:
                data = {"b": read_numbers(source)}
            for name in ("a-errors", "a-clean", "c-single", "c-pooled"):
                with (reader.directory / f"materials/results/figure5{name}.csv").open(newline="") as source:
                    data[name] = read_numbers(source)
            (directory / "figure5-data.js").write_text(
                "window.rerunFigure5 = " + json.dumps(data, allow_nan=False) + ";\n", encoding="utf-8"
            )


if __name__ == "__main__":
    main()
