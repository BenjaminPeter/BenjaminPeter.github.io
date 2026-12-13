(() => {
  const views = [...document.querySelectorAll("[data-view]")];
  const links = [...document.querySelectorAll("[data-view-link]")];
  const figures = [...document.querySelectorAll("[data-figure]")];
  const claims = [...document.querySelectorAll("[data-claim]")];
  const search = document.querySelector("#claim-search");
  const slug = document.body.dataset.study;
  const earlier = `../${slug}/`;
  const navigation = document.querySelector(".reader-nav");
  const attentionImage = document.querySelector(".altmetric-details img");
  let plotModule;

  function showAttentionImage() {
    attentionImage.hidden = !attentionImage.naturalWidth;
  }
  attentionImage.addEventListener("load", showAttentionImage);
  showAttentionImage();

  function updateScrollOffset() {
    document.documentElement.style.setProperty("--reader-offset", `${navigation.offsetHeight + 14}px`);
  }

  function navigate(jump) {
    const fragment = location.hash.slice(1);
    const [route, query] = fragment.split("?");
    const [id, action] = route.split("/");
    const figure = figures.find(item => item.dataset.figure === id);
    let page = id;
    let target;

    if (id.startsWith("claim-")) {
      page = "outline";
      target = id === "claim-outline" ? document.querySelector('[data-view="outline"] h2') :
        document.getElementById(id);
      if (target?.hidden) {
        search.value = "";
        filterClaims();
      }
    } else if (figure) {
      page = "figures";
      target = action === "methods" ? document.getElementById(`figure-methods-${id}`) :
        figure.querySelector("h2");
    } else if (action) {
      target = document.getElementById(route);
    }
    if (!views.some(view => view.dataset.view === page)) page = "overview";

    for (const view of views) view.hidden = view.dataset.view !== page;
    for (const link of links) {
      const activePage = page === "outline" ? "paper" : page;
      if (link.hash === `#${activePage}`) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    for (const item of figures) item.hidden = item !== figure;
    document.querySelector("#figure-index").hidden = Boolean(figure);

    if (figure) {
      const origin = new URLSearchParams(query).get("claim");
      const source = claims.find(item => item.id === `claim-${origin}`);
      for (const returnLink of figure.querySelectorAll(".return-claim")) {
        returnLink.hidden = !source;
        returnLink.replaceChildren();
        if (source) {
          const anchor = document.createElement("a");
          anchor.href = `#${source.id}`;
          anchor.textContent = "Return to claim";
          returnLink.append(anchor);
        }
      }
      const chart = figure.querySelector("[data-plot][open]");
      if (chart?.dataset.ready) window.Plotly?.Plots.resize(chart.querySelector(".chart"));
    }

    if (jump && target && !target.closest("[hidden]")) {
      target.setAttribute("tabindex", "-1");
      target.focus({preventScroll: true});
      target.scrollIntoView({block: "start"});
    }
  }

  function filterClaims() {
    const term = search.value.toLocaleLowerCase().trim();
    let visible = 0;
    for (const claim of claims) {
      claim.hidden = !claim.textContent.toLocaleLowerCase().includes(term);
      if (!claim.hidden) ++visible;
    }
    document.querySelector("#claim-count").textContent =
      `${visible} of ${claims.length} claims`;
  }

  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const script = document.createElement("script");
      script.src = src;
      script.onload = resolve;
      script.onerror = () => reject(new Error("Unable to load " + src));
      document.head.append(script);
    });
  }

  function fstatsPlot(_, controls, chart, description) {
    const options = {
      b: "5B · F₃ across mixture fractions",
      "a-errors": "5A · Reconstructed sequencing errors",
      "a-clean": "5A · Clean genotypes",
      "c-single": "5C · One region per estimate",
      "c-pooled": "5C · Pooled over 100 regions",
    };
    const label = document.createElement("label");
    const select = document.createElement("select");
    Object.entries(options).forEach(([key, title]) => select.add(new Option(title, key)));
    label.append("Analysis panel", select);
    controls.replaceChildren(label);

    function draw() {
      const key = select.value;
      const rows = window.rerunFigure5[key];
      const field = name => rows.map(row => row[name]);
      const x = field(key.startsWith("a") ? "split_time_4N" : "alpha");
      const series = (name, column, color) => ({
        name, x, y: field(column), mode: "lines+markers", line: {color},
      });
      let traces, xTitle, yTitle;
      if (key === "b") {
        description.textContent = "Saved means, model predictions and the middle 90% of simulated values.";
        traces = [
          {name: "5th percentile", x, y: field("p5"), mode: "lines", line: {width: 0}, showlegend: false},
          {name: "5th–95th percentile", x, y: field("p95"), mode: "lines", line: {width: 0},
            fill: "tonexty", fillcolor: "#d4e5de"},
          series("Simulated mean", "observed_mean_per_site", "#075f53"),
          series("Model prediction", "expected_per_site", "#a35336"),
        ];
        xTitle = "Mixture fraction";
        yTitle = "F₃ per segregating site";
      } else if (key.startsWith("a")) {
        description.textContent = "Saved medians after centering and scaling each statistic by its own range across population means.";
        traces = [
          series("Inverted outgroup F₃", "scaled_inverted_f3_median", "#075f53"),
          series("Pairwise differences", "scaled_pi_median", "#a35336"),
        ];
        xTitle = "Split time (4N generations)";
        yTitle = "Median scaled statistic";
      } else {
        description.textContent = "Saved mean absolute errors for the two ancestry-ratio estimators.";
        traces = [series("F₄ ratio", "f4_mae", "#075f53"), series("π ratio", "pi_mae", "#a35336")];
        xTitle = "Mixture fraction";
        yTitle = "Mean absolute error";
      }
      return Plotly.react(chart, traces, {
        xaxis: {title: {text: xTitle}, automargin: true},
        yaxis: {title: {text: yTitle}, automargin: true, zerolinecolor: "#566b66"},
        margin: {t: 14, b: 75, l: 67, r: 15}, legend: {orientation: "h", y: -.2},
      }, {responsive: true, displaylogo: false});
    }
    select.addEventListener("change", draw);
    return draw();
  }

  async function loadPlots() {
    if (slug === "fstats-peter2016") {
      await Promise.all([
        loadScript("../peter2010/assets/plotly.min.js"),
        loadScript("figure5-data.js"),
      ]);
      return fstatsPlot;
    }
    await Promise.all([
      loadScript(earlier + "assets/plotly.min.js"),
      loadScript(earlier + "assets/plots-data.js"),
      loadScript(earlier + "assets/content.js"),
    ]);
    await loadScript(earlier + "plots.js");
    return window.AtlasPlot;
  }

  async function openPlot(event) {
    const panel = event.currentTarget;
    if (!panel.open || panel.dataset.ready) return;
    panel.dataset.ready = "true";
    const description = panel.querySelector("[data-plot-description]");
    try {
      plotModule ??= loadPlots().catch(error => {
        plotModule = undefined;
        throw error;
      });
      const plot = await plotModule;
      const figure = window.ATLAS?.find(item => item.id === panel.dataset.plot);
      await plot(figure, panel.querySelector(".plot-controls"), panel.querySelector(".chart"), description);
    } catch (error) {
      console.error(error);
      delete panel.dataset.ready;
      description.textContent = "The interactive chart could not load. The saved comparison remains available above.";
    }
  }

  document.querySelectorAll("[data-plot]").forEach(panel => panel.addEventListener("toggle", openPlot));
  search.addEventListener("input", filterClaims);
  document.addEventListener("click", event => {
    const anchor = event.target.closest('a[href^="#"]');
    if (!anchor || event.defaultPrevented || event.button || event.metaKey || event.ctrlKey ||
        event.shiftKey || event.altKey || anchor.hash === "#main") return;
    event.preventDefault();
    if (location.hash !== anchor.hash) history.pushState(null, "", anchor.hash);
    const mainTab = anchor.hasAttribute("data-view-link");
    if (mainTab) anchor.focus({preventScroll: true});
    navigate(!mainTab);
  });
  window.addEventListener("hashchange", () => navigate(true));
  new ResizeObserver(updateScrollOffset).observe(navigation);
  updateScrollOffset();
  navigate(true);
})();
