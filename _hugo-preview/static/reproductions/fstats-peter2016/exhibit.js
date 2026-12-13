{
const f2 = (a, b) => (a - b) ** 2;
const f3 = (x, a, b) => (x - a) * (x - b);
const f4 = (a, b, c, d) => (a - b) * (c - d);
const mean = values => values.length ? values.reduce((s, v) => s + v, 0) / values.length : NaN;
const pi = (a, b) => a + b - 2 * a * b;
const varianceCorrection = (p, n) => p * (1 - p) / (n - 1);

function timeStatistics(t, [a, x, b, c], theta = 2) {
  const f2Time = (i, j) => theta * (t(i, j) - (t(i, i) + t(j, j)) / 2);
  return [
    f2Time(a, b),
    theta / 2 * (t(a, x) + t(b, x) - t(a, b) - t(x, x)),
    theta / 2 * (t(a, c) + t(x, b) - t(a, b) - t(x, c)),
    theta / 2 * (t(a, c) + t(b, x) - t(a, x) - t(b, c)),
  ];
}

function solve(matrix, rhs) {
  const a = matrix.map((row, i) => [...row, rhs[i]]);
  for (let col = 0; col < a.length; col++) {
    let pivot = col;
    for (let i = col + 1; i < a.length; i++) {
      if (Math.abs(a[i][col]) > Math.abs(a[pivot][col])) pivot = i;
    }
    if (Math.abs(a[pivot][col]) < 1e-12) throw Error("The system is singular.");
    [a[col], a[pivot]] = [a[pivot], a[col]];
    const divisor = a[col][col];
    a[col] = a[col].map(value => value / divisor);
    for (let i = 0; i < a.length; i++) {
      if (i === col) continue;
      const factor = a[i][col];
      a[i] = a[i].map((value, j) => value - factor * a[col][j]);
    }
  }
  return a.map(row => row.at(-1));
}

// A first-meeting model absorbs on meeting. The full coalescent retains
// same-deme states, allowing migration before the pair coalesces.
function pairTimes(n, rate, coalescenceRate) {
  const full = coalescenceRate !== undefined;
  const states = [];
  for (let a = 0; a < n; a++) {
    for (let b = a + (full ? 0 : 1); b < n; b++) states.push([a, b]);
  }
  const index = new Map(states.map(([a, b], i) => [a * n + b, i]));
  const key = (a,b) => Math.min(a,b) * n + Math.max(a,b);
  const matrix = states.map(([a, b], i) => {
    const row = Array(states.length).fill(0);
    if (a === b) row[i] += coalescenceRate;
    for (const [same, moving] of [[a, b], [b, a]]) {
      for (let destination = 0; destination < n; destination++) {
        if (destination === moving) continue;
        const m = rate(moving, destination);
        row[i] += m;
        const j = index.get(key(same, destination));
        if (j !== undefined) row[j] -= m;
      }
    }
    return row;
  });
  const values = solve(matrix, states.map(() => 1));
  return (a, b) => {
    const value = values[index.get(key(a,b))];
    return full ? value : n + (value ?? 0);
  };
}

function firstMeeting(n, rate) {
  return pairTimes(n, rate);
}

const modelNames = ["Panmixia", "Admixture graph", "Island model", "Hierarchical island",
  "Stepping stone", "Hierarchical stepping stone", "Serial founder"];

function structure(model, { m, alpha, pulse, split, size, step, drift, coalescence }) {
  let groups = [[0], [1], [2], [3]];
  let pair;
  if (model === 0) pair = () => 1;
  if (model === 1) {
    const survive = Math.exp(-pulse / size);
    const t = [
      [1, 1 + alpha * pulse + (1 - alpha) * split, 1 + split, 1 + split],
      [0, 1 + (size - 1) * (1 - survive) + 2 * alpha * (1 - alpha) * survive * (split - pulse),
        1 + alpha * split + (1 - alpha) * pulse,
        1 + alpha * split + (1 - alpha) * (pulse + split) / 2],
      [0, 0, 1, 1 + (pulse + split) / 2],
      [0, 0, 0, 1],
    ];
    pair = (a, b) => t[Math.min(a, b)][Math.max(a, b)];
  }
  if (model === 2) pair = firstMeeting(4, () => m);
  if (model === 3) {
    groups = [[0, 1], [2, 3], [4, 5], [6, 7]];
    pair = firstMeeting(8, (a, b) => Math.floor(a / 2) === Math.floor(b / 2) ? m * 5 : m);
  }
  if (model === 4) pair = pairTimes(4, (a, b) => Math.abs(a - b) === 1 ? m : 0, coalescence);
  if (model === 5) {
    groups = [[0, 1], [2, 3], [4], [5]];
    pair = pairTimes(6, (a, b) => Math.abs(a - b) === 1 ? m : 0, coalescence);
  }
  if (model === 6) {
    const times = groups.map((_, i) => 1 + drift * i);
    pair = (a, b) => a === b ? times[a] : times[Math.min(a, b)] + step * (3 - Math.min(a, b));
  }
  const t = (a, b) => mean(groups[a].flatMap(i => groups[b].map(j => pair(i, j))));
  return { matrix: groups.map((_, a) => groups.map((_, b) => t(a, b))),
    stats: timeStatistics(t, [0, 1, 2, 3]) };
}

function overlaps(edges, first, second) {
  return edges.map(({ name, length, paths }) => ({
    name, length,
    left: paths[first[0]] - paths[first[1]],
    right: paths[second[0]] - paths[second[1]],
  })).map(edge => ({ ...edge, contribution: edge.length * edge.left * edge.right }));
}

function regression(x, y) {
  const cx = mean(x), cy = mean(y);
  const cross = x.reduce((s, v, i) => s + (v - cx) * (y[i] - cy), 0);
  const vx = x.reduce((s, v) => s + (v - cx) ** 2, 0);
  const vy = y.reduce((s, v) => s + (v - cy) ** 2, 0);
  return vy ? cross ** 2 / (vx * vy) : NaN;
}

function quantile(sorted, p) {
  const position = (sorted.length - 1) * p;
  const i = Math.floor(position);
  return sorted[i] + (sorted[Math.ceil(position)] - sorted[i]) * (position - i);
}

function random(seed) {
  let state = seed >>> 0;
  return () => {
    state = (Math.imul(1664525, state) + 1013904223) >>> 0;
    return state / 4294967296;
  };
}

const $ = id => document.getElementById(id);
const format = (n, digits = 4) => Number.isFinite(n) ? Number(n.toFixed(digits)).toString() : "—";
const cells = (rows, tag = "td") => rows.map(r => "<tr>" + r.map(v => "<"+tag+">"+v+"</"+tag+">").join("") + "</tr>").join("");
const color = ["#146b5a", "#a95530", "#564a9e"];
// Approximate reference values digitized from the Figure 5C plot in the checkout.
const paperRatios = [
  [.0269,.0245,.0223,.0193,.0170,.0179,.0187,.0182,.0211,.0208,.0224],
  [.0222,.0219,.0202,.0166,.0161,.0190,.0165,.0166,.0213,.0183,.0208],
];

function sliders(id, items, render) {
  const container = $(id);
  container.innerHTML = items.map(([key, label, min, max, step, initial]) =>
    '<label class="field"><span>'+label+' <output>'+initial+'</output></span><input type="range" name="'+key+
    '" min="'+min+'" max="'+max+'" step="'+step+'" value="'+initial+'"></label>').join("");
  const inputs = [...container.querySelectorAll("input")];
  const update = () => {
    const result = {};
    inputs.forEach(el => {
      el.parentElement.querySelector("output").value = el.value;
      result[el.name] = el.valueAsNumber;
    });
    render(result);
  };
  container.oninput = update;
  update();
  return update;
}

function sky(canvas) {
  const { width, height } = canvas.getBoundingClientRect();
  const scale = window.devicePixelRatio || 1;
  canvas.width = Math.round(width * scale);
  canvas.height = Math.round(height * scale);
  const ctx = canvas.getContext("2d");
  ctx.scale(scale, scale);
  return { ctx, width, height };
}

function line(ctx, points, stroke, width = 2, dash = []) {
  ctx.beginPath();
  ctx.setLineDash(dash);
  ctx.strokeStyle = stroke;
  ctx.lineWidth = width;
  points.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y));
  ctx.stroke();
  ctx.setLineDash([]);
}

