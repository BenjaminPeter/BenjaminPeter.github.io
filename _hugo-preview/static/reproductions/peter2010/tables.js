(() => {
  const {priors, coverage, chimpanzees} = window.PAPER_TABLES;
  const plot = window.FIGURE_DATA;
  const percent = value => (100 * value).toFixed(1) + "%";
  const table = (caption, columns, rows) => ({caption, columns, rows});
  const csv = (label, path) => ({label, path: "figures/" + path});
  const fig = figure => ({label: "Figure " + figure, figure});

  function accuracyRows(method, threshold) {
    return [5, 10, 20, 50, 100, 200].map(loci => {
      const rows = plot["3"].filter(row => Number(row.loci) === loci);
      let correct = 0, incorrect = 0;
      for (const row of rows) {
        const probability = Number(row[method]);
        const trueProbability = row.true_model === "RFI" ? probability : 1 - probability;
        correct += trueProbability > threshold;
        incorrect += 1 - trueProbability > threshold;
      }
      return [loci, percent(correct / rows.length), percent(incorrect / rows.length),
        percent((rows.length - correct - incorrect) / rows.length)];
    });
  }

  const rejectionAtPointEight = accuracyRows("p_rfi_pritchard", 0.8);
  const pages = [
    {
      id: "priors", title: "Table 1 · Prior distributions",
      text: "The prior distributions used for the paper’s simulation experiments. The reproduced simulation code specifies its priors directly, including the settings for the chimpanzee analysis.",
      notes: "A few printed summaries are inconsistent with their stated distributions. The printed mode for a is below its prior range, and the printed 95% quantile for α differs from the 19.25 implied by Uniform [5, 20]. The table keeps the published values.",
      grids: [table("Published simulation priors and quantiles",
        ["Model", "Parameter", "Distribution", "Mean", "Mode", "5% quantile", "50% quantile", "95% quantile"], priors)],
      links: [{label: "Published Table 1 · p. 4652", page: 5}, fig("1"),
        {label: "Reproduction simulation code", path: "reproduce.py"}]
    },
    {
      id: "parameters", title: "Table S1 · Credible-interval coverage",
      text: "How often the highest posterior density regions contained the true simulated parameters. Published estimates use 10,000 test datasets per model. The reproduction uses 500 per model and an approximate density estimator.",
      grids: [table("Published and reproduced coverage by parameter and nominal level",
        ["Model", "Parameter", "Nominal coverage", "Published coverage", "Reproduced coverage", "Difference (pp)"],
        coverage.map(row => {
          const names = {tau:"τ", theta:"θ"};
          const difference = row.recreated_percent - row.published_percent;
          return [row.model, names[row.parameter] || row.parameter, percent(row.nominal_hpd),
            Number(row.published_percent).toFixed(1) + "%", Number(row.recreated_percent).toFixed(1) + "%",
            (difference > 0 ? "+" : "") + difference.toFixed(1)];
        }))],
      links: [{label: "Published Table S1 (DOC)", path:"original_supplement/mec_4783_sm_tables1.doc"},
        fig("S3"), csv("Coverage comparison (CSV)", "supplement/table-S1-coverage.csv"),
        {label: "Parameter recovery and evidence", href: "#paper/parameters"}]
    },
    {
      id: "sampling", title: "Sampling and inferred expansion",
      text: "The reproduction subset below isolates old island models (T > 10,000 generations) with limited gene flow (Nm < 1). We report the mean probability of expansion after fitting the size-change model to data simulated under subdivision.",
      grids: [table("Reproduced expansion probability with 100 retained neighbors",
        ["Sampling design", "Datasets in this subset", "Mean Pr(expansion)"], [1, 0].map(value => {
          const rows = plot["2"].filter(row => Number(row.S) === value && row.T > 10000 && row.Nm < 1);
          const mean = rows.reduce((sum, row) => sum + Number(row.p_expansion), 0) / rows.length;
          return [value === 1 ? "Single deme" : "Across demes", rows.length, mean.toFixed(3)];
        }))],
      links: [{label: "Published sampling result · p. 4654", page: 7}, fig("2"),
        csv("Expansion simulation results (CSV)", "figure-2-expansion.csv"),
        {label: "Sampling and evidence", href: "#paper/sampling"}]
    },
    {
      id: "model-choice", title: "Model assignment accuracy",
      text: "We assign a dataset when a model’s estimated probability exceeds the threshold. The published percentages below are pooled across both generating models. The reproduction uses 250 held-out datasets per generating model and locus count.",
      grids: [table("Beaumont model choice at a threshold of 0.5",
        ["Loci", "Published correct", "Reproduced correct", "Reproduced incorrect", "Reproduced unresolved"],
        accuracyRows("p_rfi_beaumont", 0.5).map(([loci, ...row]) =>
          [loci, {10: "89.5%", 200: "95.1%"}[loci] || "—", ...row])),
      table("Reproduced model choice at a threshold of 0.8",
        ["Loci", "Beaumont correct", "Beaumont incorrect", "Beaumont unresolved",
          "Pritchard correct", "Pritchard incorrect", "Pritchard unresolved"],
        accuracyRows("p_rfi_beaumont", 0.8).map((row, index) =>
          [...row, ...rejectionAtPointEight[index].slice(1)]))],
      notes: "A dash indicates that the paper’s text did not report an exact percentage for that row. Figure 4 shows the published results at 10, 20, 50 and 200 loci.",
      links: [{label: "Published model choice results · p. 4654", page: 7}, fig("3"), fig("4"), fig("S4"),
        csv("Held-out model probabilities (CSV)", "figure-3-model-probabilities.csv"),
        {label: "Model choice and evidence", href: "#paper/model-choice"}]
    },
    {
      id: "calibration", title: "Calibration by odds bin",
      text: "The reproduced Figure 5 groups 500 held-out datasets per model by estimated odds in favor of subdivision. The expected percentage is calculated from the mean odds within each bin.",
      grids: [table("Reproduced calibration results",
        ["Log₁₀ odds bin center", "RFI datasets", "PSC datasets", "Observed RFI", "Expected RFI"],
        plot["5"].map(row => [row.bin_center, row.rfi_count, row.psc_count,
          percent(row.observed_rfi), percent(row.expected_rfi)]))],
      links: [{label: "Published calibration results · p. 4656", page: 9}, fig("5"),
        csv("Calibration bins (CSV)", "figure-5-calibration.csv"),
        {label: "Calibration and evidence", href: "#paper/calibration"}]
    },
    {
      id: "chimpanzees", title: "Chimpanzee samples and model probabilities",
      text: "Both methods estimate the probability of subdivision (RFI) among the two models compared. The reproduction uses partially reconstructed samples and marker filters.",
      grids: [
        table("Individuals and autosomal markers analyzed",
          ["Sample", "Published individuals", "Reproduced individuals", "Published loci", "Reproduced loci"],
          [["Eastern", 6, 6, 233, 158], ["Western", 50, 49, 236, 177]]),
        table("Published and reproduced probability of subdivision",
          ["Sample", "Published Beaumont", "Reproduced Beaumont", "Published Pritchard", "Reproduced Pritchard"],
          chimpanzees.map(row => {
            const east = row.sample === "east_6";
            return [east ? "Eastern" : "Western", ">0.99", Number(row.p_rfi_beaumont).toFixed(3),
              east ? "0.94" : "0.98", Number(row.p_rfi_pritchard).toFixed(3)];
          }))
      ],
      links: [{label: "Published chimpanzee analysis · p. 4656", page: 9}, fig("S5"), fig("S6"),
        csv("Reproduced model probabilities (CSV)", "chimpanzees/model-probabilities.csv"),
        csv("Observed sample summaries (CSV)", "chimpanzees/observed.csv"),
        {label: "Chimpanzee results and evidence", href: "#paper/chimpanzees"}]
    },
    {
      id: "sensitivity", title: "Sensitivity to Fᵢₛ and reference bank size",
      text: "We use saved held-out model probabilities to count correct assignments after removing Fᵢₛ or changing the number of reference simulations.",
      grids: [
        table("Reproduced correct island assignments at a threshold of 0.8",
          ["Loci", "With Fᵢₛ", "Without Fᵢₛ"],
          [5, 10, 20, 50, 100, 200].map(loci => [loci, ...["True", "False"].map(withFis => {
            const rows = plot.S11.filter(row => row.true_model === "RFI" &&
              Number(row.loci) === loci && row.with_fis === withFis);
            const correct = rows.filter(row => 1 - Number(row.p_psc) > 0.8).length;
            return `${correct}/${rows.length} (${percent(correct / rows.length)})`;
          })])),
        table("Reproduced correct assignments at 50 loci and a threshold of 0.5",
          ["Reference simulations per model", "Correct assignments"],
          [...new Set(plot.S10.map(row => Number(row.reference_per_model)))].sort((a, b) => a - b).map(size => {
            const rows = plot.S10.filter(row => Number(row.reference_per_model) === size);
            const correct = rows.filter(row => row.true_model === "PSC" ?
              row.p_psc > 0.5 : row.p_psc < 0.5).length;
            return [size.toLocaleString("en-US"), `${correct}/${rows.length} (${percent(correct / rows.length)})`];
          }))
      ],
      links: [{label: "Published sensitivity results · p. 4657", page: 10}, fig("S10"), fig("S11"),
        csv("Reference bank sensitivity (CSV)", "supplement/figure-S10-probabilities.csv"),
        csv("Fᵢₛ sensitivity (CSV)", "supplement/figure-S11-probabilities.csv")]
    },
    {
      id: "figure-data", title: "All quantitative figure data",
      text: "Download the saved values behind the reproduced quantitative figures. Use each figure’s methods page to find the corresponding published panel, code, and rerun command.",
      links: []
    }
  ];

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
      return table("Reproduced figure datasets", ["Figure", "Methods and sources", "Data file"], rows);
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
