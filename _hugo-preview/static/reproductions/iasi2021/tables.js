(() => {
  const pages = window.PAPER_TABLES;

  function element(tag, text) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function grid({caption, columns, rows}) {
    const frame = element("div");
    frame.className = "table-scroll";
    frame.tabIndex = 0;
    frame.setAttribute("role", "region");
    frame.setAttribute("aria-label", caption);
    const table = element("table");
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
      for (const value of values.slice(1)) row.insertCell().append(value);
    }
    table.prepend(element("caption", caption));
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

    function dataIndex() {
      const rows = window.ATLAS.filter(figure => figure.file).map(figure => [
        "Figure " + figure.id,
        evidenceLink({label: figure.title, figure: figure.id, view: "methods"}),
        evidenceLink({label: figure.file.endsWith(".csv") ? "CSV" : "NPZ",
          path: figure.file.slice("research/".length)})
      ]);
      return {caption: "Reproduced figure datasets", columns: ["Figure", "Methods and sources", "Data file"], rows};
    }

    return id => {
      const page = pages.find(page => page.id === id) || pages[0];
      for (const link of links) {
        if (link.hash === "#tables/" + page.id) link.setAttribute("aria-current", "page");
        else link.removeAttribute("aria-current");
      }
      const heading = element("h3", page.title);
      const intro = element("p", page.text);
      const sources = element("div");
      sources.className = "evidence-links";
      sources.append(...page.links.map(evidenceLink));
      const tables = page.grids || [dataIndex()];
      container.replaceChildren(heading, intro, ...tables.map(grid));
      if (page.notes) container.append(element("p", page.notes));
      if (page.links.length) container.append(sources);
    };
  };
})();
