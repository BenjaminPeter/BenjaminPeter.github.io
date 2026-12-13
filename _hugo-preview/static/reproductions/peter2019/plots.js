window.AtlasPlot = (figure, controls, chart, description) => {
  const plots = window.FIGURE_PLOTS[figure.id] || [];
  controls.replaceChildren();
  chart.parentElement.hidden = !plots.length;
  description.textContent = plots.length
    ? figure.plotDescription
    : "The saved data and workflow are available in the methods tab. See the comparison tab for the fitted map or figure.";
  if (!plots.length) return;

  function draw(index) {
    const {data, layout} = structuredClone(plots[index]);
    Plotly.react(chart, data, layout, {responsive: true, displaylogo: false});
  }

  if (plots.length > 1) {
    const label = document.createElement("label");
    label.textContent = "Analysis panel";
    const select = document.createElement("select");
    plots.forEach((plot, index) => select.add(new Option(plot.label, index)));
    select.addEventListener("change", () => draw(Number(select.value)));
    label.append(select);
    controls.append(label);
  }
  draw(0);
};
