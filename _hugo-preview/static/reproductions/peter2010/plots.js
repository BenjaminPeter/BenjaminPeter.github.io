(() => {
  const palette = ["#346b5a", "#aa6046", "#426a96", "#82618b", "#64865d"];
  const stats = ["Mean allele count K", "SD of allele count", "Mean heterozygosity H",
    "SD of heterozygosity", "Garza–Williamson M", "Inbreeding coefficient FIS"];
  const loci = [5, 10, 20, 50, 100, 200];
  const config = {responsive: true, displaylogo: false, scrollZoom: false,
    modeBarButtonsToRemove: ["autoScale2d", "select2d", "lasso2d"]};
  const unique = (rows, key) => [...new Set(rows.map(row => row[key]))];
  const nums = (rows, key) => rows.map(row => row[key]?.trim() && Number.isFinite(+row[key]) ? +row[key] : null);
  const axis = (title, options = {}) => ({title: {text: title}, gridcolor: "#e0e7e1", automargin: true, ...options});
  const probability = (title) => axis(title, {range: [-0.02, 1.02], tickformat: ".0%"});
  const line = (name, x, y, color, extra = {}) => ({
    type: "scatter", mode: "lines+markers", name, x, y,
    line: {color, width: 2.1}, marker: {color, size: 5}, ...extra
  });
  function box(name, x, y, color) {
    const groups = new Map();
    x.forEach((key,i) => {
      if (!groups.has(key)) groups.set(key, []);
      if (y[i] !== null) groups.get(key).push(y[i]);
    });
    const sorted = [...groups.values()].map(group => group.sort((a,b) => a-b));
    function quantile(values, q) {
      const i = (values.length-1)*q;
      return values[Math.floor(i)] + (values[Math.ceil(i)]-values[Math.floor(i)])*(i%1);
    }
    const series = q => sorted.map(values => quantile(values,q));
    return {type:"box",name,x:[...groups.keys()],q1:series(.25),median:series(.5),q3:series(.75),
      lowerfence:series(.025),upperfence:series(.975),marker:{color},boxpoints:false};
  }
  const field = (key, label, entries) => ({key, label, entries});
  const choiceView = "Plotly shows the recreated data. Hover for values, drag to zoom, and double-click to reset.";

  function settings(id, data) {
    if (id === "1") return [field("model", "Demographic model", [["PSC","Population size change"],["RFI","Recent finite island"]])];
    if (id === "2") return [field("S", "Sampling", [["1.0", "Single deme · S = 1"], ["0.0", "Dispersed · S = 0"]])];
    if (id === "3") return [field("true_model", "True model", ["RFI", "PSC"])];
    if (id === "4" || id === "S4") return [field("loci", "Locus count", [10, 20, 50, 200]), field("true_model", "True model", ["RFI", "PSC"])];
    if (id === "S1" || id === "S2") return [field("parameter", "Parameter", unique(data, "parameter")),
      field("loci", "Locus count", [10, 50, 200]), ...(id === "S2" ? [field("focal_diploids", "Focal diploids", [0, 25])] : [])];
    if (id === "S3") return [field("parameter", "Parameter", [["tau","PSC · τ"],["theta","PSC · θ"],["a","PSC · a"],
      ["Nm","RFI · Nm"],["T","RFI · T"],["S","RFI · S"]])];
    if (id === "S5" || id === "S6") return [field("x", "Horizontal summary", stats.map((name,i) => [i,name])),
      field("y", "Vertical summary", [5,0,1,2,3,4].map(i => [i,stats[i]]))];
    if (id === "S7" || id === "S8") return [field("loci", "Locus count", [10, 50, 200]),
      field("panel", id === "S7" ? "Sampling" : "Horizontal parameter", unique(data, "panel"))];
    if (id === "S9") return [field("loci", "Locus count", [10, 50, 200])];
    if (id === "S11") return [field("true_model", "True model", ["RFI", "PSC"])];
    return [];
  }

  function plot(id, data, filter) {
    if (id === "1") {
      if (filter.model==="RFI") {
        const x=[0,1.75,2.07,3];
        const demes=[.2,.45,.7,.95];
        return {traces:demes.map((y,i)=>line(["Deme 1","Deme 2","Deme 3","Deme D"][i],x,[y,y,.575,.575],
          palette[i],{mode:"lines"})),x:axis("Generations before present (illustrative)"),
          y:axis("Deme",{showticklabels:false,range:[.08,1.1]}),title:"Recent finite island schematic"};
      }
      const x = Array.from({length: 121}, (_, i) => i / 40);
      return {traces:[line("PSC size curve", x, x.map(t => Math.exp(Math.log(3)*Math.min(t,1.8)/1.8)),palette[0],{mode:"lines"})],
        x:axis("Generations before present (illustrative)"), y:axis("Relative population size"),
        title:"PSC model schematic", shapes:[{type:"line", x0:1.8, x1:1.8, y0:1, y1:3, line:{dash:"dot",color:"#697c73"}}]};
    }
    if (id === "2") {
      const rows = data.filter(row => +row.S === +filter.S);
      return {traces:[{type:"scattergl",mode:"markers",x:nums(rows,"Nm"),y:nums(rows,"T"),name:"Simulated dataset",
        marker:{size:9,color:nums(rows,"p_expansion"),colorscale:"Greys", reversescale:true,cmin:0,cmax:1,
          colorbar:{title:{text:"Pr(a < 1)"},tickformat:".0%"}},
        customdata:nums(rows,"p_expansion"),hovertemplate:"Nm %{x:.3g}<br>T %{y:,.0f}<br>Pr(expansion) %{customdata:.1%}<extra></extra>"}],
        x:axis("Migrants per generation (Nm)",{type:"log"}),y:axis("Island age T (generations)",{type:"log"}),title:"Expansion estimated under PSC"};
    }
    if (id === "3" || id === "S11" || id === "S10") {
      const key = id === "S10" ? "reference_per_model" : "loci";
      const rows = id === "S10" ? data : data.filter(row => row.true_model === filter.true_model);
      let traces;
      if (id === "3") {
        traces = ["beaumont","pritchard"].map((method,i) => box(method === "beaumont" ? "Beaumont" : "Pritchard",
          nums(rows,key),nums(rows,"p_rfi_"+method).map(p=>1-p),palette[i]));
      } else {
        const groups = id === "S10" ? [["RFI","RFI"],["PSC","PSC"]] : [["True","With FIS"],["False","Without FIS"]];
        traces = groups.map(([value,label],i) => {
          const group = rows.filter(row => (id === "S10" ? row.true_model : row.with_fis) === value);
          return box(label,nums(group,key),nums(group,"p_psc"),palette[i]);
        });
      }
      return {traces, x:axis(id === "S10" ? "Reference datasets per model" : "Number of loci",{type:"category"}),
        y:probability("Pr(PSC)"),title: id === "S10" ? "Reference bank sensitivity at 50 loci" : "Model probabilities by locus count",boxmode:"group"};
    }
    if (id === "4" || id === "S4") {
      const rows = data.filter(row => row.loci === filter.loci && row.true_model === filter.true_model);
      const x = nums(rows,"threshold");
      return {traces:["correct","incorrect","unassigned"].map((name,i) => line(
        name[0].toUpperCase()+name.slice(1),x,nums(rows,name),palette[i],{mode:"lines"})),
        x:axis("Posterior probability threshold k",{tickformat:".0%"}), y:probability("Fraction of simulations"),title:"Assignments by confidence threshold"};
    }
    if (id === "5") {
      const x = nums(data,"bin_center");
      return {traces:[
        {type:"bar",name:"Simulated fraction",x,y:nums(data,"observed_rfi"),marker:{color:palette[0]},
          customdata:data.map(row=>[row.rfi_count,row.psc_count]),
          hovertemplate:"Log₁₀ BF bin %{x}<br>Observed RFI %{y:.1%}<br>RFI %{customdata[0]} · PSC %{customdata[1]}<extra></extra>"},
        line("Prediction from mean odds",x,nums(data,"expected_rfi"),palette[1])],
        x:axis("Log₁₀ Bayes factor for RFI (bin center)"), y:probability("Fraction generated under RFI"),title:"Bayes factor calibration"};
    }
    if (id === "S1" || id === "S2") {
      const rows = data.filter(row=>row.parameter === filter.parameter && row.loci === filter.loci &&
        (id === "S1" || row.focal_diploids === filter.focal_diploids));
      const label = row => id === "S1" ? row.N0+" / "+row.a : row.Nm+" / "+row.T;
      const groups = rows.filter(row => row.replicate === "1");
      return {traces:[box("Posterior modes",rows.map(label),nums(rows,"posterior_mode"),palette[0]),
        line("True value",groups.map(label),nums(groups,"true_value"),palette[1],{mode:"markers",marker:{size:9,symbol:"diamond",color:palette[1]}})],
        x:axis(id==="S1" ? "N₀ / size ratio" : "Nm / T",{type:"category"}),
        y:axis("Estimated "+filter.parameter,{type:filter.parameter==="S" ? "linear" : "log"}),title:"Posterior mode by simulated scenario"};
    }
    if (id === "S3") {
      const rows = data.filter(row=>row.parameter === filter.parameter);
      return {traces:unique(rows,"hpd").flatMap((level,i)=>{
        const set=rows.filter(row=>row.hpd===level);
        const x=nums(set,"median_mode_coordinate"); const label=(100*+level)+"%";
        return [line(label,x,nums(set,"coverage"),palette[i]),
          line(label+" nominal",[x[0],x.at(-1)],[+level,+level],palette[i],
            {mode:"lines",line:{color:palette[i],dash:"dot"},showlegend:false,hoverinfo:"skip"})];
      }),x:axis(filter.parameter==="S" ? "S posterior mode" : "Log₁₀ posterior mode"),
      y:probability("Empirical coverage"),title:"Coverage across the parameter range"};
    }
    if (id === "S5" || id === "S6") {
      const x=+filter.x, y=+filter.y;
      const traces=data.groups.map(([name,values],i)=>({type:"scatter",mode:"markers",name,
        x:values.map(row=>row[x]),y:values.map(row=>row[y]),
        marker:{size:6,color:palette[i],opacity:.56}}));
      traces.push({type:"scatter",mode:"markers",name:"Observed",x:[data.observed[x]],y:[data.observed[y]],
        marker:{symbol:"circle-open",size:13,color:"#ba3723",line:{width:2}}});
      return {traces,x:axis(stats[x]),y:axis(stats[y]),title:"Simulated and observed microsatellite summaries"};
    }
    if (id === "S7" || id === "S8") {
      const rows=data.filter(row=>row.loci===filter.loci && row.panel===filter.panel);
      const traces=[1,0].map((flag,i)=>{
        const group=rows.filter(row=>+row.correct===flag);
        return {type:"scattergl",mode:"markers",name:flag ? "Correct" : "Incorrect",x:nums(group,"x_parameter"),
          y:nums(group,"y_parameter"),marker:{size:7,color:palette[i],opacity:.7}};
      });
      return {traces,x:axis(id==="S7" ? "Nm" : filter.panel,{type:"log"}),
        y:axis(id==="S7" ? "Island age T (generations)" : "Size ratio a",{type:"log"}),title:"Assignment of individual simulated datasets"};
    }
    const rows=data.filter(row=>row.loci===filter.loci);
    return {traces:[box("Simulated under RFI",rows.map(r=>r.demes+"/"+r.diploids_per_deme),nums(rows,"p_psc"),palette[0])],
      x:axis("Demes / diploid individuals per deme",{type:"category"}),y:probability("Pr(PSC)"),title:"Island model configurations"};
  }

  function openPlot(figure, controls, host, description) {
    if (!window.Plotly) {
      host.textContent="The bundled Plotly library could not load. Published and reproduction PDFs remain available in Compare figures.";
      return;
    }
    const id=figure.id;
    const data=window.FIGURE_DATA[id];
    const values={};
    controls.replaceChildren();
    description.textContent=id==="1" ? "Explore the illustrative model geometry. The published and recreated schematics are in Compare figures." : choiceView;
    function draw() {
      const {traces,x,y,title,...options}=plot(id,data,values);
      const narrow=host.clientWidth<520;
      return Plotly.react(host,traces,{
        paper_bgcolor:"#fff",plot_bgcolor:"#fff",font:{family:"system-ui, sans-serif",color:"#233a32",size:12},
        margin:{l:narrow?45:66,r:narrow?16:33,t:72,b:67},title:{text:title,x:.06,font:{size:narrow?13:16}},
        xaxis:x,yaxis:y,legend:{orientation:"h",x:0,y:1.03,font:{size:10}},
        hovermode:"closest",bargap:.12,...options
      },config);
    }
    settings(id,data).forEach(({key,label,entries})=>{
      const wrapper=document.createElement("label");
      const menu=document.createElement("select");
      wrapper.append(label,menu);
      entries.forEach(entry=>{
        const [value,text]=Array.isArray(entry)?entry:[entry,entry];
        menu.add(new Option(text,value));
      });
      values[key]=menu.value;
      menu.addEventListener("change",()=>{values[key]=menu.value; draw();});
      controls.append(wrapper);
    });
    draw();
  }

  window.AtlasPlot=openPlot;
})();
