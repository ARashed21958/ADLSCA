// ADLSCA site. Uno numbers are copied exactly from the Uno v1.0 Technical Report;
// bank numbers are copied exactly from the ADLSCA v4.9.3 Report.

// ---------- Uno held-out results, seeds 8007-8009 (Section 1 of the Uno report) ----------
const UNO_ARMS = [
  { name: "Plain Qwen2.5-0.5B", color: "#a9b4c4" },
  { name: "Uno v1.0 (mean of 3 seeds)", color: "#24598f" },
];
// v = bar height in percent (null = not measured), t = text shown
const UNO_METRICS = [
  { name: "Taught fact, exact wording",              short: "Exact",       values: [{v: 2,  t: "about 2%"}, {v: 96, t: "96%"}], rest: ["97%", "93%", "97%"] },
  { name: "Taught fact, reworded",                   short: "Reworded",    values: [{v: 1,  t: "about 1%"}, {v: 86, t: "86%"}], rest: ["86%", "79%", "93%"] },
  { name: "Taught fact, natural question",           short: "Question",    values: [{v: null, t: "not measured"}, {v: 68, t: "68%"}], rest: ["76%", "82%", "47%"] },
  { name: "Untaught fact, same style (should fail)", short: "Untaught",    values: [{v: 0,  t: "0%"},       {v: 2,  t: "2%"}],  rest: ["4%", "2%", "0%"] },
  { name: "Real knowledge, statement form (20)",     short: "Real stmt",   values: [{v: 90, t: "90%"},      {v: 90, t: "90%"}], rest: ["90%", "90%", "90%"] },
  { name: "Real knowledge, question form (10)",      short: "Real quest.", values: [{v: 80, t: "80%"},      {v: 80, t: "80%"}], rest: ["80%", "80%", "80%"] },
];

// ---------- Slot bank vs. flat search, seeds 8010-8015 (Section 4 of the Uno report) ----------
const FLAT_ARMS = [
  { name: "Slot bank (Uno v1.0)", color: "#24598f" },
  { name: "Flat search (v1.1)",   color: "#a9b4c4" },
];
const FLAT_METRICS = [
  { name: "Taught fact, exact wording",                  short: "Exact",      values: [{v: 97.2, t: "97.2%"}, {v: 99.3, t: "99.3%"}] },
  { name: "Taught fact, reworded",                       short: "Reworded",   values: [{v: 91.4, t: "91.4%"}, {v: 97.2, t: "97.2%"}] },
  { name: "Taught fact, natural question",               short: "Question",   values: [{v: 57.2, t: "57.2%"}, {v: 72.2, t: "72.2%"}] },
  { name: "Right fact among the 3 retrieved, questions", short: "Fact found", values: [{v: 77.3, t: "77.3%"}, {v: 97.9, t: "97.9%"}] },
];

// ---------- Bank held-out results, seeds 8000-8015 (Section 4 of the v4.9.3 report) ----------
const ARMS = [
  { name: "Oracle",              color: "#a9b4c4" },
  { name: "v4.6 snapshots",      color: "#cdd4de" },
  { name: "v4.9.2 adapter",      color: "#6f7c90" },
  { name: "Final bank (v4.9.3)", color: "#24598f" },
];
const METRICS = [
  { name: "Overall",                       short: "Overall",      values: ["0.834", "0.833", "0.697", "0.638"] },
  { name: "After return (first 30 steps)", short: "After return", values: ["0.361", "0.411", "0.667", "0.440"] },
  { name: "First visits",                  short: "First visits", values: ["0.997", "0.988", "1.075", "0.997"] },
  { name: "Novel D",                       short: "Novel D",      values: ["1.483", "1.308", "1.149", "0.924"] },
  { name: "D on return",                   short: "D on return",  values: ["0.410", "0.404", "0.786", "0.437"] },
];