function dot(ctx, x, y, radius, fill) {
  ctx.beginPath();
  ctx.fillStyle = fill;
  ctx.arc(x, y, radius, 0, Math.PI * 2);
  ctx.fill();
}

const freqDefaults = [["a","Population A",0,1,.01,.18],["b","Population B",0,1,.01,.73],
  ["c","Population C",0,1,.01,.44],["d","Population D",0,1,.01,.25]];
const frequency = sliders("frequencies", freqDefaults, ({a,b,c,d}) => {
  const distances = [(f2(a,b)+f2(a,c)-f2(b,c))/2,(f2(a,d)+f2(b,c)-f2(a,c)-f2(b,d))/2];
  $("frequency-results").innerHTML = cells([
    ["F₂(A,B)", format(f2(a,b))+" = (pᴬ − pᴮ)²", "F₂(A,B)"],
    ["F₃(A;B,C)", format(f3(a,b,c))+" = (pᴬ − pᴮ)(pᴬ − pᶜ)", format(distances[0])],
    ["F₄(A,B;C,D)", format(f4(a,b,c,d))+" = (pᴬ − pᴮ)(pᶜ − pᴰ)", format(distances[1])],
  ]);
  const n = $("sample-size").valueAsNumber;
  const corrected = f2(a,b)-varianceCorrection(a,n)-varianceCorrection(b,n);
  const estimate = pi(a,b) - (pi(a,a)+pi(b,b))*n/(2*(n-1));
  $("sample-result").textContent = Number.isInteger(n) && n >= 2 ?
    "Corrected F₂ = "+format(corrected)+" · Pairwise estimate = "+format(estimate)+
    " · Corrected F₃ = "+format(f3(a,b,c)-varianceCorrection(a,n)) : "Enter an integer sample size of at least two.";
});
$("sample-size").addEventListener("input", frequency);
sliders("drift-controls", [["p","Ancestral frequency",0,1,.01,.5],["f","Coalescence probability",0,1,.01,.3]], ({p,f}) => {
  const h = 2*p*(1-p);
  $("drift-result").textContent = "H₀ = "+format(h)+" · E[Hₜ] = "+format((1-f)*h)+" · F₂ = "+format(f*h/2);
});

let pathMode = "tree";
let pathView;
const pairOptions = [['F₂(A,B)',[0,1],[0,1]],['F₃(B;A,C)',[1,0],[1,2]],
  ['F₄(A,B;C,D)',[0,1],[2,3]],['F₄(A,C;B,D)',[0,2],[1,3]]];
