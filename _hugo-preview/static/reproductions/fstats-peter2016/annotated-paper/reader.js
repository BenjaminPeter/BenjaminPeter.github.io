(() => {
  "use strict";

  const model = globalThis.paper;
  const byId = (id) => document.getElementById(id);
  const make = (tag, text, className) => {
    const element = document.createElement(tag);
    if (text) element.textContent = text;
    if (className) element.className = className;
    return element;
  };
  const anchor = ({ label, href }) => {
    const result = make("a", label);
    result.href = href;
    return result;
  };
  const linkList = (sources) => {
    const list = make("ul", "", "source-list");
    for (const source of sources) {
      const item = make("li");
      item.append(anchor(source));
      list.append(item);
    }
    return list;
  };

  const passages = byId("passages");
  const originalPassages = byId("original-passages");
  const originalMode = byId("original-mode");
  const outlineMode = byId("outline-mode");
  const inspector = byId("inspector");
  const inspectorColumn = byId("inspector-column");
  const defaultTraceTab = "motivation";
  const traceTabs = new Map(
    ["motivation", "assumptions", "evidence", "connections"].map((id) => [id, byId(`${id}-tab`)]),
  );
  const assumptionsTab = byId("assumptions-tab");
  const noteForm = byId("note-form");
  const mobile = window.matchMedia("(max-width: 840px)");
  const claimViews = new Map();
  const originalReferences = new Map();
  const connections = new Map();
  const sectionViews = [];
  const defaultClaim = model.sections[0].groups[0].claims[0].id;
  const storageKey = "peter2016.hypertext.reader-assumptions.v1";
  let currentClaim;
  let currentPassage;
  let viewMode = "original";
  let mobileOpen = false;
  let activeTab = defaultTraceTab;
  const localNotes = Object.create(null);

  for (const { from, to, forward, reverse, explanation } of model.claimLinks) {
    if (!connections.has(from)) connections.set(from, []);
    if (!connections.has(to)) connections.set(to, []);
    connections.get(from).push({ id: to, label: forward, explanation });
    connections.get(to).push({ id: from, label: reverse, explanation });
  }

  try {
    const saved = JSON.parse(localStorage.getItem(storageKey) || "{}");
    for (const [claimId, entries] of Object.entries(saved ?? {})) {
      if (!Array.isArray(entries)) continue;
      const valid = entries.filter((entry) =>
        entry && typeof entry.statement === "string" && typeof entry.relevance === "string");
      if (valid.length) localNotes[claimId] = valid;
    }
  } catch {
    // The reader still supports session-only notes when storage is unavailable.
  }

  function saveNotes() {
    try {
      localStorage.setItem(storageKey, JSON.stringify(localNotes));
      return true;
    } catch {
      return false;
    }
  }

  function searchKey(claim) {
    const assumptions = claim.assumptions.flatMap((id) => {
      const premise = model.assumptions[id];
      return [premise.title, premise.why];
    });
    const evidence = claim.evidence.flatMap(({ id, reason }) => {
      const study = model.evidence[id];
      return [study.title, study.observation, model.methods[study.method].title, reason];
    });
    return [claim.title, claim.text, claim.motivation, claim.kind, ...assumptions, ...evidence].join(" ").toLocaleLowerCase();
  }

  function claimLink(id, label, options = {}) {
    const link = anchor({ label, href: `#claim-${id}` });
    link.addEventListener("click", (event) => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const state = { tab: options.tab ?? defaultTraceTab, passageId: options.passage?.id };
      if (location.hash === link.hash) history.replaceState(state, "", link.hash);
      else history.pushState(state, "", link.hash);
      showClaim(id, state, options.jump);
      if (mobile.matches || event.detail === 0 || options.jump) {
        byId("trace-heading").focus({ preventScroll: !mobile.matches });
      }
    });
    return link;
  }

  function comparisonLink(figure, claimId, label = `Compare Figure ${figure}`) {
    const query = new URLSearchParams({ claim: claimId });
    return anchor({ label, href: `#${figure}?${query}` });
  }

  function originalProse(passage) {
    const paragraph = make("p", "", "original-prose");
    const reference = /\bFigs?\.?\s+(S?\d+[a-z]?(?:\s*(?:,\s*(?:and\s+)?|and\s+|–\s*)S?\d+[a-z]?)*)/g;
    let offset = 0;
    for (const match of passage.text.matchAll(reference)) {
      const numbersStart = match.index + match[0].length - match[1].length;
      for (const number of match[1].matchAll(/(S?\d+)[a-z]?/g)) {
        const figure = number[1];
        const claimId = passage.claims.find((id) => Object.hasOwn(claimViews.get(id).claim.figures, figure));
        if (!claimId) continue;
        const start = numbersStart + number.index;
        const link = comparisonLink(figure, claimId, number[0]);
        link.setAttribute("aria-label", `Compare Figure ${number[0]}`);
        paragraph.append(passage.text.slice(offset, start), link);
        offset = start + number[0].length;
      }
    }
    paragraph.append(passage.text.slice(offset));
    return paragraph;
  }

  function renderPaper() {
    for (const section of model.sections) {
      const target = `section-${section.id}`;
      const li = make("li");
      li.append(anchor({ label: section.title, href: `#${target}` }));
      byId("sections").append(li);

      const block = make("section", "", "paper-section");
      const heading = make("h2", section.title, "section-heading");
      heading.id = `outline-${target}`;
      block.append(heading);
      const groups = [];

      for (const group of section.groups) {
        const sub = make("div", "", "paper-group");
        sub.append(make("h3", group.title));
        const views = [];

        for (const claim of group.claims) {
          const row = make("div", "", "claim-row");
          row.id = `claim-${claim.id}`;
          const citation = claimLink(claim.id, "");
          citation.className = "claim-link";
          citation.setAttribute("aria-controls", "inspector");
          citation.append(make("span", claim.text, "claim-text"));
          const marker = make("span", String(claim.evidence.length), "claim-marker");
          marker.setAttribute("aria-hidden", "true");
          citation.append(marker);
          const linkCount = claim.evidence.length;
          citation.append(make("span", ` (${linkCount} evidence ${linkCount === 1 ? "link" : "links"})`, "sr-only"));
          row.append(citation);
          sub.append(row);
          const view = { claim, row, citation, section: section.title, search: searchKey(claim) };
          claimViews.set(claim.id, view);
          views.push(view);
        }
        block.append(sub);
        groups.push({ sub, views });
      }
      passages.append(block);
      sectionViews.push({ block, groups });
    }
    const footer = byId("references");
    footer.append(make("h2", "References"), linkList([model.bibliography, model.doi]));
  }

  function renderOriginal() {
    for (const section of globalThis.originalPaper) {
      const block = make("section", "", "paper-section");
      const heading = make("h2", section.title, "section-heading");
      heading.id = `section-${section.id}`;
      block.append(heading);
      for (const group of section.groups) {
        if (group.title) block.append(make("h3", group.title, "original-subheading"));
        for (const passage of group.passages) {
          const row = make("div", "", "original-passage");
          row.id = `passage-${passage.id}`;
          row.append(originalProse(passage));
          const annotations = make("ul", "", "passage-annotations");
          annotations.setAttribute("aria-label", "Claims in this passage");
          for (const id of passage.claims) {
            const { claim } = claimViews.get(id);
            const link = claimLink(id, claim.title, { passage: row });
            link.setAttribute("aria-controls", "inspector");
            if (!originalReferences.has(id)) originalReferences.set(id, []);
            originalReferences.get(id).push({ row, link });
            const item = make("li");
            item.append(link);
            annotations.append(item);
          }
          for (const id of passage.equations ?? []) {
            const item = make("li");
            item.append(anchor({label: `Explain Eq. ${id}`, href: `#equations/${id}`}));
            annotations.append(item);
          }
          row.append(annotations);
          block.append(row);
        }
      }
      originalPassages.append(block);
    }
  }

  function renderConnections(claim) {
    const panel = byId("connections-panel");
    panel.replaceChildren();
    const related = connections.get(claim.id) ?? [];
    traceTabs.get("connections").querySelector("span").textContent = related.length;
    const list = make("ul", "", "claim-connections");
    for (const { id, label, explanation } of related) {
      const target = claimViews.get(id);
      const item = make("li", "", "evidence-card");
      const meta = make("div", "", "evidence-meta");
      meta.append(make("span", label, "role"), make("span", target.section));
      const heading = make("h3");
      heading.append(claimLink(id, target.claim.title, { jump: true, tab: "connections" }));
      item.append(meta, heading, make("p", explanation, "connection"));
      list.append(item);
    }
    if (!related.length) panel.append(make("p", "This claim has no annotated connections."));
    else panel.append(list);
  }

  function renderEvidence(claim) {
    const panel = byId("evidence-panel");
    panel.replaceChildren();
    for (const { id, role, reason } of claim.evidence) {
      const study = model.evidence[id];
      const method = model.methods[study.method];
      const card = make("article", "", "evidence-card");
      const meta = make("div", "", "evidence-meta");
      meta.append(make("span", role, "role"), make("span", study.origin));
      card.append(meta, make("h3", study.title), make("p", reason, "connection"));
      const detail = make("details", "", "evidence-detail");
      detail.append(make("summary", "Open evidence and methods"), make("p", study.observation));
      for (const source of study.sources.filter((item) => item.image)) {
        const thumb = anchor(source);
        thumb.className = "figure-link";
        const img = make("img");
        img.alt = source.label;
        img.src = source.image;
        img.loading = "lazy";
        thumb.replaceChildren(img);
        detail.append(thumb);
      }
      detail.append(linkList(study.sources));
      const figureIds = new Set(study.sources.map(({ figure }) => figure).filter(Boolean));
      if (figureIds.size) {
        const comparisons = make("div", "", "evidence-comparisons");
        for (const id of figureIds) comparisons.append(comparisonLink(id, claim.id));
        detail.append(comparisons);
      }
      const methodBlock = make("div", "", "method");
      methodBlock.append(make("h4", "How it was generated"), make("p", method.title, "method-title"));
      const steps = make("ol");
      for (const step of method.steps) steps.append(make("li", step));
      methodBlock.append(steps, linkList(method.sources));
      detail.append(methodBlock);
      card.append(detail);
      panel.append(card);
    }
    if (claim.gap) {
      const gap = make("section", "", "evidence-gap");
      gap.append(make("h3", "Evidence limits"), make("p", claim.gap));
      panel.append(gap);
    }
  }

  function renderAssumptions(claim) {
    const list = byId("assumptions-list");
    list.replaceChildren();
    for (const id of claim.assumptions) {
      const premise = model.assumptions[id];
      const card = make("article", "", "assumption-card");
      const status = make("p", premise.status, "assumption-status");
      card.append(status, make("h3", premise.title), make("p", premise.why), anchor(premise.source));
      list.append(card);
    }
    const notes = localNotes[claim.id] ?? [];
    if (!claim.assumptions.length && !notes.length) {
      list.append(make("p", "This claim has no annotated assumptions."));
    }
    notes.forEach((note, index) => {
      const card = make("article", "", "assumption-card reader-note");
      const remove = make("button", "Remove assumption", "text-button");
      remove.type = "button";
      remove.addEventListener("click", () => {
        notes.splice(index, 1);
        const saved = saveNotes();
        renderAssumptions(claim);
        assumptionsTab.focus();
        byId("note-status").textContent = saved ? "Assumption removed." : "Assumption removed for this visit.";
      });
      card.append(make("p", "Reader assumption", "assumption-status"), make("h3", note.statement), make("p", note.relevance), remove);
      list.append(card);
    });
    assumptionsTab.querySelector("span").textContent = claim.assumptions.length + notes.length;
  }

  function switchTab(tab) {
    activeTab = traceTabs.has(tab) ? tab : defaultTraceTab;
    for (const [id, button] of traceTabs) {
      button.setAttribute("aria-pressed", String(id === activeTab));
      byId(`${id}-panel`).hidden = id !== activeTab;
    }
    // The column itself scrolls on larger screens.
    inspector.scrollTop = 0;
  }

  function readingPosition() {
    const selected = claimViews.get(currentClaim);
    return viewMode === "outline"
      ? { row: selected.row, link: selected.citation }
      : currentPassage;
  }

  function placeInspector() {
    const row = readingPosition()?.row;
    byId("close-trace").textContent = mobile.matches ? "Close details" : "Back to passage";
    if (mobile.matches && row) {
      if (row.nextElementSibling !== inspector) row.after(inspector);
      inspector.hidden = !mobileOpen || row.hidden;
    } else {
      if (inspector.parentElement !== inspectorColumn) inspectorColumn.append(inspector);
      inspector.hidden = !row || row.hidden || mobile.matches;
    }
  }

  function selectClaim(id, passageId) {
    const view = claimViews.get(id);
    mobileOpen = true;
    if (currentPassage) {
      currentPassage.row.classList.remove("current-passage");
      currentPassage.link.removeAttribute("aria-current");
    }
    const references = originalReferences.get(id) ?? [];
    currentPassage = references.find(({ row }) => row.id === passageId) ?? references[0];
    if (currentPassage) {
      currentPassage.row.classList.add("current-passage");
      currentPassage.link.setAttribute("aria-current", "true");
    }
    if (currentClaim !== id) {
      if (currentClaim) claimViews.get(currentClaim).citation.removeAttribute("aria-current");
      currentClaim = id;
      view.citation.setAttribute("aria-current", "true");
      const { claim } = view;
      byId("trace-heading").textContent = claim.text;
      byId("claim-motivation").textContent = claim.motivation;
      byId("claim-kind").textContent = claim.kind;
      byId("claim-source").replaceChildren(anchor(claim.source));
      const figures = byId("claim-figures");
      figures.replaceChildren(...Object.keys(claim.figures).map((id) => comparisonLink(id, claim.id)));
      figures.hidden = !figures.childElementCount;
      traceTabs.get("evidence").querySelector("span").textContent = claim.evidence.length;
      renderConnections(claim);
      renderEvidence(claim);
      renderAssumptions(claim);
      noteForm.reset();
      noteForm.closest("details").open = false;
      byId("note-status").textContent = "";
    }
    placeInspector();
  }

  function showClaim(id, state, jump) {
    if (viewMode === "outline" && claimViews.get(id).row.hidden) {
      byId("claim-search").value = "";
      filter();
    }
    selectClaim(id, state?.passageId);
    switchTab(state?.tab);
    if (jump) readingPosition()?.row.scrollIntoView();
  }

  function routePaper(hash, state = history.state, moveFocus = false) {
    if (hash.startsWith("claim-") && claimViews.has(hash.slice(6))) {
      const id = hash.slice(6);
      if (!state && currentClaim === id) state = { tab: activeTab, passageId: currentPassage?.row.id };
      showClaim(id, state, true);
      if (moveFocus) byId("trace-heading").focus({ preventScroll: true });
      return true;
    }
    if (hash.startsWith("section-")) {
      const target = viewMode === "outline" ? `outline-${hash}` : hash;
      byId(target)?.scrollIntoView();
      return true;
    }
    return false;
  }

  function setReadingView(mode) {
    viewMode = mode;
    const original = mode === "original";
    originalMode.setAttribute("aria-pressed", String(original));
    outlineMode.setAttribute("aria-pressed", String(!original));
    originalPassages.hidden = !original;
    passages.hidden = original;
    byId("outline-search").hidden = original;
    if (!original && claimViews.get(currentClaim).row.hidden) {
      byId("claim-search").value = "";
      filter();
    }
    placeInspector();
    if (location.hash.startsWith("#claim-")) readingPosition()?.row.scrollIntoView();
    if (location.hash.startsWith("#section-")) routePaper(location.hash.slice(1));
  }

  function filter() {
    const query = byId("claim-search").value.trim().toLocaleLowerCase();
    const tokens = query.split(/\s+/);
    let count = 0;
    for (const { block, groups } of sectionViews) {
      let sectionCount = 0;
      for (const { sub, views } of groups) {
        let groupCount = 0;
        for (const view of views) {
          const match = !query || tokens.every((token) => view.search.includes(token));
          view.row.hidden = !match;
          groupCount += Number(match);
        }
        sub.hidden = !groupCount;
        sectionCount += groupCount;
      }
      block.hidden = !sectionCount;
      count += sectionCount;
    }
    byId("search-status").textContent = query ? `${count} matching ${count === 1 ? "claim" : "claims"}` : "";
    placeInspector();
  }

  for (const [id, button] of traceTabs) {
    button.addEventListener("click", () => {
      switchTab(id);
      if (location.hash.startsWith("#claim-")) {
        history.replaceState({ ...history.state, tab: id }, "", location.href);
      }
    });
  }
  originalMode.addEventListener("click", () => setReadingView("original"));
  outlineMode.addEventListener("click", () => setReadingView("outline"));
  byId("close-trace").addEventListener("click", () => {
    mobileOpen = false;
    placeInspector();
    readingPosition()?.link.focus();
  });
  byId("claim-search").addEventListener("input", filter);
  byId("sections").addEventListener("click", (event) => {
    if (event.target.closest("a") && byId("claim-search").value) {
      byId("claim-search").value = "";
      filter();
    }
  });
  noteForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const form = new FormData(noteForm);
    const statement = form.get("statement").trim();
    const relevance = form.get("relevance").trim();
    if (!statement || !relevance) {
      byId("note-status").textContent = "Enter an assumption and why it matters.";
      return;
    }
    (localNotes[currentClaim] ??= []).push({ statement, relevance });
    const saved = saveNotes();
    renderAssumptions(claimViews.get(currentClaim).claim);
    noteForm.reset();
    byId("note-status").textContent = saved ? "Assumption saved." : "Assumption added for this visit. Browser storage is unavailable.";
  });
  mobile.addEventListener("change", placeInspector);

  renderPaper();
  renderOriginal();
  selectClaim(defaultClaim);
  mobileOpen = false;
  placeInspector();
  window.routeAnnotatedPaper = routePaper;
})();