// ---------- Uno v1.2 on CounterFact, held-out edits 12000-13999 (Section 5 of the v1.2 report) ----------
const CF_ARMS = [
{ name: "Plain Qwen2.5-0.5B", color: "#a9b4c4" },
{ name: "Uno v1.1", color: "#6f7c90" },
{ name: "Uno v1.2 (bench gate)", color: "#7fa6cf" },
{ name: "Uno v1.2 (handwritten gate)", color: "#24598f" },
];
const CF_METRICS = [
{ name: "CounterFact efficacy (new fact recalled)", short: "Efficacy", values: [{v: 19.5, t: "19.5%"}, {v: 94.6, t: "94.6%"}, {v: 98.1, t: "98.1%"}, {v: 98.9, t: "98.9%"}] },
{ name: "CounterFact paraphrase (reworded fact)", short: "Paraphrase", values: [{v: 23.4, t: "23.4%"}, {v: 23.5, t: "23.5%"}, {v: 62.1, t: "62.1%"}, {v: 82.1, t: "82.1%"}] },
{ name: "CounterFact neighbourhood (unrelated prompts)", short: "Neighbours", values: [{v: 78.0, t: "78.0%"}, {v: 77.7, t: "77.7%"}, {v: 75.7, t: "75.7%"}, {v: 72.7, t: "72.7%"}] },
{ name: "CounterFact score (harmonic mean)", short: "Score", values: [{v: 28.1, t: "28.1%"}, {v: 45.5, t: "45.5%"}, {v: 75.9, t: "75.9%"}, {v: 83.2, t: "83.2%"}] },
];
const ZSRE_ROWS = [
["zsRE efficacy (new fact)", "27.8%", "96.4%", "93.5%", "93.5%"],
["zsRE paraphrase (reworded)", "27.0%", "77.1%", "77.9%", "77.9%"],
["zsRE specificity (unrelated)", "30.6%", "30.6%", "30.6%", "30.6%"],
];

