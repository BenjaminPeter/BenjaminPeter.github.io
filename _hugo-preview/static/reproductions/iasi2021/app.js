(() => {
  const $ = id => document.getElementById(id);
  const figures = window.ATLAS;
  const overview = window.PAPER_OVERVIEW;
  const claims = window.paper.sections.flatMap(({groups}) =>
    groups.flatMap(({claims}) => claims));
  // Keep links from the earlier two-page reader working.
  const legacyFigure = location.hash;
  const legacyClaim = new URLSearchParams(location.search).get("claim");
  const paperFile = "research/article.pdf";
  const sections = [...document.querySelectorAll(".section")];
  const viewButtons = [[$("side"), false], [$("stack"), true]];
  let current = 0;
  let section = "compare";
  let originClaim;
  let activeWorkspace;
  const claimPositions = new Map();
  let previousPlot = "";
  const attention = $("paper-attention");

  if (location.protocol !== "file:" && /\/reproductions\/[^/]+\/(?:index\.html)?$/.test(location.pathname)) {
    const labRoot = new URL("../../", location.href);
    for (const link of document.querySelectorAll("[data-lab-page]")) {
      link.href = new URL(link.dataset.labPage, labRoot);
      link.hidden = false;
    }
  }

  function link(label, href) {
    const anchor = document.createElement("a");
    anchor.textContent = label;
    anchor.href = href;
    anchor.target = "_blank";
    anchor.rel = "noopener";
    return anchor;
  }

  function renderIndex() {
    const query = $("figure-search").value.trim().toLowerCase();
    const matching = figures.filter(figure => [figure.id, "figure " + figure.id, figure.title, figure.kind]
      .some(value => value.toLowerCase().includes(query)));
    const nav = $("figure-index");
    nav.replaceChildren();
    for (const [isSupplement, name] of [[false,"Main figures"],[true,"Supplementary figures"]]) {
      const group = matching.filter(figure => figure.id.startsWith("S") === isSupplement);
      if (!group.length) continue;
      const heading = document.createElement("h3");
      heading.className = "nav-group";
      heading.textContent = name;
      nav.append(heading);
      group.forEach(figure => {
        const button = document.createElement("button");
        button.className = "nav-button";
        button.dataset.id = figure.id;
        button.setAttribute("aria-current", String(figure === figures[current]));
        const number = document.createElement("span");
        number.className = "key";
        number.textContent = figure.id;
        button.append(number, document.createTextNode(figure.title));
        button.addEventListener("click", () => select(figure.id, true));
        nav.append(button);
      });
    }
    if (!matching.length) nav.append("No matching figures.");
  }

  function renderMethod(figure) {
    $("published-method").textContent = figure.publishedMethod;
    $("method-text").textContent = figure.method;
    $("command").textContent = figure.command || "";
    $("rerun-instructions").hidden = !figure.command;
    $("resources").replaceChildren(
      link("Published figure PDF", figure.original),
      link("Replication record", "research/REPLICATION.md"),
    );
    if (figure.replica) $("resources").append(link("Comparison PDF", figure.replica));
    if (figure.file) $("resources").append(link("Plot data (CSV)", figure.file));
    $("source-title").hidden = !figure.script;
    $("source-sections").replaceChildren();
    if (figure.script) {
      const listing = $("source-sections");
      listing.append(link(figure.script, "research/" + figure.script));
      for (const {name, line, text} of figure.code) {
        const details = document.createElement("details");
        const label = document.createElement("summary");
        label.textContent = `${name} · ${figure.script} line ${line}`;
        const pre = document.createElement("pre");
        const code = document.createElement("code");
        code.textContent = text;
        pre.append(code);
        details.append(label, pre);
        listing.append(details);
      }
    }
  }

  function renderFigureClaims(figureId) {
    const back = $("return-to-claim");
    back.hidden = !originClaim;
    back.replaceChildren();
    if (originClaim) {
      const returnLink = evidenceLink({
        label: "Return to claim · " + originClaim.title,
        href: "#claim-" + originClaim.id,
      });
      returnLink.addEventListener("click", event => {
        if (!plainClick(event)) return;
        event.preventDefault();
        history.pushState(claimPositions.get(originClaim.id) || {}, "", returnLink.hash);
        route(true);
      });
      back.append(returnLink);
    }
    const links = $("figure-claims");
    const related = claims.filter(claim => Object.hasOwn(claim.figures, figureId));
    links.hidden = !related.length;
    $("figure-claims-heading").textContent = `Linked claims (${related.length})`;
    $("figure-claims-list").replaceChildren(...related.map(claim => {
      const item = document.createElement("li");
      item.append(evidenceLink({label: claim.title, href: "#claim-" + claim.id}));
      const roles = document.createElement("span");
      roles.textContent = claim.figures[figureId].join(" · ");
      item.append(roles);
      return item;
    }));
  }

  function showTab(target) {
    section = target === "explore" && !window.Plotly ? "compare" : target;
    sections.forEach(button => {
      const active = button.dataset.section === section;
      button.setAttribute("aria-pressed", String(active));
      $(button.dataset.section).hidden = !active;
    });
    if (section === "explore" && figures[current].plot) {
      const figure = figures[current];
      if (previousPlot !== figure.id) {
        if ($("chart").data && window.Plotly) Plotly.purge($("chart"));
        window.AtlasPlot(figure, $("plot-controls"), $("chart"), $("plot-description"));
        previousPlot = figure.id;
      } else if (window.Plotly) Plotly.Plots.resize($("chart"));
    }
  }

  function select(id, changeHash=false) {
    const index = figures.findIndex(figure => figure.id === id);
    current = index < 0 ? 0 : index;
    const figure = figures[current];
    const query = originClaim ? "?" + new URLSearchParams({ claim: originClaim.id }) : "";
    const targetHash = "#" + figure.id + (section === "compare" ? "" : "/" + section) + query;
    if (changeHash && location.hash !== targetHash) history.pushState(null, "", targetHash);
    $("figures-tab").href = targetHash;
    $("figure-number").textContent = "Figure " + figure.id;
    $("figure-title").textContent = figure.title;
    $("figure-kind").textContent = figure.kind;
    $("figure-summary").textContent = figure.summary;
    renderFigureClaims(figure.id);
    const legend = window.FIGURE_LEGENDS[figure.id];
    $("original-legend-text").textContent = legend.original;
    $("replica-legend-text").textContent = legend.replica;
    $("original-legend-note").textContent = legend.note || "";
    $("original-legend-note").hidden = !legend.note;
    $("related-topics").replaceChildren(...overview.topics
      .filter(topic => topic.figures.includes(figure.id))
      .map(topic => evidenceLink({label: topic.short, href: "#paper/" + topic.id})));
    $("difference").textContent = figure.note;
    $("original-image").src = `assets/original/${figure.id}.png`;
    const hasComparison = Boolean(figure.replica);
    $("replica-pdf").hidden = !hasComparison;
    $("replica-heading").textContent = hasComparison ? "Reproduction" : "Reproduction unavailable";
    $("replica-status").textContent = hasComparison ? figure.kind : "";
    if (hasComparison) $("replica-image").src = `assets/replicate/${figure.id}.png`;
    else $("replica-image").removeAttribute("src");
    document.querySelector('[data-section="explore"]').hidden = !figure.plot;
    $("original-image").alt = `Published Figure ${figure.id}: ${figure.title}`;
    $("replica-image").alt = `Reproduced Figure ${figure.id}: ${figure.title}`;
    $("original-pdf").href = figure.original;
    if (figure.replica) $("replica-pdf").href = figure.replica;
    $("original-source").textContent = figure.id.startsWith("S") ? "Supporting information" : "Molecular Biology and Evolution, 2021";
    $("previous").disabled = current === 0;
    $("next").disabled = current === figures.length - 1;
    [...$("figure-index").querySelectorAll(".nav-button")].forEach(button =>
      button.setAttribute("aria-current", String(button.dataset.id === figure.id)));
    renderMethod(figure);
    showTab(section);
    const mainTop = $("main").getBoundingClientRect().top;
    if (changeHash && (mainTop < 0 || (innerWidth <= 680 && mainTop > innerHeight * .6))) {
      $("main").scrollIntoView({block:"start"});
    }
  }

  async function copyCommand() {
    const value = $("command").textContent;
    let copied = false;
    try {
      await navigator.clipboard.writeText(value);
      copied = true;
    } catch {
      const range = document.createRange();
      range.selectNodeContents($("command"));
      const selection = getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      copied = document.execCommand("copy");
    }
    $("copy-command").textContent = copied ? "Copied" : "Copy command";
    $("copy-status").textContent = copied ? "Command copied." : "Command selected. Use your keyboard to copy it.";
    if (copied) setTimeout(() => {$("copy-command").textContent="Copy command";}, 1400);
  }

  $("figure-search").addEventListener("input", renderIndex);
  $("previous").addEventListener("click",()=>select(figures[current-1].id,true));
  $("next").addEventListener("click",()=>select(figures[current+1].id,true));
  function changeFigureView(view) {
    section = view;
    select(figures[current].id, true);
  }
  $("details-link").addEventListener("click",()=>{
    changeFigureView("methods");
    document.querySelector('[data-section="methods"]').focus();
  });
  sections.forEach(button => button.addEventListener("click",()=>changeFigureView(button.dataset.section)));
  viewButtons.forEach(([button,stacked])=>button.addEventListener("click",()=>{
    $("comparison").classList.toggle("stacked", stacked);
    viewButtons.forEach(([item,active])=>item.setAttribute("aria-pressed",String(active===stacked)));
  }));
  $("copy-command").addEventListener("click",copyCommand);
  function evidenceLink(source) {
    const anchor = document.createElement("a");
    anchor.textContent = source.label;
    if (source.title) {
      anchor.title = source.title;
      anchor.setAttribute("aria-label", source.label + " · " + source.title);
    }
    if (source.ref) {
      anchor.href = "#background/references/" + source.ref;
    } else if (source.url) {
      anchor.href = source.url;
      anchor.target = "_blank";
      anchor.rel = "noopener";
    } else if (source.figure) {
      anchor.href = "#" + source.figure + (source.view ? "/" + source.view : "");
    } else if (source.href) {
      anchor.href = source.href;
    } else {
      anchor.href = source.page ? paperFile + "#page=" + source.page : "research/" + source.path;
      anchor.target = "_blank";
      anchor.rel = "noopener";
    }
    return anchor;
  }

  function overviewLinks(sources) {
    const links = document.createElement("div");
    links.className = "evidence-links";
    links.append(...sources.map(evidenceLink));
    return links;
  }

  function summarySection(title) {
    const section = document.createElement("section");
    section.className = "overview-section";
    const heading = document.createElement("h3");
    heading.textContent = title;
    section.append(heading);
    return section;
  }

  function renderSummary() {
    const {representative, headlines, findings, discussion} = overview.landing;
    const summary = summarySection("Study at a glance");
    summary.classList.add("topic-header");
    const question = document.createElement("p");
    question.className = "summary-lead";
    question.textContent = overview.summary;
    summary.append(question, overviewLinks([
      {label: "Read the annotated paper", href: "#article"},
      {label: "Published paper", page: 1},
      {label: "Equations and derivations", href: "#equations"},
      {label: "Data sources", href: "#background/data"}
    ]));

    const studyFigure = document.createElement("figure");
    studyFigure.className = "overview-representative";
    const image = document.createElement("img");
    const {src, alt, width, height, number, caption, credit} = representative;
    Object.assign(image, {src, alt, width, height});
    const legend = document.createElement("figcaption");
    const source = document.createElement("small");
    source.textContent = credit;
    legend.append(caption, source, evidenceLink({label: "Compare Figure " + number, figure: number}));
    studyFigure.append(image, legend);
    summary.append(studyFigure);

    const results = summarySection("Main findings");
    const list = document.createElement("ul");
    list.className = "overview-findings";
    for (const topic of overview.topics.filter(({id}) => Object.hasOwn(findings, id))) {
      const item = document.createElement("li");
      const title = document.createElement("h4");
      title.append(evidenceLink({label: headlines[topic.id], href: "#paper/" + topic.id}));
      const text = document.createElement("p");
      text.textContent = findings[topic.id];
      const related = figures.filter(figure => topic.figures.includes(figure.id));
      const figureLinks = related.map(figure => ({
        label: "Figure " + figure.id,
        title: figure.title,
        figure: figure.id
      }));
      item.append(title, text, overviewLinks([
        ...(topic.id === "covariates" || topic.id === "empirical"
          ? [{label: "Results table", title: topic.short, href: "#tables/" + topic.id}] : []),
        ...figureLinks
      ]));
      list.append(item);
    }
    results.append(list);

    const coverage = summarySection("Commentary and follow-up");
    attention.hidden = false;
    coverage.append(attention);
    if (location.protocol !== "file:" && !document.getElementById("altmetric-script")) {
      const script = document.createElement("script");
      script.id = "altmetric-script";
      script.src = "https://embed.altmetric.com/assets/embed.js";
      document.head.append(script);
    }
    for (const entry of discussion.entries) {
      const card = document.createElement("article");
      card.className = "concept-card";
      const heading = document.createElement("h4");
      heading.textContent = entry.title;
      const type = document.createElement("div");
      type.className = "discussion-type";
      type.textContent = entry.type;
      const text = document.createElement("p");
      text.textContent = entry.text;
      card.append(type, heading, text, overviewLinks([entry.link]));
      coverage.append(card);
    }
    const scope = document.createElement("p");
    scope.className = "discussion-scope";
    scope.textContent = discussion.scope;
    coverage.append(scope, overviewLinks(discussion.sources));
    $("topic").replaceChildren(summary, results, coverage);
  }

  function renderTopic(id) {
    const topic = overview.topics.find(item => item.id === id);
    for (const item of $("topic-index").querySelectorAll("a")) {
      if (item.hash === "#paper/" + (topic?.id || (id === "build" ? "build" : "summary"))) item.setAttribute("aria-current", "page");
      else item.removeAttribute("aria-current");
    }
    if (id === "build") {
      $("topic").replaceChildren($("build-overview").content.cloneNode(true));
      return;
    }
    if (!topic) {
      renderSummary();
      return;
    }
    const header = document.createElement("header");
    header.className = "topic-header";
    const heading = document.createElement("h3");
    heading.textContent = topic.title;
    const takeaway = document.createElement("p");
    takeaway.textContent = topic.takeaway;
    header.append(heading, takeaway);
    const timeline = document.createElement("div");
    timeline.className = "topic-timeline";

    for (const item of topic.sections) {
      const stage = document.createElement("section");
      stage.className = "topic-stage";
      const stageHeading = document.createElement("h4");
      stageHeading.textContent = item.label;
      const pair = document.createElement("div");
      pair.className = "stage-pair";
      for (const [label, contents] of [["Original paper", item.original], ["Reproduction", item.replica]]) {
        const card = document.createElement("div");
        card.className = label === "Original paper" ? "stage-original" : "stage-replica";
        const title = document.createElement("h5");
        title.textContent = label;
        const text = document.createElement("p");
        text.textContent = contents.text;
        card.append(title, text);
        if (contents.links.length) card.append(overviewLinks(contents.links));
        pair.append(card);
      }
      stage.append(stageHeading, pair);
      timeline.append(stage);
    }
    $("topic").replaceChildren(header, timeline);
  }

  const renderBackground = window.mountPaperBackground($("background-main"), $("background-index"), evidenceLink);
  const renderTables = window.mountPaperTables($("table-detail"), $("tables-index"), evidenceLink);
  const destinations = {
    paper: {workspace: "paper-workspace", tab: "paper-tab", main: "paper-overview"},
    equations: {workspace: "equations-workspace", tab: "equations-tab", main: "equations-main"},
    figures: {workspace: "figure-workspace", tab: "figures-tab", main: "main"},
    background: {workspace: "background-workspace", tab: "background-tab", main: "background-main"},
    tables: {workspace: "tables-workspace", tab: "tables-tab", main: "tables-main"},
    article: {workspace: "annotated-main", tab: "annotated-tab", main: "annotated-main"}
  };

  function mountEquations() {
    const {intro, topics} = window.PAPER_EQUATIONS;
    const article = $("equations-article");
    article.innerHTML = intro;
    const parts = new Map();
    for (const {id, title, html, symbols} of topics) {
      const part = document.createElement("section");
      part.className = "equation-topic";
      const heading = document.createElement("h3");
      heading.textContent = title;
      heading.id = "equation-" + id;
      heading.tabIndex = -1;
      part.append(heading);
      part.insertAdjacentHTML("beforeend", html);
      article.append(part);
      const anchor = evidenceLink({label: title, href: "#equations/" + id});
      anchor.className = "topic-link";
      $("equations-index").append(anchor);
      parts.set(id, {heading, anchor, title, symbols});
    }
    const wide = matchMedia("(min-width: 1050px)");
    const symbolPanel = $("equation-symbols");
    const resizePanel = () => { symbolPanel.open = wide.matches; };
    resizePanel();
    wide.addEventListener("change", resizePanel);
    let current;
    function showSymbols(id) {
      if (current === id) return;
      current = id;
      const {title, symbols} = parts.get(id);
      $("symbols-topic").textContent = title;
      $("symbols-list").innerHTML = symbols;
      $("symbols-list").scrollTop = 0;
      for (const [topic, {anchor}] of parts) {
        if (topic === id) anchor.setAttribute("aria-current", "location");
        else anchor.removeAttribute("aria-current");
      }
    }
    let scrollPending = false;
    window.addEventListener("scroll", () => {
      if (scrollPending || $("equations-workspace").hidden) return;
      scrollPending = true;
      requestAnimationFrame(() => {
        scrollPending = false;
        if ($("equations-workspace").hidden) return;
        const readingLine = wide.matches ? 96 : symbolPanel.getBoundingClientRect().bottom + 36;
        let visible = topics[0].id;
        for (const [id, {heading}] of parts) {
          if (heading.getBoundingClientRect().top > readingLine) break;
          visible = id;
        }
        showSymbols(visible);
      });
    }, {passive:true});
    return (id) => {
      const heading = parts.get(id)?.heading;
      showSymbols(heading ? id : topics[0].id);
      if (!heading) return false;
      if (!wide.matches) symbolPanel.open = false;
      heading.focus({preventScroll:true});
      heading.scrollIntoView({block:"start"});
      return true;
    };
  }

  const renderEquations = mountEquations();

  function plainClick(event) {
    return event.button === 0 && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey;
  }

  function route(moveFocus = false) {
    if (location.hash === "#background/theory") {
      history.replaceState(history.state, "", "#equations");
    }
    const [path, query] = (location.hash.slice(1) || "paper").split("?", 2);
    const [id, view, reference] = path.split("/");
    if (Object.values(destinations).some(page => page.main === id)) return;
    const figure = figures.find(item => item.id === id);
    const destination = figure ? "figures"
      : ["paper", "equations", "background", "tables"].includes(id) ? id : "article";
    const active = destinations[destination];
    const changed = $(active.workspace).hidden;
    if (figure && activeWorkspace === "annotated-main") {
      const claim = new URLSearchParams(query).get("claim");
      if (claim) claimPositions.set(claim, window.annotatedPosition());
    }
    activeWorkspace = active.workspace;
    for (const page of Object.values(destinations)) {
      $(page.workspace).hidden = page !== active;
      if (page === active) $(page.tab).setAttribute("aria-current", "page");
      else $(page.tab).removeAttribute("aria-current");
    }
    $("skip-workspace").href = "#" + active.main;
    if (destination === "paper") renderTopic(view);
    if (destination === "equations" && renderEquations(view)) return;
    if (figure) {
      section = sections.some(button => button.dataset.section === view) ? view : "compare";
      if (section === "explore" && !figure.plot) section = "compare";
      const from = new URLSearchParams(query).get("claim") ?? (location.hash === legacyFigure ? legacyClaim : null);
      originClaim = claims.find(claim => claim.id === from);
      select(figure.id);
    }
    if (destination === "background") {
      $("background-tab").href = "#background/" + renderBackground(view, reference);
      const selected = reference && $(reference);
      if (selected) {
        selected.focus({preventScroll:true});
        selected.scrollIntoView({block:"center"});
        return;
      }
    }
    if (destination === "tables") renderTables(view);
    if (destination === "article" && window.routeAnnotatedPaper(id, history.state, moveFocus)) return;
    if (moveFocus && (changed || !figure)) $(active.main).focus();
  }

  const overviewPages = [{id: "summary", short: "Summary"}, ...overview.topics,
    {id: "build", short: "How this was built"}];
  $("topic-index").append(...overviewPages.map(topic => {
    const anchor = evidenceLink({label: topic.short, href: "#paper/" + topic.id});
    anchor.className = "topic-link";
    return anchor;
  }));
  for (const nav of document.querySelectorAll(".study-navigation a")) {
    nav.addEventListener("click", event => {
      if (!plainClick(event)) return;
      event.preventDefault();
      if (location.hash !== nav.hash) history.pushState({ studyNavigation: true }, "", nav.hash);
      route();
      nav.focus({ preventScroll: true });
    });
  }
  window.addEventListener("hashchange", () => route(!history.state?.studyNavigation));
  renderIndex();
  route();
})();