function pathDiagram() {
  if (!pathView) return;
  const { ctx, width:w, height:h } = sky($("path-chart"));
  const at = ([x,y]) => [x*w,y*h];
  const x = [.13,.37,.63,.87];
  const labels = pathMode === "gene" ? pathView.labels : ["A","B","C","D"];
  const treelike = [
    ["A-specific drift",[[.13,.83],[.13,.41],[.25,.41]]],
    ["B-specific drift",[[.37,.83],[.37,.41],[.25,.41]]],
    ["C-specific drift",[[.63,.83],[.63,.41],[.75,.41]]],
    ["D-specific drift",[[.87,.83],[.87,.41],[.75,.41]]],
    ["A-side internal",[[.25,.41],[.25,.24],[.75,.24],[.75,.41]]],
  ];
  const network = [
    ["A-side internal",[[.25,.41],[.25,.24],[.5,.24]]],
    ["C/D-side internal",[[.5,.24],[.75,.24],[.75,.41]]],
    treelike[0],treelike[2],treelike[3],
    ["B-specific drift",[[.37,.83],[.37,.65]]],
    ["",[[.37,.65],[.25,.41]],true],
    ["",[[.37,.65],[.75,.41]],true],
  ];
  (pathMode === "graph" ? network : treelike).forEach(([name,points,dotted])=>{
    const contribution = pathMode === "gene" ? name === "A-side internal" ? pathView.total : 0 :
      pathView.edges?.find(edge=>edge.name===name)?.contribution ?? 0;
    const stroke = contribution < 0 ? color[1] : contribution > 0 ? color[0] : "#739385";
    line(ctx,points.map(at),stroke,contribution ? 3 : 1.5,dotted ? [5,4] : []);
  });
  ctx.fillStyle = "#142620";ctx.textAlign = "center";ctx.font = "15px system-ui";
  labels.forEach((label,i) => ctx.fillText(label,x[i]*w,.95*h));
}
new ResizeObserver(pathDiagram).observe($("path-chart"));
let redrawPathControls;
function showPaths() {
  const graph = pathMode === "graph", gene = pathMode === "gene";
  const geneNames = ["F₂(AB,CD)","F₃(AB;C,D)","F₄(A,B;C,D)","F₄(A,C;B,D)"];
  $("topology-label").hidden = !gene;
  $("path-stat").innerHTML = (gene ? geneNames : pairOptions.map(row=>row[0]))
    .map((name,i)=>'<option value="'+i+'">'+name+'</option>').join("");
  $("path-stat").value = gene ? "0" : "1";
  const parameters = gene ? [["len","Internal branch",0,1,.01,.35]] :
    [["len","Internal drift",0,1,.01,.35],["tip","Terminal drift",0,1,.01,.12],
      ...(graph ? [["alpha","A-side ancestry of B",0,1,.01,.55]] : [])];
  redrawPathControls = sliders("path-controls", parameters, ({len,tip,alpha}) => {
    const stat = Number($("path-stat").value);
    const top = Number($("path-topology").value);
    const [name, left, right] = pairOptions[stat];
    let total;
    if (gene) {
      const patterns = [[1,1,0,0],[1,0,1,0],[1,0,0,1]];
      const pattern = patterns[top];
      const labelSets = [["A","B","C","D"],["A","C","B","D"],["A","D","B","C"]];
      pathView = {labels:labelSets[top]};
      const evaluate = ([a,b,c,d]) => {
        const q = (a+b)/2, correction = q*(1-q);
        return [f2(q,(c+d)/2)-correction-(c+d)/2*(1-(c+d)/2),
          f3(q,c,d)-correction, f4(a,b,c,d),f4(a,c,b,d)][stat];
      };
      total = len*evaluate(pattern);
      pathView.total = total;
      $("path-head").innerHTML = cells([["Derived alleles on one side", "Coefficient", "Length × coefficient"]],"th");
      $("path-table").innerHTML = cells(patterns.map(p => [p.join(""),format(evaluate(p)),p === pattern ? format(total) : "—"]));
      $("path-explanation").textContent = "Patterns are ordered by tips A, B, C, D. For F₂ pool AB and CD. For F₃ pool AB as the target and use C and D as the sources. The table uses distinct-chromosome corrections for the pooled samples.";
      $("path-result").textContent = ["F₂(AB,CD)","F₃(AB;C,D)","F₄(A,B;C,D)","F₄(A,C;B,D)"][stat]+" = "+format(total);
    } else {
      pathView = {};
      const ancestry = graph ? alpha : 1;
      const paths = [
        {name:"A-side internal",length:len,paths:[1,ancestry,0,0]},
        ...(graph ? [{name:"C/D-side internal",length:len,paths:[0,1-ancestry,1,1]}] : []),
        {name:"A-specific drift",length:tip,paths:[1,0,0,0]},
        {name:"B-specific drift",length:tip,paths:[0,1,0,0]},
        {name:"C-specific drift",length:tip,paths:[0,0,1,0]},
        {name:"D-specific drift",length:tip,paths:[0,0,0,1]},
      ];
      const edges = overlaps(paths,left,right);
      pathView.edges = edges;
      total = edges.reduce((sum, edge) => sum + edge.contribution, 0);
      $("path-head").innerHTML = cells([["Edge","Drift","First path","Second path","Contribution"]],"th");
      $("path-table").innerHTML = cells(edges.map(e => [e.name,format(e.length),format(e.left),format(e.right),format(e.contribution)]));
      $("path-explanation").textContent = graph ? "Each path chooses the A-side with probability α and the C/D-side with probability 1 − α. Two independent choices match on the A-side with probability α²." : "Signed path coefficients are 0, 1 or −1. Drift on edges used by both paths contributes to the product.";
      $("path-result").textContent = name+" = "+format(total);
    }
    pathDiagram();
  });
}
function selectButtons(key, select) {
  const buttons = [...document.querySelectorAll("[data-"+key+"]")];
  buttons.forEach(button => button.onclick = () => {
    buttons.forEach(el => el.setAttribute("aria-pressed",String(el === button)));
    select(button.dataset[key]);
  });
}
selectButtons("path",mode => {pathMode = mode;showPaths();});
showPaths();
$("path-stat").onchange = () => redrawPathControls();
$("path-topology").onchange = () => redrawPathControls();