// ---------- Timeline (newest first) ----------
// "pdf: null" shows "Report coming soon". Add a path such as "reports/ADLSCA_v4.6_Report.pdf" when a rewritten report is ready.
const TIMELINE = [
{
version: "Uno v1.3.2 (Nightingale)",
title: "Nightingale: the better base of First Light",
tag: "Current", kind: "final",
summary: "This is the Nightingale, the sub-level of First Light and its better base. It changes only the chat memory: episodes keep just the user's own words (the bot's made-up answers used to come back as memories), a correction replaces the old fact through a new forget(), and the encoder and the answer step share one copy of the model. Retrieval, the gate and every benchmark are unchanged from v1.3.",
numbers: [
"Chat test (seeds 8110-8114): stated facts recalled after a restart 86.7% (v1.3 80.0%, plain 0%)",
"Corrections: new name given 80% (v1.3 20%), old name gone 100% (v1.3 40%)",
"Real questions answered 85.0% (v1.3 90.0%, plain 87.5%); rules 100%, 5 of 5 stopped",
"Benchmarks unchanged: CounterFact score 83.2%, zsRE new facts 93.5%",
"Still open: earlier chat questions not recalled (0 of 5); a correction only catches a new last word",
"Small test: 5 seeds, 6 facts each; v1.3 scored 80% here against 50% earlier, so part of the gain is the chat front end",
],
pdf: "reports/ADLSCA_Uno_Nightingale_Technical_Report.pdf",
},
{
version: "Uno v1.3 (First Light)",
title: "First Light: memory around the bank",
tag: "Report",
summary: "This is level 1, First Light, the base of the first stage. Retrieval, the gate and the answer step are unchanged from v1.2; v1.3 adds memory around them, following how I think of the brain: a short-term memory of the last 6 messages that moves into the bank every 6, rules that apply until their stop word, and saving and loading. Chat memories are kept as episodes, apart from stated facts.",
numbers: [
"Benchmarks unchanged from v1.2: CounterFact score 83.2%, zsRE new facts 93.5%",
"First chat test (seeds 8105-8109): stated facts recalled after a restart 50.0% (plain 0.0%), real questions 95.0% (plain 87.5%), rules 100%",
"Still open: half of chat facts missed, earlier chat questions not recalled (0 of 5), corrections do not replace old facts yet",
"Tested by a scripted chat on a 0.5B chat model, not on a standard benchmark",
],
pdf: "reports/ADLSCA_Uno_First_Light_Technical_Report.pdf",
},
{
version: "Uno v1.2",
title: "Keys that know who a fact is about",
tag: "Report",
summary: "Same memory and gate as v1.1, but each key now joins what is said with who it is about. Reworded facts finally reach the memory, which was the weak spot on CounterFact. I froze the settings before the held-out run and ran each batch once.",
numbers: [
"CounterFact score 83.2% (handwritten gate) and 75.9% (bench gate), against 45.5% for v1.1 and 28.1% for the plain model",
"zsRE: new facts 93.5%, reworded 77.9%, unrelated prompts exactly as the plain model answers them",
"Held-out edits 12000-13999, 4 batches of 500, 0.5B model, so not comparable to published results from larger models",
"Invented-facts numbers are still v1.1 (v1.2 tied it on the development seed only)",
],
pdf: "reports/ADLSCA_Uno_v1.2_Technical_Report.pdf",
},
{
    version: "Uno v1.1",
    title: "Flat search replaces the closest slot",
    tag: "Report",  summary: "Same keys, gate and prompts as v1.0, but the 3 facts now come from all stored facts. I changed it because flat search did as well or better than my slots on every seed.",
    numbers: [
      "Exact wording 99%, reworded 97%, natural question 72% (seeds 8010-8015)",
      "Real knowledge unchanged: 90% statements, 80% questions",
      "From the flat-search arm of the comparison; no separate v1.1 run",
    ],
    pdf: "reports/ADLSCA_Uno_v1.1_Technical_Report.pdf",
  },
  {
    version: "Uno v1.0",
    title: "A memory bank on a language model",
    tag: "Report",
    summary: "Uno puts the memory bank on top of a language model, Qwen2.5-0.5B. Text becomes a key, and the bank sorts the keys into slots on its own. A gate then decides: if the question is close to something stored, the model answers from the 3 nearest stored facts. If not, the plain model answers alone, so what it already knows is untouched.",
    numbers: [
      "Taught fact, exact wording: 96% (plain model about 2%)",
      "Taught fact, reworded: 86%",
      "Taught fact, natural question: 68% (47-82% across seeds)",
      "Real knowledge unchanged: 90% statements, 80% questions (all 3 seeds)",
      "Invented facts, one task, 3 held-out seeds (8007-8009)",
      "Follow-up (8010-8015): flat search matched or beat the slots on every seed",
    ],
    pdf: "reports/ADLSCA_Uno_v1.0_Technical_Report.pdf",
  },
  {
    version: "v4.9.3",
    title: "Final memory design: the keyed memory bank",
    tag: "Memory bank",
    summary: "A plain keyed memory bank. Each slot stores a key and a copy of the output head. Slots with keys close to the current input get more say in the prediction, and the slots that were used learn a little after the answer is revealed. Every add-on I tried on top of it tied or lost.",
    numbers: [
      "Overall: 0.638 of the baseline (held-out seeds 8000-8015, better on 16 of 16)",
      "After return (first 30 steps): 0.440",
      "Novel group D: 0.924",
    ],
    pdf: "reports/ADLSCA_v4.9.3_Report.pdf",
  },
  {
    version: "v4.8 – v4.9.2",
    title: "From saved snapshots to key-value slots",
    tag: "Report",
    summary: "These versions replaced saved network snapshots with key-value memory slots, plus a class prior and a counterfactual gate. Later testing showed the prior and the gate hurt, so they were removed in v4.9.3.",
    numbers: [
      "v4.9.2 adapter in the v4.9.3 held-out comparison: 0.697 overall, 0.667 after return",
    ],
    pdf: null,
  },
  {
    version: "v4.6",
    title: "Snapshot restoring",
    tag: "Report",
    summary: "v4.6 saved and restored snapshots of the network's top layers when an old situation returned. It recovers quickly after a return, but it forces old weights back into the network.",
    numbers: [
      "v4.6 snapshots in the v4.9.3 held-out comparison: 0.833 overall, 0.411 after return",
    ],
    pdf: null,
  },
  {
    version: "v2.2",
    title: "Technical report",
    tag: "Report",
    summary: "I expected v2.2 to work like v1.1, only bigger, on real MNIST digits. Restore helped, but the blend lost overall, and my equations were too sensitive to pick when to save a memory. A plain schedule beat them.",
    numbers: ["Restore: 0.93 overall","0.73 after a return (16 held-out seeds)"],
    pdf: "reports/ADLSCA_v2.2_Report.pdf",
  },
  {
    version: "v1.1",
    title: "NN2 Handshake",
    tag: "Report",
    summary: "v1.1 changed the test to filling in missing numbers in a sequence. Instead of restoring one snapshot, it scored every memory by relevance and blended the top three. It helped, but only on 8 seeds.",
    numbers: ["Relevance blend: 0.92 overall, 0.79 after a return (8 seeds)"],
    pdf: "reports/ADLSCA_v1.1_Report.pdf",
  },
  {
    version: "v1.0",
    title: "The first memory system",
    tag: "Start",
    summary: "Version 1.0 was my system built fully on my own math. It compared the network's prediction with the true answer, and used that gap as a surprise signal to decide when to save a memory. When an old situation came back, it restored the matching memory. It worked on four tiny curve tasks across ten seeds, even though the test was very small.",
    numbers: ["All tasks improved in all four task orders, across 10 seeds"],
    pdf: "reports/ADLSCA_v1.0_Report.pdf",
  },
];


