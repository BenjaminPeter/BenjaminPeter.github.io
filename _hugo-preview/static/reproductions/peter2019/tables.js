(() => {
  const table = (caption, columns, rows) => ({caption, columns, rows});
  const csv = (label, path) => ({label, path});
  const data = window.PAPER_TABLES;
  const format = (value, places) => value ? Number(value).toFixed(places) : "—";

  const pages = [
    {
      id: "T1", title: "Table S1 · Source studies and data availability",
      text: "The 27 published study rows, with the number of individuals in public AEA and the verified availability of the source data.",
      notes: "The published rows sum to 6,030 individuals. The article describes a merged set of 6,066. Study-level location counts can include repeated locations across studies.",
      grids: [table("Published counts and source-data availability",
        ["Study", "Code", "Published individuals", "Published locations", "Individuals in public AEA", "Availability", "Evidence", "Source"],
        data.studies.map(row => [row.study, row.abbreviation, row.individuals, row.locations,
          row.public_aea_individuals, row.status, row.evidence,
          {label: row.source_label, url: row.source_url}]))],
      links: [csv("Published Table S1 (PDF)", "sources/supplement.pdf#page=2"),
        csv("Availability and evidence (CSV)", "data/studies-access.csv"),
        csv("Verified download inventory (CSV)", "data/verified-downloads.csv"),
        csv("Matched Estonian Biocentre IDs (CSV)", "data/ebc-id-matches.csv"),
        csv("Data-access audit", "data-access.md"), csv("Audit source code", "analysis/audit_study_access.py"), {label: "Claim · source-specific retrieval", href: "#claim-source-access"}]
    },
    {
      id: "T2", title: "Table S2 · Panel settings and differentiation",
      text: "Published EEMS panel settings and later FEEMS results for the public subsets.",
      notes: "The reported log Bayes factors are transcribed from the supplement. The released comparison script alone does not establish a marginal-likelihood ratio. The torus conversion from the rounded adjacent-deme FST agrees in four of seven panels.",
      grids: [
        table("Published panel settings and model summaries",
          ["Panel", "Individuals", "Locations", "SNPs", "Demes", "Grid spacing (km)", "FST",
           "Modeled adjacent FST (%)", "Modeled ~500 km FST (%)", "Reported log Bayes factor"],
          data.panels.map(row => [row.panel, row.individuals, row.locations, row.snps, row.demes,
            row.resolution_km, row.Fst, row.model_adjacent_percent, row.model_500km_percent, row.reported_log_BF])),
        table("Later FEEMS reanalysis on public genotypes",
          ["Panel", "Individuals", "Locations", "SNPs", "Graph nodes", "Median edge (km)", "Weir–Cockerham FST",
           "Spatial FEEMS R²", "Constant-edge FEEMS R²"],
          data.feems.map(row => [row.name, row.individuals, row.distinct_coordinates, row.snps, row.nodes,
            format(row.median_edge_km, 1), format(row.WC_FST, 4),
            format(data.fit[row.name]?.FEEMS, 3), format(data.fit[row.name]?.constant_FEEMS, 3)]))
      ],
      links: [csv("Published Table S2 (PDF)", "sources/supplement.pdf#page=3"),
        csv("Published panel settings (CSV)", "data/panels.csv"),
        csv("Public panel summaries (CSV)", "feems-rerun/results/summaries/panel-summary.csv"),
        csv("Pairwise fit R² (CSV)", "feems-rerun/results/summaries/fit-r2.csv"),
        csv("Torus conversion check (CSV)", "outputs/table2-torus.csv"),
        csv("Torus conversion plot", "outputs/table2-torus.png"),
        csv("Torus calculation source", "analysis/check_table2.R"),
        {label: "Claim · relative rates and differentiation", href: "#claim-fst"}]
    },
    {
      id: "data", title: "Figure data",
      text: "Data and reproducibility notes for each of the later analyses.",
      grids: [table("Reproduced figure datasets", ["Figure", "Methods and sources", "Data file"],
        window.ATLAS.map(figure => ["Figure " + figure.id,
          {label: figure.title, figure: figure.id, view: "methods"},
          {label: "CSV", href: figure.replica}]))],
      links: [{label: "FEEMS workflow and results", href: "research/feems-rerun/README.md"}]
    }
  ];
  const element = (tag, text) => {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    return node;
  };

  function grid({caption, columns, rows}, evidenceLink) {
    const frame = element("div");
    frame.className = "table-scroll";
    frame.tabIndex = 0;
    frame.setAttribute("role", "region");
    frame.setAttribute("aria-label", caption);
    const table = element("table");
    table.prepend(element("caption", caption));
    const header = table.createTHead().insertRow();
    for (const label of columns) {
      const cell = element("th", label);
      cell.scope = "col";
      header.append(cell);
    }
    const body = table.createTBody();
    for (const values of rows) {
      const row = body.insertRow();
      const rowHeader = element("th", values[0]);
      rowHeader.scope = "row";
      row.append(rowHeader);
      for (const value of values.slice(1)) row.insertCell().append(
        value && typeof value === "object" ? evidenceLink(value) : value || "");
    }
    frame.append(table);
    return frame;
  }

  window.mountPaperTables = (container, nav, evidenceLink) => {
    const links = pages.map(page => {
      const link = evidenceLink({label: page.title, href: "#tables/" + page.id});
      link.className = "topic-link";
      return link;
    });
    nav.append(...links);
    return id => {
      const page = pages.find(page => page.id === id) || pages[0];
      for (const link of links) {
        if (link.hash === "#tables/" + page.id) link.setAttribute("aria-current", "page");
        else link.removeAttribute("aria-current");
      }
      const sources = element("div");
      sources.className = "evidence-links";
      sources.append(...page.links.map(evidenceLink));
      container.replaceChildren(element("h3", page.title), element("p", page.text),
        ...page.grids.map(description => grid(description, evidenceLink)));
      if (page.notes) container.append(element("p", page.notes));
      if (page.links.length) container.append(sources);
    };
  };
})();