const pairLabels = ["AB","AC","AD","BC","BD","CD"];
sliders("quartet-controls", pairLabels.map((pair,i) => [pair,pair,0,2,.05,[.3,.8,.8,.8,.8,.3][i]]), d => {
  const [s1,s2,s3] = [d.AB+d.CD,d.AC+d.BD,d.AD+d.BC];
  const [low,mid,high] = [s1,s2,s3].sort((a,b) => a-b);
  const valid = high-mid < 1e-9 && d.AB <= d.AC+d.BC+1e-9 && d.AC <= d.AB+d.BC+1e-9 &&
    d.BC <= d.AB+d.AC+1e-9 && [[d.AB,d.AD,d.BD],[d.AC,d.AD,d.CD],[d.BC,d.BD,d.CD]]
      .every(triple => 2*Math.max(...triple) <= triple.reduce((a,b)=>a+b,0)+1e-9);
  $("quartet-result").textContent = "Pair sums: "+[s1,s2,s3].map(n=>format(n)).join(", ")+
    " · F₄(AB;CD) = "+format((s3-s2)/2)+" · Largest-sum gap = "+format(high-mid)+
    (valid ? " · Tree internal edge = "+format((high-low)/2) : " · Distances fail the additive tree criterion.");
});
sliders("ratio-controls", [["alpha","Source 2 fraction α",0,1,.01,.35],["edge","Reference contrast",0,1,.01,.4],["offset","Outgroup contrast difference",-.3,.3,.01,0]], ({alpha,edge,offset}) => {
  const pairwise = edge*alpha;
  $("ratio-result").textContent = "F₄-ratio = "+format(edge ? (pairwise-offset)/edge : NaN)+
    " · π ratio = "+format(edge ? pairwise/edge : NaN)+(edge ? "" : " · Zero denominator");
});
sliders("abba-controls",[["abba","ABBA sites",0,100,1,35],["baba","BABA sites",0,100,1,20],
  ["total","Other sites",0,100,1,50]],({abba,baba,total})=>{
  $("abba-result").textContent="D = "+format((abba-baba)/(abba+baba))+
    " · F₄ site mean = "+format((baba-abba)/(abba+baba+total))+
    (abba+baba ? "" : " · D is undefined without discordant sites.");
});
sliders("rank-controls", [["extra","Second shared edge",0,1,.01,0]], ({extra}) => {
  $("rank-result").textContent = "Matrix [0.3, 0.3; 0.3, "+format(.3+extra)+"] · determinant "+format(.3*extra)+" · rank "+(extra ? 2 : 1);
});

const modelText = [
  "All pairs draw from one panmictic population, so all expected times are equal.",
  "B receives α from A and 1 − α from C. The calculation allows coalescence in B before the pulse and uses split minus pulse for the time that lineages can be in separate sources.",
  "Four demes exchange migrants at rate M per destination per lineage. For two lineages the meeting rate is 2M, so the unscaled contrast is 1/(2M). The paper’s M can instead be interpreted as a combined lineage rate.",
  "Four islands each contain two demes. The demonstration uses between-deme rate 5M within an island and M across islands. Under this per-lineage rate convention, the two lineages enter the same island at combined rate 4M. The cross-island expected time equals the mean within-island time plus 1/(4M).",
  "Four demes on a line exchange migrants only with immediate neighbors. P₁, Pₓ, P₂ and P₃ follow spatial order.",
  "Six demes on a line. P₁ pools demes 1 and 2, Pₓ pools 3 and 4, and P₂ and P₃ occupy demes 5 and 6.",
  "A lineage from farther along the expansion joins the nearer deme at its founding time. The model also allows the within-deme coalescence times to vary along the range."
];
$("model").innerHTML = modelNames.map((name,i)=>'<option value="'+i+'">'+name+'</option>').join("");
function showModel() {
  const model = Number($("model").value);
  const stepping = model === 4 || model === 5;
  $("meeting-label").hidden = !stepping;
  const full = stepping && $("meeting").value === "full";
  const controls = model === 1 ? [["alpha","Ancestry from P₁",0,1,.01,.25],["pulse","Pulse time",.01,.39,.01,.1],
    ["split","Time from pulse to split",.01,1,.01,.4],["size","Target population size",.1,4,.1,1]] :
    model === 6 ? [["step","Time between founders",.01,1,.01,.15],["drift","Change in within-deme time",-.3,1,.01,0]] :
    model ? [["m","Migration per lineage M",.01,.25,.01,.1], ...(full ?
      [["coalescence","Same-deme coalescence rate",.1,5,.1,1]] : [])] : [];
  sliders("model-controls",controls,settings=>{
    if (model === 1) settings.split += settings.pulse;
    const {matrix, stats} = structure(model,settings);
    $("model-result").textContent = ["F₂(P₁,P₂)","F₃(Pₓ;P₁,P₂)","F₄(P₁,Pₓ;P₂,P₃)","F₄(P₁,P₂;Pₓ,P₃)"]
      .map((label,i)=>label+" = "+format(stats[i])).join(" · ");
    $("model-explanation").textContent = modelText[model]+(stepping ? full ?
      " The full calculation includes migration after the lineages meet." :
      " The table adds a common lag equal to the number of demes to each first-meeting time." : "")+
      " Values omit the common factor θ/2.";
    $("model-table").innerHTML = cells(matrix.map((row,i)=>[["P₁","Pₓ","P₂","P₃"][i],...row.map(n=>format(n))]));
  });
}
$("model").onchange = showModel;
$("meeting").onchange = showModel;
showModel();