// ---------- Charts ----------
// cfg: { hostId, tipId, legendId, arms, groups:[{label, aria, bars:[{v, t, label}]}], yMax, ticks, fmtTick, baseline, tipUnit }
function buildChart(cfg) {
  const host = document.getElementById(cfg.hostId);
  const tip = document.getElementById(cfg.tipId);
  const card = host.closest(".card");
  const NS = "http://www.w3.org/2000/svg";
  document.getElementById(cfg.legendId).innerHTML =
    cfg.arms.map(a => `<span><i style="background:${a.color}"></i>${a.name}</span>`).join("");

  const W = 900, H = 340, L = 44, R = 12, T = 16, B = 40;
  const pw = W - L - R, ph = H - T - B, yMax = cfg.yMax;
  const y = v => T + ph - (v / yMax) * ph;

  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const el = (tag, attrs, text) => {
    const n = document.createElementNS(NS, tag);
    for (const k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    svg.appendChild(n);
    return n;
  };

  cfg.ticks.forEach(t => {
    el("line", { x1: L, x2: W - R, y1: y(t), y2: y(t), stroke: "#e3e8ef" });
    el("text", { x: L - 8, y: y(t) + 4, "font-size": 12, fill: "#5a6678", "text-anchor": "end" }, cfg.fmtTick(t));
  });

  const n = cfg.arms.length;
  const gw = pw / cfg.groups.length, bw = Math.min(34, (gw * 0.78) / n);
  const bars = [];
  cfg.groups.forEach((g, gi) => {
    const cx = L + gw * (gi + 0.5), x0 = cx - (bw * n) / 2;
    g.bars.forEach((b, ai) => {
      if (b.v == null) {
        el("text", { x: x0 + ai * bw + (bw - 3) / 2, y: y(0) - 6, "font-size": 11, fill: "#8793a5", "text-anchor": "middle" }, "n/a");
        return;
      }
      const r = el("rect", {
        class: "bar", x: x0 + ai * bw, y: y(b.v), width: bw - 3, height: Math.max(1, y(0) - y(b.v)),
        fill: cfg.arms[ai].color, rx: 2, tabindex: 0,
        "aria-label": `${g.aria}, ${cfg.arms[ai].name}: ${b.t}`,
      });
      r.dataset.metric = g.aria; r.dataset.arm = cfg.arms[ai].name; r.dataset.value = b.t;
      bars.push(r);
    });
    el("text", { x: cx, y: H - B + 22, "font-size": 13.5, fill: "#16202c", "text-anchor": "middle" }, g.label);
  });

  if (cfg.baseline != null) {
    el("line", { x1: L, x2: W - R, y1: y(cfg.baseline), y2: y(cfg.baseline), stroke: "#c0392b", "stroke-dasharray": "5 4", "stroke-width": 1.4 });
    el("text", { x: W - R, y: y(cfg.baseline) - 6, "font-size": 12, fill: "#c0392b", "text-anchor": "end" }, "baseline = 1.0");
  }
  el("line", { x1: L, x2: W - R, y1: y(0), y2: y(0), stroke: "#8793a5" });
  host.appendChild(svg);

  const show = r => {
    bars.forEach(b => b.classList.toggle("active", b === r));
    host.classList.add("hovering");
    tip.innerHTML = `${r.dataset.metric}<br>${r.dataset.arm}: <b>${r.dataset.value}</b>`;
    tip.hidden = false;
    const rb = r.getBoundingClientRect(), cb = card.getBoundingClientRect();
    tip.style.left = (rb.left - cb.left + rb.width / 2) + "px";
    tip.style.top = (rb.top - cb.top - 8) + "px";
  };
  const hide = () => { host.classList.remove("hovering"); bars.forEach(b => b.classList.remove("active")); tip.hidden = true; };
  bars.forEach(r => {
    r.addEventListener("mouseenter", () => show(r));
    r.addEventListener("focus", () => show(r));
    r.addEventListener("click", e => { e.stopPropagation(); show(r); });
  });
  svg.addEventListener("mouseleave", hide);
  document.addEventListener("click", hide);
}

function buildCharts() {
  buildChart({
    hostId: "chart-uno", tipId: "tip-uno", legendId: "legend-uno", arms: UNO_ARMS,
    groups: UNO_METRICS.map(m => ({ label: m.short, aria: m.name, bars: m.values })),
    yMax: 100, ticks: [0, 25, 50, 75, 100], fmtTick: t => t + "%", baseline: null,
  });
  document.getElementById("table-uno").innerHTML = UNO_METRICS.map(m =>
    `<tr><td>${m.name}</td><td>${m.values[0].t}</td><td><strong>${m.values[1].t}</strong></td>${m.rest.map(v => `<td>${v}</td>`).join("")}</tr>`
  ).join("");

  buildChart({
    hostId: "chart-flat", tipId: "tip-flat", legendId: "legend-flat", arms: FLAT_ARMS,
    groups: FLAT_METRICS.map(m => ({ label: m.short, aria: m.name, bars: m.values })),
    yMax: 100, ticks: [0, 25, 50, 75, 100], fmtTick: t => t + "%", baseline: null,
  });
  document.getElementById("table-flat").innerHTML = FLAT_METRICS.map(m =>
    `<tr><td>${m.name}</td><td>${m.values[0].t}</td><td><strong>${m.values[1].t}</strong></td></tr>`
  ).join("");

  buildChart({
hostId: "chart-cf", tipId: "tip-cf", legendId: "legend-cf", arms: CF_ARMS,
groups: CF_METRICS.map(m => ({ label: m.short, aria: m.name, bars: m.values })),
yMax: 100, ticks: [0, 25, 50, 75, 100], fmtTick: t => t + "%", baseline: null,
});
document.getElementById("table-cf").innerHTML = CF_METRICS.map(m =>
`<tr><td>${m.name}</td>${m.values.map((x, i) => `<td>${i === 3 ? `<strong>${x.t}</strong>` : x.t}</td>`).join("")}</tr>`
).join("") + ZSRE_ROWS.map(r =>
`<tr><td>${r[0]}</td>${r.slice(1).map((x, i) => `<td>${i === 3 ? `<strong>${x}</strong>` : x}</td>`).join("")}</tr>`
).join("");

buildChart({
hostId: "chart", tipId: "tooltip", legendId: "legend", arms: ARMS,
    groups: METRICS.map(m => ({ label: m.short, aria: m.name, bars: m.values.map(t => ({ v: parseFloat(t), t })) })),
    yMax: 1.6, ticks: [0, 0.4, 0.8, 1.2, 1.6], fmtTick: t => t.toFixed(1), baseline: 1.0,
  });
  document.getElementById("heldout-table").innerHTML = METRICS.map(m =>
    `<tr><td>${m.name}</td>${m.values.map((v, i) => `<td>${i === 3 ? `<strong>${v}</strong>` : v}</td>`).join("")}</tr>`
  ).join("");
}

// ---------- Timeline ----------
function buildTimeline() {
  const list = document.getElementById("timeline-list");
  list.innerHTML = TIMELINE.map((t, i) => {
    const nums = t.numbers.length ? `<ul>${t.numbers.map(n => `<li>${n}</li>`).join("")}</ul>` : "";
    const links = t.pdf
      ? `<div class="pdf-actions"><a class="btn primary" href="${t.pdf}" target="_blank" rel="noopener">Read</a><a class="btn" href="${t.pdf}" download>Download PDF</a></div>`
      : `<p class="small muted">${t.kind === "planned" ? "No report yet." : "Report coming soon."}</p>`;
    return `<li class="tl-item ${t.kind || ""}">
      <button class="tl-head" aria-expanded="false" aria-controls="tl-${i}">
        <span class="tl-version">${t.version}</span>
        <span class="tl-title">${t.title}</span>
        <span class="tl-tag ${t.kind || ""}">${t.tag}</span>
        <span class="tl-chev" aria-hidden="true">›</span>
      </button>
      <div class="tl-body" id="tl-${i}"><p>${t.summary}</p>${nums}${links}</div>
    </li>`;
  }).join("");

  list.querySelectorAll(".tl-head").forEach(btn => {
    btn.addEventListener("click", () => {
      const item = btn.parentElement;
      const open = item.classList.toggle("open");
      btn.setAttribute("aria-expanded", open);
    });
  });
  // Open the final system (Uno) by default
  const finalBtn = list.querySelector(".tl-item.final .tl-head");
  if (finalBtn) finalBtn.click();
}

buildCharts();
buildTimeline();


// ---------- Smooth reveal and sky progress bar ----------
(function () {
  if (!("IntersectionObserver" in window)) return;
  var root = document.documentElement;
  var els = document.querySelectorAll(".section .card, .lvl, .stats .stat, .steps li, .facts, .release, .sublevel-head, .section .lead");
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  root.classList.add("js");
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
  }, { threshold: 0.08, rootMargin: "0px 0px -6% 0px" });
  Array.prototype.forEach.call(els, function (el, i) {
    el.classList.add("reveal");
    if (el.classList.contains("lvl")) el.style.setProperty("--d", ((i % 4) * 0.07) + "s");
    io.observe(el);
  });
  setTimeout(function () { Array.prototype.forEach.call(document.querySelectorAll(".reveal:not(.in)"), function (el) { var r = el.getBoundingClientRect(); if (r.top < innerHeight) el.classList.add("in"); }); }, 1200);
  var bar = document.createElement("div"); bar.id = "skybar"; document.body.appendChild(bar);
  function upd() { var h = document.documentElement; var p = h.scrollTop / ((h.scrollHeight - h.clientHeight) || 1); bar.style.width = (p * 100) + "%"; }
  addEventListener("scroll", upd, { passive: true }); upd();
})();


