(() => {
  const data = globalThis.ATLAS_PLOTS;
  const palette = ["#674081", "#238876", "#315987", "#9e7928", "#823868",
    "#267e83", "#746544", "#567944", "#894829", "#333c61"];
  const number = (rows, key) => rows.map(row => row[key] === "" ? null : Number(row[key]));
  const groups = (rows, key) => [...new Set(rows.map(row => row[key]))];
  const line = (name, x, y, mode = "lines") => ({type: "scatter", name, x, y, mode});
  const field = (label, choices) => {
    const wrapper = document.createElement("label");
    wrapper.className = "plot-control";
    const input = document.createElement("select");
    const title = document.createElement("span");
    title.textContent = label;
    for (const [value, text] of choices) {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = text;
      input.append(option);
    }
    wrapper.append(title, input);
    return {wrapper, input};
  };

  window.AtlasPlot = (figure, controls, chart, description) => {
    const {id} = figure;
    controls.replaceChildren();
    description.textContent = figure.kind + ". " + figure.note;
    let draw;
    function selector(label, choices) {
      const {wrapper, input} = field(label, choices);
      controls.append(wrapper);
      input.addEventListener("change", () => draw());
      return input;
    }

    function plot(traces, xTitle, yTitle, more = {}) {
      Plotly.react(chart, traces, {
        colorway: palette,
        margin: {l: 76, r: 20, t: 24, b: 86},
        height: 475,
        xaxis: {title: {text: xTitle}, automargin: true},
        yaxis: {title: {text: yTitle}, automargin: true},
        font: {family: "system-ui, sans-serif", size: 12},
        legend: {orientation: "h", y: -.22},
        hovermode: "closest",
        ...more
      }, {responsive: true, displaylogo: false});
    }

    if (id === "1" || id === "5") {
      const rows = data[id];
      const mode = id === "1" ? selector("Decay kernel", [
        ["normalized_archived_curve", "Archived Figure 1D (k+1)"], ["normalized_ald", "Equation 20 (k)"],
        ["live", "Explore Equation 20"]
      ]) : selector("Vertical axis", [
        ["predicted_ald", "Natural with background"], ["predicted_signal", "Log₁₀ without background"]
      ]);
      const liveInputs = id === "1" ? [
        ["Mean age (generations)", 1500, 500, 3500, 50],
        ["Duration (generations)", 800, 0, 2500, 50]
      ].map(([label, value, min, max, step]) => {
        const wrapper = document.createElement("label");
        wrapper.className = "plot-control";
        const input = document.createElement("input");
        Object.assign(input, {type: "number", value, min, max, step});
        input.addEventListener("input", () => {
          if (input.value && input.validity.valid) draw();
        });
        wrapper.hidden = true;
        wrapper.append(label, input);
        controls.append(wrapper);
        return {wrapper, input};
      }) : [];
      draw = () => {
        for (const {wrapper} of liveInputs) wrapper.hidden = mode.value !== "live";
        if (mode.value === "live") {
          const [mean, duration] = liveInputs.map(({input}) => input.valueAsNumber);
          if (!liveInputs.every(({input}) => input.value && input.validity.valid)) return;
          const distances = number(rows.filter(row => row.duration === rows[0].duration), "distance_morgan");
          const k = (4 * mean / duration) ** 2;
          const lnAmplitude = Math.log(.0004);
          const prediction = distances.map(distance => lnAmplitude + (duration === 0
            ? -mean * distance : -k * Math.log1p(mean * distance / k)));
          plot([line("Exploratory Equation 20 curve", distances.map(distance => distance * 100), prediction)],
            "Distance (cM)", "ln weighted LD");
          return;
        }
        const label = id === "1" ? "ln weighted LD" : mode.value === "predicted_ald" ? "Weighted LD" : "log₁₀ fitted signal";
        const traces = groups(rows, "duration").map(duration => {
          const subset = rows.filter(row => row.duration === duration);
          let y = number(subset, mode.value);
          if (id === "1") y = y.map(v => Math.log(.0004*v));
          else if (mode.value === "predicted_signal") y = y.map(Math.log10);
          return line(duration === "0" ? "Simple pulse" : duration + " generations",
            number(subset, "distance_morgan").map(x => id === "1" ? x*100 : x), y);
        });
        plot(traces, id === "1" ? "Distance (cM)" : "Distance (M)", label);
      };
    } else if (id === "2") {
      const rows = data["2"];
      const sizes = selector("Observed tracts", groups(rows, "segments").map(n => [n, Number(n).toLocaleString()]));
      sizes.value = "10000";
      const metric = selector("Vertical axis", [["capped","Publication scale (capped at 10)"], ["raw","Uncapped"]]);
      draw = () => {
        const traces = ["0", "1"].map(mode => {
          const subset = rows.filter(row => row.segments === sizes.value && row.recent_sample === mode);
          const raw = number(subset, "twice_log_likelihood_ratio");
          return {type: "box", name: mode === "0" ? "Present day" : "50 generations after",
            x: subset.map(row => row.duration), y: metric.value === "capped" ? raw.map(v => Math.min(v, 10)) : raw,
            boxpoints: false};
        });
        const cutoff = {"100": 2.03136, "1000": 2.44156, "10000": 2.61434, "100000": 2.70554}[sizes.value];
        plot(traces, "Duration (generations)", "2Δ log likelihood", {
          boxmode: "group", xaxis: {type: "category", title: {text: "Duration (generations)"}},
          shapes: [{type: "line", xref: "paper", x0: 0, x1: 1, y0: cutoff, y1: cutoff,
            line: {dash: "dot", color: "#555"}}]
        });
      };
    } else if (id === "3") {
      const x = number(data["3"], "distance_cM");
      draw = () => plot([
        line("Simulated example", x, number(data["3"], "weighted_ld"), "markers"),
        line("Simple pulse", x, number(data["3"], "simple")),
        line("Extended pulse", x, number(data["3"], "extended"))
      ], "Distance (cM)", "Weighted LD");
    } else if (id === "4" || id === "S3") {
      const rows = data[id];
      const name = id === "4" ? "Standardized signed error" : "Standardized absolute error";
      draw = () => plot([{
        ...line("OLS contrasts", number(rows, "estimate"), rows.map(row => row.contrast), "markers"),
        error_x: {type: "data", array: rows.map(row => Number(row.upper_95) - Number(row.estimate))}
      }], name, "", {showlegend: false, yaxis: {automargin: true}});
    } else if (id === "6" || id === "S6") {
      const rows = data["6"];
      const panel = selector("Design", [["0","Fixed 50-generation delay"], ["1","Fixed 800-generation duration"]]);
      const metric = id === "6" ? selector("Estimate", [
        ["extended_duration","Extended-pulse duration"], ["extended_mean","Extended-pulse mean"],
        ["simple_mean","Simple-pulse mean"]
      ]) : null;
      draw = () => {
        const subset = rows.filter(row => row.design === panel.value);
        const xKey = panel.value === "0" ? "duration" : "sampling_delay";
        const key = metric?.value || "normalized_rss";
        const traces = ["Constant/Constant","HapMap/AA","HapMap/Constant"].map(name => {
          const map = subset.filter(row => row.simulation_analysis_map === name);
          return line(name === "Constant/Constant" ? "Exact distances" : name,
            number(map, xKey), number(map, key), "lines+markers");
        });
        if (metric) {
          const exact = subset.filter(row => row.simulation_analysis_map === "Constant/Constant");
          traces.push({...line("True value", number(exact, xKey),
            number(exact, key === "extended_duration" ? "duration" : "mean")), line: {dash: "dot"}});
        }
        plot(traces, panel.value === "0" ? "Duration (generations)" : "Sampling delay (generations)",
          metric ? "Generations" : "Relative RSS change");
      };
    } else {
      const earlier = data["archived-ald"];
      const rows = id === "S2" ? earlier.filter(row => ["C","D"].includes(row.scenario) && row.min_cM === "0.05")
        : earlier.filter(row => row.ascertainment_flag === "0");
      const rates = number(rows, "simple_fit");
      const mean = rates.reduce((sum, n) => sum+n, 0)/rates.length;
      const sd = Math.sqrt(rates.reduce((s, n) => s+(n-mean)**2, 0)/(rates.length-1));
      const x = rows.map(row => id === "S2" ? row.scenario + " / " + row.ascertainment_flag
        : row.scenario + " / " + Number(row.min_cM).toFixed(2));
      const y = id === "S2" ? rates : rows.map((row, i) => (rates[i] - Number(row.true_mean))/sd);
      draw = () => plot([{type: "box", x, y, boxpoints: false}],
        id === "S2" ? "Scenario / ascertainment flag" : "Scenario / cutoff (cM)",
        id === "S2" ? "Mean time (generations)" : "Standardized signed error", {showlegend: false});
    }
    draw();
  };
})();