let dataset;
let archiveRequest = 0;
let panel = "a";
let plotState;
let csvRows;
const simText = {
  a:"Compare inverted outgroup F₃ with pairwise differences across ten divergence times. Toggle the reconstructed sequencing-error scenario or compare the curves on their original scale.",
  b:"For each mixture fraction, the box spans the first and third quartiles, with a median line and 5th-to-95th-percentile whiskers. The prediction is calculated from expected coalescence times under the published ms command.",
  c:"Compare the two ratio estimators across mixture fractions. Ratios are calculated within each replicate before averaging absolute error. Estimates outside [0,1] are retained by default."
};

function drawPlot() {
  if (!plotState) return;
  const {ctx,width:w,height:h} = sky($("simulation-chart"));
  if (w < 1 || h < 1) return;
  const {x, series, boxes, xlabel, ylabel} = plotState;
  const vals = [0, ...series.flatMap(s=>s.values), ...series.flatMap(s=>s.boxes?.flat() ?? []), ...(boxes ?? []).flat()].filter(Number.isFinite);
  const min = Math.min(...vals), max = Math.max(...vals);
  const span = max-min || 1;
  const top = 18, bottom = h-54, left = w < 460 ? 66 : 77, right = w-20;
  const low = min < 0 ? min-.06*span : 0, high = max+.06*span || 1;
  const sx = val => left + 8 + (right-left-16)*(val-x[0])/(x.at(-1)-x[0]);
  const sy = val => bottom - (bottom-top)*(val-low)/(high-low);
  ctx.font = "12px system-ui";
  ctx.textBaseline = "middle";
  for (let i=0;i<=5;i++) {
    const value = low+(high-low)*i/5;
    const y = sy(value);
    line(ctx,[[left,y],[right,y]],"#dce6db",1);
    ctx.fillStyle = "#4d6058";ctx.textAlign="right";ctx.fillText(format(value,3),left-8,y);
  }
  if (low < 0) line(ctx,[[left,sy(0)],[right,sy(0)]],"#8b9a90",1,[5,3]);
  for (const [i,value] of x.entries()) {
    if (i % Math.ceil(x.length/(w < 460 ? 5 : 8)) && i !== x.length-1) continue;
    ctx.fillStyle="#4d6058";ctx.textAlign="center";ctx.fillText(format(value,3),sx(value),bottom+15);
  }
  ctx.textAlign="center";ctx.fillText(xlabel,(left+right)/2,h-14);
  ctx.save();ctx.translate(13,(bottom+top)/2);ctx.rotate(-Math.PI/2);ctx.fillText(ylabel,0,0);ctx.restore();
  function drawBoxes(stats, stroke, offset, fraction) {
    const half = Math.min(10,(right-left)/x.length*fraction);
    stats.forEach(([l,q1,mid,q3,u], i)=>{
      if (!Number.isFinite(mid)) return;
      const px = sx(x[i])+offset, y1=sy(q1), y3=sy(q3);
      line(ctx,[[px,sy(l)],[px,sy(u)]],stroke,1);
      ctx.fillStyle="#ffffff";ctx.fillRect(px-half,y3,2*half,y1-y3);
      ctx.strokeStyle=stroke;ctx.lineWidth=1;ctx.strokeRect(px-half,y3,2*half,y1-y3);
      line(ctx,[[px-half,sy(mid)],[px+half,sy(mid)]],stroke,2);
    });
  }
  if (boxes) drawBoxes(boxes,color[0],0,.32);
  for (const {values,stroke,boxes:seriesBoxes,offset,dash} of series) {
    if (seriesBoxes) { drawBoxes(seriesBoxes,stroke,offset,.16); continue; }
    let segment=[];
    values.forEach((value,i)=>{
      if (Number.isFinite(value)) segment.push([sx(x[i]),sy(value)]);
      else {line(ctx,segment,stroke,2,dash);segment=[];}
    });
    line(ctx,segment,stroke,2,dash);
    if (!dash) values.forEach((v,i)=>{if(Number.isFinite(v))dot(ctx,sx(x[i]),sy(v),3.2,stroke);});
  }
}
new ResizeObserver(drawPlot).observe($("simulation-chart"));

function optionsHtml(count, defaults) {
  const choices = panel === "a" ?
    '<label class="field">Observation model <select id="sim-option"><option value="errors">With sequencing errors</option><option value="clean">Clean genotypes</option></select></label><label class="field">Plot scale <select id="sim-scale"><option value="scaled">Anchor at first split and rescale</option><option value="raw">Raw sums across sites</option></select></label>' :
    panel === "b" ? '<label class="field">F₃ normalization <select id="sim-option"><option value="site">Per segregating site</option><option value="sum">Sum across sites</option></select></label>' :
    '<label class="field">Outgroup for F₄ ratio <select id="sim-option"><option value="0">Population 5</option><option value="2">Population 6 (one chromosome)</option></select></label><label class="field">Out-of-range ratio estimates <select id="sim-scale"><option value="raw">Retain raw estimates</option><option value="clipped">Clip to [0,1]</option></select></label><label class="field">Original Figure 5C reference <select id="sim-reference"><option value="hide">Hide digitized curves</option><option value="show">Overlay digitized curves</option></select></label>';
  return choices + '<label class="field">Replicates used <input id="rep-count" type="number" min="1" max="'+count+'" value="'+count+'"></label>'+
    '<label class="field">Subset seed <input id="subset-seed" type="number" min="0" max="4294967295" value="'+defaults+'"></label>';
}