// ---------- Gentle parallax: the scenes drift slower than the page ----------
(function () {
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var drift = document.querySelectorAll(".night-scene .scene-img, .lvl-banner img");
  var ticking = false;
  function frame() {
    ticking = false;
    var vh = window.innerHeight;
    Array.prototype.forEach.call(drift, function (el) {
      var r = el.parentNode.getBoundingClientRect();
      if (r.bottom < -200 || r.top > vh + 200) return;
      var off = (r.top + r.height / 2 - vh / 2) * -0.16;
      el.style.setProperty("--py", off.toFixed(1) + "px");
    });
  }
  function req() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  addEventListener("scroll", req, { passive: true });
  addEventListener("resize", req);
  frame();
})();


/* background music: quiet, loops, starts on first click/key/touch (browsers block autoplay with sound) */
(function(){
  var a=document.getElementById('bgm'), b=document.getElementById('bgm-btn'); if(!a||!b) return;
  var KEY='adlsca-music', VOL=0.22, want=true;
  try{ if(localStorage.getItem(KEY)==='off') want=false; }catch(e){}
  a.volume=0; a.loop=true;
  function fade(to,ms){ var from=a.volume, t0=performance.now(); (function s(t){ var k=Math.min(1,(t-t0)/ms); a.volume=from+(to-from)*k; if(k<1) requestAnimationFrame(s); else if(to===0) a.pause(); })(t0); }
  function ui(on){ b.setAttribute('aria-pressed',on?'true':'false'); b.classList.toggle('on',on); b.querySelector('.lbl').textContent=on?'Music on':'Music off'; }
  function start(){ var p=a.play(); if(p&&p.then){ p.then(function(){ fade(VOL,2500); ui(true); removeGest(); }).catch(function(){ ui(false); }); } }
  function gest(){ if(want) start(); }
  function removeGest(){ ['pointerdown','keydown','touchend'].forEach(function(e){ document.removeEventListener(e,gest); }); }
  ['pointerdown','keydown','touchend'].forEach(function(e){ document.addEventListener(e,gest,{once:false}); });
  b.addEventListener('click',function(ev){ ev.stopPropagation(); if(!a.paused&&a.volume>0){ want=false; fade(0,600); ui(false); try{localStorage.setItem(KEY,'off');}catch(e){} } else { want=true; try{localStorage.setItem(KEY,'on');}catch(e){} start(); } });
  ui(false);
  if(want) start();
})();
