(() => {
  const $ = id => document.getElementById(id);
  const figures = window.ATLAS;
  const overview = window.PAPER_OVERVIEW;
  const claims = window.paper.sections.flatMap(({groups}) =>
    groups.flatMap(({claims}) => claims));
  // Keep links from the earlier two-page reader working.
  const legacyFigure = location.hash;
  const legacyClaim = new URLSearchParams(location.search).get("claim");
  const paperFile = "materials/fstat_copyeditor.pdf";
  const sections = [...document.querySelectorAll(".section")];
  const viewButtons = [[$("side"), false], [$("stack"), true]];
  let current = 0;
  let section = "compare";
  let originClaim;
  const attention = $("paper-attention");

  if (location.protocol !== "file:" && /\/reproductions\/[^/]+\/(?:index\.html)?$/.test(location.pathname)) {
    const labRoot = new URL("../../", location.href);
    for (const link of document.querySelectorAll("[data-lab-page]")) {
      link.href = new URL(link.dataset.labPage, labRoot);
      link.hidden = false;
    }
    for (const link of document.querySelectorAll("[data-workflow]")) link.href = "./workflow.zip";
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
    $("command").textContent = figure.command;
    $("resources").replaceChildren(...figure.resources.map(({label, href}) => link(label, href)));
    $("source-sections").replaceChildren(link("Reproduction record and all settings", "materials/replication-record.md"));
  }

  function renderFigureClaims(figureId) {
    const back = $("return-to-claim");
    back.hidden = !originClaim;
    back.replaceChildren();
    if (originClaim) {
      back.append(evidenceLink({
        label: "Return to claim · " + originClaim.title,
        href: "#claim-" + originClaim.id,
      }));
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
    section = target;
    sections.forEach(button => {
      const active = button.dataset.section === section;
      button.setAttribute("aria-pressed", String(active));
      $(button.dataset.section).hidden = !active;
    });
    if (section === "explore") {
      const figure = figures[current];
      $("plot-description").textContent = figure.explorer === "simulation"
        ? "These plots use the verified simulation banks. Select a panel or reload the sensitivity dataset."
        : "I use the paper’s model or algebra with editable example inputs.";
      for (const lab of $("figure-labs").children) lab.hidden = lab.id !== figure.explorer;
      window.dispatchEvent(new Event("resize"));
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
    $("original-image").src = `materials/figures/${figure.id}.png`;
    $("replica-image").src = `materials/figures/${figure.id}-rerun.png`;
    $("original-image").alt = `Published Figure ${figure.id}: ${figure.title}`;
    $("replica-image").alt = `Reproduced Figure ${figure.id}: ${figure.title}`;
    $("original-pdf").href = figure.original;
    $("replica-pdf").href = figure.replica;
    $("original-source").textContent = figure.id.startsWith("S") ? "Supporting information" : "Copyedited manuscript, 2016";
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
      {label: "Equation guide", href: "#equations"},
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
        {label: "Annotated claim", href: "#claim-" + topic.id},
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
      const footerWorkflow = document.querySelector(".site-footer [data-workflow]");
      $("topic").querySelector("[data-workflow]").href = footerWorkflow.href;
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


  const destinations = [
    {workspace: "paper-workspace", tab: "paper-tab", main: "paper-overview"},
    {workspace: "figure-workspace", tab: "figures-tab", main: "main"},
    {workspace: "background-workspace", tab: "background-tab", main: "background-main"},
    {workspace: "tables-workspace", tab: "tables-tab", main: "tables-main"},
    {workspace: "annotated-main", tab: "annotated-tab", main: "annotated-main"},
    {workspace: "equation-workspace", tab: "equations-tab", main: "equation-main"}
  ];

  function route(moveFocus = false) {
    let [path, query] = location.hash.slice(1).split("?", 2);
    if (/^figure-(?:S?[1-7])$/.test(path)) path = path.slice(7);
    if (["statistics", "paths", "applications", "structure", "simulation"].includes(path)) {
      path = ({statistics: "3", paths: "1", applications: "6", structure: "7", simulation: "5"})[path] + "/explore";
    }
    if (!path || path === "overview") path = "paper";
    if (path === "figures") path = "1";
    if (path === "how-built") path = "paper/build";
    if (path === "audit") path = "equations";
    if (path.startsWith("equation-")) path = "equations/" + path.slice(9);
    const [id, view] = path.split("/");
    if (destinations.some(page => page.main === id)) return;
    const figure = figures.find(item => item.id === id);
    const index = figure ? 1 : id === "background" ? 2 : id === "tables" ? 3 : id === "paper" ? 0 : id === "equations" ? 5 : 4;
    const active = destinations[index];
    const changed = $(active.workspace).hidden;
    for (const page of destinations) {
      $(page.workspace).hidden = page !== active;
      if (page === active) $(page.tab).setAttribute("aria-current", "page");
      else $(page.tab).removeAttribute("aria-current");
    }
    $("skip-workspace").href = "#" + active.main;
    if (index === 0) renderTopic(view);
    if (index === 1) {
      section = sections.some(button => button.dataset.section === view) ? view : "compare";
      const from = new URLSearchParams(query).get("claim") ?? (location.hash === legacyFigure ? legacyClaim : null);
      originClaim = claims.find(claim => claim.id === from);
      select(figure.id);
    }
    if (index === 2 || index === 3) window.renderStudyReference(id, view);
    if (index === 5) window.renderEquation(view);
    if (index === 4 && window.routeAnnotatedPaper(id, history.state, moveFocus)) return;
    if (moveFocus && (changed || index !== 1)) $(active.main).focus();
  }

  const overviewPages = [{id: "summary", short: "Summary"}, ...overview.topics,
    {id: "build", short: "How this was built"}];
  $("topic-index").append(...overviewPages.map(topic => {
    const anchor = evidenceLink({label: topic.short, href: "#paper/" + topic.id});
    anchor.className = "topic-link";
    return anchor;
  }));
  for (const { tab } of destinations) {
    $(tab).addEventListener("click", event => {
      if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const { hash } = event.currentTarget;
      if (hash === location.hash) return;
      history.pushState({ studyNavigation: true }, "", hash);
      route();
      event.currentTarget.focus({ preventScroll: true });
    });
  }
  window.addEventListener("hashchange", () => route(!history.state?.studyNavigation));
  if (location.protocol === "file:") $("companion-download").hidden = true;
  renderIndex();
  route();
})();