function updateSimulation() {
  const max = panel === "a" ? dataset.replicatesA : dataset.replicatesBC;
  const count = Math.max(1,Math.min(max,Math.trunc($("rep-count").valueAsNumber)||1));
  const randomValue = random($("subset-seed").valueAsNumber);
  const eligible = Array.from({length:max}, (_,i)=>i);
  for(let i=0;i<count && count<max;i++){
    const j=i+Math.floor(randomValue()*(max-i));
    [eligible[i],eligible[j]]=[eligible[j],eligible[i]];
  }
  const chosen = eligible.slice(0,count);
  const option = $("sim-option").value;
  const scale = $("sim-scale")?.value;
  const legend=[];
  const series=[];
  const add = (name, values, stroke) => {series.push({values,stroke});legend.push([name,stroke]);};
  let x, boxes, header, rows, status, ylabel;
  if (panel === "a") {
    x = dataset.a.times;
    const values = x.map((_,i) => [0,1].map(j => mean(chosen.map(rep=>dataset.a[option][rep][i][j]))));
    const fs = values.map(row=>-row[0]), ps = values.map(row=>row[1]);
    const summarize=(values,anchor,range)=>values.map(sample=>{
      const ordered=sample.map(value=>(value-anchor)/range).sort((a,b)=>a-b);
      return [.05,.25,.5,.75,.95].map(p=>quantile(ordered,p));
    });
    const scaled = scale === "scaled";
    const anchors = scaled ? [fs[0],ps[0]] : [0,0];
    const ranges = scaled ? [fs,ps].map(v=>Math.max(...v)-Math.min(...v)||1) : [1,1];
    const stats = [0,1].map(j=>summarize(x.map((_,i)=>chosen.map(rep=>dataset.a[option][rep][i][j]*(j===0?-1:1))),anchors[j],ranges[j]));
    add("Inverted outgroup F₃",stats[0].map(v=>v[2]),color[1]);
    add("Pairwise differences π",stats[1].map(v=>v[2]),color[0]);
    series.forEach((s,i)=>{s.boxes=stats[i];s.offset=i===0?-5:5;});
    const labels=["5th percentile","Q1","median","Q3","95th percentile"];
    header = ["Split time",...labels.map(v=>"Inverted F₃ "+v),...labels.map(v=>"π "+v),"Mean raw F₃","Mean raw π"];
    rows = x.map((t,i)=>[t,...stats[0][i],...stats[1][i],...values[i]]);
    status = "R² with divergence time · outgroup F₃ "+format(regression(x,fs),3)+" · pairwise π "+format(regression(x,ps),3)+
      ". Published R² values were 0.73 and 0.90, respectively.";
    ylabel = scaled ? "Scaled distance" : "Sum across sites";
  }
  if (panel === "b") {
    x = dataset.b.map(r=>r.alpha);
    boxes=[];const predicted=[],means=[];
    dataset.b.forEach(row=>{
      const all=chosen.map(i=>row.values[i]);
      const values=all.map(([f,n])=>option==="site" ? n ? f/n : NaN : f).filter(Number.isFinite).sort((a,b)=>a-b);
      boxes.push([.05,.25,.50,.75,.95].map(p=>quantile(values,p)));
      means.push(mean(values));
      predicted.push(option==="site" ? row.expectedSum/mean(all.map(v=>v[1])) : row.expectedSum);
    });
    legend.push(["Simulated F₃",color[0]]);
    add("Predicted F₃",predicted,color[2]);
    header=["Mixture α","5th percentile","Q1","Median","Q3","95th percentile","Mean","Prediction"];
    rows=x.map((value,i)=>[value,...boxes[i],means[i],predicted[i]]);
    const rmse = Math.sqrt(mean(means.map((v,i)=>(v-predicted[i])**2).filter(Number.isFinite)));
    status = "RMSE of replicate means against prediction = "+format(rmse,6)+". Prediction first turns negative on the grid at α = "+format(x[predicted.findIndex(v=>v<0)])+".";
    ylabel = option==="site" ? "F₃ per segregating site" : "Summed F₃";
  }
  if (panel === "c") {
    x=dataset.c.map(r=>r.alpha);
    const calculate=(row,j)=>{
      const available=chosen.map(i=>row.values[i][j]).filter(Number.isFinite);
      const errors=available.map(v=>Math.abs(row.alpha-(scale==="clipped" ? Math.max(0,Math.min(1,v)) : v)));
      return [mean(errors),available.length];
    };
    const result=dataset.c.map(row=>[...calculate(row,Number(option)),...calculate(row,1)]);
    add("F₄ ratio",result.map(r=>r[0]),color[1]);add("Ratio of pairwise differences",result.map(r=>r[2]),color[0]);
    header=["Mixture α","F₄ ratio MAE","F₄ valid replicates","π ratio MAE","π valid replicates"];
    rows=x.map((value,i)=>[value,...result[i]]);
    if ($("sim-reference").value === "show") {
      add("Original F₄ ratio (digitized)",paperRatios[0],"#bd8c68");
      add("Original π ratio (digitized)",paperRatios[1],"#7c8a81");
      series.slice(-2).forEach(entry=>entry.dash=[4,4]);
      header.push("Digitized original F₄ ratio MAE","Digitized original π ratio MAE");
      rows.forEach((row,i)=>row.push(paperRatios[0][i],paperRatios[1][i]));
    }
    const omitted = result.map(r=>count*2-r[1]-r[3]).reduce((a,b)=>a+b,0);
    status="Mean of grid-point MAEs · F₄ ratio "+format(mean(result.map(r=>r[0])))+" · π ratio "+format(mean(result.map(r=>r[2])))+
      ". "+omitted+" undefined ratio estimates omitted.";
    ylabel="Mean absolute error";
  }
  $("legend").replaceChildren(...legend.map(([name,stroke])=>{
    const entry=document.createElement("span");
    entry.style.setProperty("--series",stroke);entry.textContent=name;return entry;
  }));
  $("sim-result").textContent=status;
  $("sim-table").innerHTML="<thead>"+cells([header],"th")+"</thead><tbody>"+cells(rows.map(r=>r.map(v=>format(v,6))))+"</tbody>";
  csvRows=[header,...rows];
  plotState={x,series,boxes,xlabel:panel==="a" ? "Divergence time (4N generations)" : "Mixture fraction α",ylabel};
  drawPlot();
}
function showSimulation() {
  if (!dataset) return;
  $("sim-description").textContent=simText[panel];
  const n=panel==="a"?dataset.replicatesA:dataset.replicatesBC;
  $("dataset").textContent="msprime "+dataset.msprime+" · simulation seed "+dataset.seed+" · "+n+
    (panel==="a" ? " replicates · maximum sequencing error "+dataset.errorMax : " replicates per mixture fraction")+
    (panel==="c" ? " · "+(dataset.regionsC??1)+" regions per replicate" : "");
  $("sim-controls").innerHTML=optionsHtml(n,dataset.seed);
  $("sim-controls").oninput=updateSimulation;
  $("sim-command").textContent="ms "+dataset.commands["abc".indexOf(panel)].replace("{n}",panel==="c" ? n*(dataset.regionsC??1) : n).replace("{alpha}","$ALPHA");
  $("reset").disabled=false;
  $("download").disabled=false;
  updateSimulation();
}
selectButtons("panel", selected=>{panel=selected;showSimulation();});
$("reset").onclick=showSimulation;
$("download").onclick=()=>{
  const url=URL.createObjectURL(new Blob([csvRows.map(row=>row.map(v=>typeof v==="number"&&!Number.isFinite(v)?"":v).join(",")).join("\n")+"\n"],{type:"text/csv"}));
  const a=document.createElement("a");a.href=url;a.download="peter-2016-figure-5"+panel+".csv";a.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
};
function loadDataset(data) {
  const n=data?.replicatesA, m=data?.replicatesBC;
  const vector=(r,k)=>Array.isArray(r)&&r.length===k&&r.every(v=>v===null||Number.isFinite(v));
  const panelRows=(rows, length, cols)=>Array.isArray(rows)&&rows.length===length&&
    rows.every(r=>Number.isFinite(r.alpha)&&Array.isArray(r.values)&&r.values.length===m&&r.values.every(v=>vector(v,cols)));
  if(!Number.isInteger(n)||n<1||!Number.isInteger(m)||m<1||!vector(data.a?.times,10)||
     ![data.a.clean,data.a.errors].every(rows=>Array.isArray(rows)&&rows.length===n&&rows.every(r=>Array.isArray(r)&&r.length===10&&r.every(v=>vector(v,2))))||
     !panelRows(data.b,21,2)||!data.b.every(r=>Number.isFinite(r.expectedSum))||!panelRows(data.c,11,3)||
     !Array.isArray(data.commands)||data.commands.length!==3||!data.commands.every(c=>typeof c==="string")) throw Error("The file does not match the Figure 5 dataset format.");
  dataset=data;showSimulation();
}
async function loadArchive() {
  const request=++archiveRequest;
  const file=$("archive").value==="single"?"figure5.json":"figure5-pooled.json";
  try {
    const embedded=globalThis.figureArchives?.[file];
    const response=embedded ? null : await fetch(file);
    if(response && !response.ok)throw Error("Bundled dataset unavailable");
    const data=embedded ?? await response.json();
    if(request===archiveRequest)loadDataset(data);
  }catch(error){if(request===archiveRequest)$("sim-result").textContent=error.message+".";}
}
$("archive").onchange=loadArchive;
loadArchive();
$("load-data").onchange=async event=>{
  const [file]=event.target.files;if(!file)return;
  try{++archiveRequest;loadDataset(JSON.parse(await file.text()));$("run-status").textContent="Loaded "+file.name+".";}
  catch(error){$("run-status").textContent=error.message;}
};
let localRunner=false;
if (location.protocol !== "file:") fetch("api/runner").then(async r=>{
  if (!r.ok || !(r.headers.get("content-type")??"").includes("application/json")) return;
  localRunner=Boolean((await r.json()).available);
  if(localRunner)$("run-status").textContent="Local simulation runner is available.";
}).catch(()=>{});
$("run-form").onsubmit=async event=>{
  event.preventDefault();
  if (!localRunner) {
    $("run-status").textContent="Start the local Python server with python serve.py, or load JSON from python reproduce.py.";
    return;
  }
  $("run-button").disabled=true;
  $("run-status").textContent="Generating coalescent replicates. Full runs can take a few minutes.";
  try{
    const query=new URLSearchParams(new FormData(event.target));
    const response=await fetch("api/run",{method:"POST",body:query});
    const result=await response.json();
    if(!response.ok)throw Error(result.error);
    ++archiveRequest;
    loadDataset(result);
    $("run-status").textContent="Simulation complete. The plots now use the new dataset.";
  }catch(error){$("run-status").textContent=error.message;}
  finally{$("run-button").disabled=false;}
};

