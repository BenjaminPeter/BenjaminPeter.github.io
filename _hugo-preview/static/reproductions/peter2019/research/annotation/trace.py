"""Source-linked annotations for Peter, Petkova and Novembre."""
from urllib.parse import parse_qs

ARTICLE = "research/sources/article.pdf"
SUPPLEMENT = "research/sources/supplement.pdf"
DOI = "https://doi.org/10.1093/molbev/msz280"
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
WORKFLOW = "https://github.com/NovembreLab/eems-around-the-world/tree/c1443ef034f447cc41e1ff90c3b067e04d6f8fa0"
MERGE = "https://github.com/NovembreLab/eems-merge/tree/584b6a79c04bffe49d70eb9d05ad689853a78070"
SHASTRY = "https://doi.org/10.1371/journal.pgen.1011612"
FEEMS = "research/feems-rerun/README.md"
EEMS = "https://doi.org/10.1038/ng.3464"
AUDIT = "research/data-access.md"


def link(label, href):
    return {"label": label, "href": href}


def text(node):
    return " ".join("".join(node.itertext()).split())


def build_trace(article, notes, metadata):
    methods = {}
    evidence = {}
    assumptions = {}

    def method(key, title, steps, *sources):
        methods[key] = dict(title=title, steps=steps, sources=list(sources))

    def item(key, method_key, title, observation, *sources, figures=(), later=False):
        evidence[key] = dict(
            origin="Later FEEMS reanalysis" if later else "Published work",
            title=title, observation=observation, method=method_key,
            sources=[*sources, *(dict(link(f"Figure {f}", f"#{f}"), figure=f,
                                             image=metadata[f]["replica" if later else "original"]["image"])
                                 for f in figures)])

    def premise(key, status, title, why, source):
        assumptions[key] = dict(status=status, title=title, why=why, source=source)

    paper = link("Published article (PDF)", ARTICLE)
    supplement = link("Published supplement (PDF)", SUPPLEMENT)
    methods_link = link("Materials and Methods (PDF)", ARTICLE + "#page=5")
    rerun = link("FEEMS workflow and results", FEEMS)
    method("literature", "Interpret the maps alongside earlier research",
           ["Compare the fitted spatial features with prior analyses of human diversity and population history.",
            "Use the correspondence to motivate explanations that can be evaluated with independent evidence."], paper)
    method("eems", "Estimate effective migration on a triangular grid",
           ["Assign samples to the nearest grid demes within the panel boundary.",
            "Fit local migration and diversity to observed genetic dissimilarities using MCMC.",
            "Plot posterior mean rates and mark connected stretches of low effective migration supported by more than 95% of posterior draws."],
           methods_link, link("EEMS method", EEMS), link("Published analysis workflow", WORKFLOW))
    method("input", "Harmonize and subset the genotype data",
           ["Harmonize study-level SNP genotypes in PLINK and merge by compatible variants.",
            "Combine reported locations, provenance and language information, and apply panel-specific filters and exclusions."],
           methods_link, link("Published merge workflow", MERGE))
    method("fit", "Compare model fit on observed genetic dissimilarities",
           ["Predict genetic dissimilarities from the fitted EEMS surface.",
            "Construct alternative distances using PCA and summarize each fit across distance bins.",
            "Compare variable-rate and constant-rate EEMS using the published model comparison."],
           methods_link, supplement)
    method("feems", "Fit FEEMS and compare distances on shared deme pairs",
           ["Use Vivaswat Shastry and colleagues’ public AEA genotypes and form regional subsets.",
            "Fit spatial and constant-edge FEEMS, allowing diversity to vary in both models.",
            "Compare predictions and PCA at the same deme pairs used to fit the surfaces."], rerun)
    method("sensitivity", "Refit under alternative sampling and marker settings",
           ["Vary the migration penalty, apply the Africa exclusions, or match public AEA individuals to Human Origins ascertainment panels.",
            "Compare the resulting edge weights and fit diagnostics under the corresponding settings."], rerun)
    method("audit", "Audit the availability of the source studies",
           ["Look for the original study releases and public AEA contributions for every study in Table S1.",
            "Check individual IDs where releases and archived rosters permit a direct match."],
           link("Data availability audit", AUDIT), link("Availability and evidence (CSV)", "research/data/studies-access.csv"))

    item("ibd", "literature", "Earlier measurements of isolation by distance",
         "Earlier worldwide and regional studies documented a relationship between geography and human genetic variation.",
         link("Ramachandran et al. (2005)", "https://doi.org/10.1073/pnas.0507611102"),
         link("Novembre et al. (2008)", "https://doi.org/10.1038/nature07331"))
    item("eems", "eems", "Relative effective migration in the Afro-Eurasian map",
         "The map summarizes departures from a uniform relationship between geographic and genetic distance.", figures=["1"])
    item("inventory", "input", "Study inventory and panel definitions",
         "Supplementary Table S1 enumerates 27 source studies. The paper describes a merged set of 6,066 individuals from 419 locations, with analysis panel-specific membership.",
         link("Published study inventory and data availability", "#tables/T1"))
    item("fit", "fit", "The published uniform-migration comparison",
         "Supplementary Table S2 reports positive log Bayes factors in all seven panels and panel-level FST values of 0.010 to 0.071.",
         link("Panel specification and published model comparison", "#tables/T2"))
    item("troughs", "eems", "Trough placement and uncertainty",
         "The supplement isolates connected low-migration features and maps posterior variance. Both depend on the fitted EEMS model and grid.",
         figures=["S2", "S3", "S4"])
    item("aea", "eems", "The broad Afro-Eurasian landscape",
         "The published panel spans 4,697 samples at 370 locations and shows low effective migration across several major geographic divides.", figures=["1", "S2"])
    item("regional", "eems", "Regional effective migration surfaces",
         "Regional grids show additional features across Western and Eastern Eurasia, Africa and Southeast Asia, with finer views of southern Africa.",
         figures=["2", "S3"])
    item("language", "input", "Language assignments and differences by group",
         "The paper combined geographic and linguistic metadata. Its supplementary comparisons show how genetic distances relate to the language categories considered.",
         figures=["S7"])
    item("fit-distance", "fit", "Observed versus fitted dissimilarity",
         "The published figures compare EEMS and PCA fit and show how the residuals vary over observed genetic distances.", figures=["1", "2", "S5", "S6"])
    item("residuals", "fit", "Fitted dissimilarity residuals by population",
         "Population-level residual summaries help identify where the fitted local migration surface leaves systematic differences.", figures=["S8"])
    item("africa-exclusions", "eems", "Africa sensitivity to sample exclusions",
         "The supplementary Africa analysis shows how the surface responds when populations that are difficult to model are removed.", figures=["S9"])
    item("steppe", "literature", "Ancient DNA evidence of steppe movements",
         "Ancient DNA studies infer widespread prehistoric movement from the steppe. The modern-sample EEMS map suggests where such history might leave a signature.",
         link("Haak et al. (2015)", "https://doi.org/10.1038/nature14317"),
         link("Allentoft et al. (2015)", "https://doi.org/10.1038/nature14507"))
    item("workflow", "input", "Published processing and plotting workflows",
         "The article describes the source-level preprocessing, merged master data, analysis subsets and visualizations.",
         link("Merge workflow", MERGE), link("Analysis and figures", WORKFLOW), methods_link)
    item("ascertainment", "eems", "Alternative Human Origins ascertainment panels",
         "The supplement compares maps across marker ascertainment panels to assess how much the broad structure depends on marker selection.",
         figures=["S1"])
    item("later-fit", "feems", "Spatial FEEMS, constant-edge FEEMS and PCA",
         "In the public 4,070-person AEA panel, in-sample R² across 36,585 matched deme pairs was 0.913 for spatial FEEMS, 0.779 for constant-edge FEEMS and 0.384 for 10-PC distances.",
         link("Match-pair fit results (CSV)", "research/feems-rerun/results/summaries/fit-r2.csv"),
         figures=["S5", "S6"], later=True)
    item("later-regions", "feems", "Regional FEEMS maps with public samples",
         "The rerun estimates surfaces for the available regional subsets. Coverage differs particularly in Southeast Asia, with 219 public individuals versus 1,054 in the published panel.",
         link("Panel comparison", "#tables/T2"), figures=["2", "S3"], later=True)
    item("later-smoothing", "sensitivity", "FEEMS sensitivity to the migration penalty",
         "Fits with migration penalties of 0.3, 3 and 30 show how regularization affects the surface. These comparisons use point estimates from penalized fits and measure sensitivity to a chosen tuning parameter.",
         figures=["S2", "S3", "S4"], later=True)
    item("later-exclusions", "sensitivity", "FEEMS on the Africa exclusion subset",
         "Restricting 802 public Africa individuals to 623 removes 16 Hadza, 22 Sandawe and other documented groups, altering sampling as well as the fitted surface.", figures=["S9"], later=True)
    item("later-fst", "feems", "Differentiation with the public AEA data",
         "Public AEA gives a Weir–Cockerham FST of 0.0730 compared with the published 0.071. Regional comparisons differ as the underlying sample composition changes.",
         link("Published and later differentiation estimates", "#tables/T2"), later=True)
    item("later-ascertainment", "sensitivity", "FEEMS comparisons on matched ascertainment panels",
         "The rerun used 1,287 public AEA individuals matched to available Human Origins genotypes and compared surfaces across ascertainment sets.",
         figures=["S1"], later=True)
    item("later-access", "audit", "Availability and provenance of the study inputs",
         "The audit records all 27 publications, 21 represented in public AEA, and the original releases downloaded or identified.",
         link("Study-level availability", "#tables/T1"), later=True)

    premise("location", "Sampling assumption", "Locations represent the origins relevant to the fitted distances",
            "We use sample coordinates to model spatial structure. Approximate origins, differing inclusion criteria and sparse sampling can affect a local feature.", methods_link)
    premise("effective", "Interpretive assumption", "Local effective rates summarize spatial dissimilarity",
            "We interpret the fitted rates relative to the rest of the panel. Current gene flow and past events require additional evidence.", link("EEMS method", EEMS))
    premise("grid", "Modeling choice", "The chosen grid represents the spatial scale of the question",
            "We use grid spacing and boundaries to define local connectivity. Finer grids can resolve additional structure and change where uncertainty concentrates.", methods_link)
    premise("association", "Interpretive assumption", "Spatial correspondence suggests a hypothesis",
            "We compare troughs and corridors with geography, language and historical evidence. A causal explanation requires separate tests.", paper)
    premise("merge", "Data assumption", "Genotype harmonization yields comparable marker sets",
            "We harmonize genotypes across studies and use ascertainment checks to assess the effect of the marker set on the maps.", methods_link)
    premise("fit", "Comparison design", "Distances are compared within a specified panel",
            "We use observed distances to assess how well each representation fits the sampled data. A held-out predictive assessment would pose a different question.", methods_link)

    def claim(row, source):
        cid, title, kind, statement, motivation, keys, premises, *gap = row
        figures = {}
        citations = []
        for key in keys:
            entry = evidence[key]
            role = "Later check" if entry["origin"].startswith("Later") else "Published evidence"
            citations.append(dict(id=key, role=role, reason=entry["observation"]))
            for item_source in entry["sources"]:
                if "figure" in item_source:
                    roles = figures.setdefault(item_source["figure"], [])
                    if role not in roles:
                        roles.append(role)
        result = dict(id=cid, title=title, kind=kind, text=statement, motivation=motivation,
                      source=source, evidence=citations, assumptions=premises, figures=figures)
        if gap:
            result["gap"] = gap[0]
        return result

    outline, original = [], []

    def start(section, title):
        for dest in (outline, original):
            dest.append(dict(id=section, title=title, groups=[]))

    def group(title, rows, original_title=""):
        claims, passages = [], []
        for idx, (paragraph, records, page, label) in enumerate(rows, 1):
            linked = [claim(record, link(label, ARTICLE + f"#page={page}")) for record in records]
            claims.extend(item for item in linked if item["id"] not in {c["id"] for c in claims})
            passages.append(dict(id=f"{original[-1]['id']}-{len(original[-1]['groups'])+1}-{idx}",
                                 text=text(paragraph), claims=[item["id"] for item in linked]))
        original[-1]["groups"].append(dict(title=original_title, passages=passages))
        outline[-1]["groups"].append(dict(title=title, claims=claims))

    start("abstract", "Abstract")
    group("Research question", [(article.find("./front/article-meta/abstract/p"), notes["abstract"], 1, "Abstract (PDF)")])
    start("article-body", "Main text")
    paragraphs = article.findall("./body/p")
    for title, indices in [("Background and approach", range(3)), ("Results", range(3, 7)),
                           ("Interpretation and limitations", range(7, 13))]:
        group(title, [(paragraphs[i], notes["body"][i], (1, 1, 1, 1, 2, 3, 4, 4, 4, 4, 5, 5, 5)[i],
                       "Main text (PDF)") for i in indices])
    start("methods", "Materials and Methods")
    root = article.find('./body/sec[@id="sec1"]')
    for sec in root.findall("sec"):
        key = sec.get("id")
        title = sec.findtext("title")
        page = 5 if key in ["sec2", "sec3"] else 6 if key == "sec13" else 7
        current = notes[key]
        prose = [(paragraph, [current[0]], page, f"{title} (PDF)") for paragraph in sec.findall("p")]
        if prose:
            group(title, prose, title)
        for subsection in sec.findall("sec"):
            sub_id = subsection.get("id")
            sub_title = subsection.findtext("title")
            if sub_id == "sec17":
                records = [current[1], current[2], current[1]]
            else:
                records = [current[-1]] * len(subsection.findall("p"))
            subsection_page = 6 if sub_id in {f"sec{i}" for i in range(7, 13)} else page
            group(title if sub_id == "sec4" else sub_title,
                  [(paragraph, [record], subsection_page, f"{sub_title} (PDF)")
                              for paragraph, record in zip(subsection.findall("p"), records, strict=True)],
                  sub_title)
    # Every source passage may repeat an annotation; the searchable outline lists it once.
    seen = set()
    for section in outline:
        for group_entry in section["groups"]:
            group_entry["claims"] = [item for item in group_entry["claims"]
                                      if item["id"] not in seen and not seen.add(item["id"])]
        section["groups"] = [entry for entry in section["groups"] if entry["claims"]]

    related = [
        ("landscapes", "isolation", "Starts from", "Motivates", "Isolation by distance provides the baseline for reading the maps."),
        ("isolation", "effective", "Modeled by", "Uses", "Local effective migration represents changes in the baseline relationship."),
        ("cohort", "merge", "Built by", "Defines", "Genotype harmonization enables the pooled analysis."),
        ("source-access", "merge", "Supplies inputs", "Uses inputs from", "Source-level retrieval and filtering determine what enters the merge."),
        ("metadata", "sampling", "Explains", "Depends on", "Metadata and exclusions affect which origins inform the fit."),
        ("effective", "heterogeneity", "Tested by", "Interprets", "The uniform model supplies a baseline for the heterogeneous maps."),
        ("heterogeneity", "barriers", "Interpreted by", "Uses", "The supported troughs are compared with topographic features."),
        ("barriers", "regions", "Refined by", "Refines", "Regional grids reveal additional structure at finer scales."),
        ("regions", "africa", "Includes", "Is an example of", "The African panels show how regional and local fits provide complementary views."),
        ("africa", "culture", "Informs", "Interprets", "The Sahara and language comparisons help put the African surface in context."),
        ("grid", "sampling", "Affects", "Depends on", "The grid and sampling jointly affect which features appear and where."),
        ("grid", "madagascar", "Explains", "Illustrates", "A finer grid changes how the local model accommodates Madagascar."),
        ("pca", "fit-method", "Evaluated by", "Evaluates", "The dissimilarity comparisons quantify fit alongside the visual comparison."),
        ("pipeline", "grid", "Uses", "Implements part of", "The visualization pipeline defines grids and panel boundaries."),
        ("pipeline", "ascertainment", "Supports", "Uses", "Sensitivity runs reuse the analysis steps with alternative marker sets."),
        ("fst", "heterogeneity", "Puts in context", "Contextualized by", "Prominent relative rates can coexist with low panel-wide differentiation."),
        ("culture", "history", "Motivates", "Extends", "Spatial patterns suggest historical explanations that can be studied with ancient DNA."),
        ("history", "continuum", "Supports future work", "Builds on", "Modern genetic landscapes give temporal models specific features to explain."),
    ]
    return dict(title="Genetic Landscapes Reveal How Human Genetic Diversity Aligns with Geography",
                authors="Benjamin M. Peter, Desislava Petkova and John Novembre",
                publication="Molecular Biology and Evolution · Online 2019 · April 2020 issue",
                source=paper, doi=link("DOI: 10.1093/molbev/msz280", DOI),
                bibliography=link("Published references", "#background/references"),
                sections=outline, evidence=evidence, methods=methods, assumptions=assumptions,
                claimLinks=[dict(zip(("from", "to", "forward", "reverse", "explanation"), record))
                            for record in related]), original


def bibliography(article):
    references = []
    for ref in article.findall(".//ref"):
        links = {item.get("ext-link-type"): item.get("{http://www.w3.org/1999/xlink}href")
                 for item in ref.findall(".//ext-link")}
        meta = parse_qs(links.get("google-scholar", ""))
        citation = text(ref.find(".//named-content"))
        if links.get("doi"):
            url, kind = "https://doi.org/" + links["doi"], "DOI"
        elif links.get("pmid"):
            url, kind = "https://pubmed.ncbi.nlm.nih.gov/" + links["pmid"] + "/", "PubMed"
        else:
            url, kind = "https://pmc.ncbi.nlm.nih.gov/articles/PMC7086171/#" + ref.get("id"), "Published reference"
        references.append(dict(id=ref.get("id"), authors=meta.get("author", [citation.split("..")[0]])[0],
                               year=meta.get("publication_year", [""])[0], citation=citation, url=url, link_type=kind))
    return references