const audit = [
  ["Equation 16 · repeated subscript", "The within-population terms are T₁₁ and T₂₂. Using T₁₂ in the second term makes the expression asymmetric in its two population labels and contradicts Equations 14 and 17."],
  ["Page 1490 · reversed indicator", "The squared difference of two binary allele indicators is 1 for different alleles and 0 for identical alleles. The prose reverses those cases."],
  ["Page 1492 · F₃ paths", "For F₃(X;1,2), overlap the X-to-1 path with the X-to-2 path. The prose names X-to-1 twice."],
  ["Page 1493 · F₄ permutation identity", "The correct identity is F₄(12;34) + F₄(14;23) = F₄(13;24). For frequencies (0, 0.25, 0.5, 0.75), the three terms on the printed left and right sides are 0.0625, 0.25 and 0.1875. Putting 0.25 on the right restores the identity."],
  ["Equation 26 · four-point quantifier", "When ties count, AB + CD ≤ min(AC + BD, AD + BC) is the inequality for a suitable ordering of the tips, together with equality of the two larger sums. Requiring that inequality for every ordering would force all three sums to be equal."],
  ["Page 1495 · rank bound needs disjoint contrasts", "Including overlapping pairs in the full F₄ matrix introduces terminal drift. For a star with four equal terminal edges, the Gram matrix of three contrasts against one base population has diagonal 2 and off-diagonal 1 in units of terminal drift, giving rank 3 even though the tree has no internal edge. The interactive rank example uses disjoint contrast sets."],
  ["Equations 29–31 · source labels", "With the published numerator X − 1 and denominator 2 − 1, α is the contribution from source 2. The equation holds because pₓ − p₁ = α(p₂ − p₁) in expectation in the reference contrast. The adjacent prose assigns α to source 1."],
  ["Equation 32 · island recursion", "Solving the printed recursion gives E[T₁₂] = E[T₁₁] + 1/M = D + 1/M. The displayed solution uses 1 in place of D. Their difference remains 1/M under the equation’s migration rate convention."],
  ["Equations 33–34 · time spent in separate sources", "If tᵣ is the split time measured from the present and t₁ is the pulse time, lineages assigned to separate sources spend tᵣ − t₁ in separate populations. The exact constant-size expression uses that interval in the negative term. Using tᵣ alone is an approximation for a recent pulse."],
  ["Page 1496 · admixture F₄ signs", "The coalescence-time contrast written for F₄(P₁,Pₓ;P₂,P₃) has the opposite sign to Equation 24c. Keeping that printed argument order gives (1 − α)(t₁ − t₂) under the stated graph."],
  ["Figure 7 · stepping-stone contrasts", "For P₁–Pₓ–P₂–P₃ in spatial order, the first-meeting equations yield F₃ = 2/(7M) and F₄(P₁,Pₓ;P₂,P₃) = −1/(7M). Pooling {1,2}, {3,4}, {5}, {6} on the six-deme line yields F₃ = −17/(90M) and F₄ = −14/(55M), using per-lineage, per-neighbor M and omitting θ/2."],
  ["Page 1497 · finite-line coalescence", "Nearest-neighbor migration is symmetric, but a boundary deme and an interior deme have different expected coalescence times for same-deme samples under the full process. For four demes at M = 0.1 and coalescence rate 1, those expectations are about 3.07 and 4.93, respectively. Switching to the full coalescent in the model explorer shows how the contrast changes."],
  ["Figure S1 · same-side path probability", "Both paths take the α edge with probability α² and both take the other edge with probability (1 − α)². The caption associates α² with the right edge after assigning α to the left."],
  ["Figure 5 · reconstruction choices", "The B/C commands request 100 replicates and the prose specifies 200. The rerun uses 200, seed 2016, and msprime’s ms-compatible engine. A uses a fixed, seeded vector of per-population error probabilities. Existing calls flip independently and extra singleton counts are Poisson with mean equal to each chromosome’s assigned error probability per replicate. The published rate vector and singleton procedure are unavailable here. C uses populations 1, 2, 3, 4, and 5 as reference, α source, target, alternate source, and outgroup. Population 6 is available as an alternative outgroup."],
  ["Figure 5 · observed differences", "With the reconstructed errors in A, pairwise differences correlate less strongly with divergence time than inverted outgroup F₃. In C, single-replicate raw ratios are sensitive to small denominators and give much larger mean absolute errors than the published plot. B recovers the predicted transition to negative F₃ between 0.05 and 0.075. Pooling 100 C regions per estimate with 24 datasets per fraction gives mean absolute errors of 0.0207 and 0.0186 across the grid, close to the published scale. This supports pooling as a plausible interpretation of the Methods."],
];
$("audit-items").replaceChildren(...audit.map(([title,body])=>{
  const article=document.createElement("article");
  const heading=document.createElement("h3"), paragraph=document.createElement("p");
  heading.textContent=title;paragraph.textContent=body;article.append(heading,paragraph);return article;
}));

}
