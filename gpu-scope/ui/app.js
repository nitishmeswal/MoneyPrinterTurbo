/* GPU Scope front end. Talks to Python through window.pywebview.api. */
"use strict";

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

let API = null, STATIC = null, SNAP = null, SEL = null, VIEW = "overview";
let LAST_EVENT = 0, EVENTS = [], LOG_FILTER = "all";
const HIST = {};           // nv index -> array of samples
let WIN = 300;             // chart window seconds
let INTERVAL = 1;
const LAB = {};            // test -> last result

// ------------------------------------------------------------------ formatting
const GiB = 2 ** 30, MiB = 2 ** 20;
function fb(b, d = 1) {
  if (b == null) return "–";
  if (b >= GiB) return (b / GiB).toFixed(d) + " GB";
  if (b >= MiB) return (b / MiB).toFixed(0) + " MB";
  if (b >= 1024) return (b / 1024).toFixed(0) + " KB";
  return b + " B";
}
const fn = (v, d = 0) => (v == null || Number.isNaN(v) ? "–" : Number(v).toFixed(d));
function fkbs(kbs) {
  if (kbs == null) return "–";
  if (kbs >= 1e6) return (kbs / 1e6).toFixed(2) + " GB/s";
  if (kbs >= 1e3) return (kbs / 1e3).toFixed(1) + " MB/s";
  return kbs.toFixed(0) + " KB/s";
}
const ftime = (t) => new Date(t * 1000).toLocaleTimeString([], { hour12: false });
const pct = (a, b) => (b ? Math.max(0, Math.min(100, (100 * a) / b)) : 0);

// ------------------------------------------------------------------ glossary hints
function T(key, label) { return `<span class="t" data-term="${key}">${label}</span>`; }
function Q(key) { return `<span class="q" data-term="${key}">?</span>`; }
const pop = $("#pop");
document.addEventListener("mouseover", (e) => {
  const el = e.target.closest("[data-term]");
  if (!el) { pop.style.display = "none"; return; }
  const t = TERMS[el.dataset.term];
  if (!t) return;
  $(".g", pop).textContent = GROUPS[t[0]].name;
  $(".g", pop).style.color = GROUPS[t[0]].color;
  $(".h", pop).textContent = t[1];
  $(".b", pop).textContent = t[2];
  pop.style.display = "block";
  const r = el.getBoundingClientRect();
  const pw = pop.offsetWidth, ph = pop.offsetHeight;
  let x = Math.min(window.innerWidth - pw - 12, Math.max(12, r.left));
  let y = r.bottom + 8;
  if (y + ph > window.innerHeight - 8) y = r.top - ph - 8;
  pop.style.left = x + "px"; pop.style.top = y + "px";
});

// ------------------------------------------------------------------ boot
window.addEventListener("error", (e) => { try { API && API.js_error(`${e.message} @ ${e.filename}:${e.lineno}:${e.colno}`); } catch (_) {} });
window.addEventListener("unhandledrejection", (e) => { try { API && API.js_error("promise: " + (e.reason && (e.reason.stack || e.reason))); } catch (_) {} });
window.addEventListener("pywebviewready", boot);
async function boot() {
  API = window.pywebview.api;
  STATIC = await API.static();
  const nvAd = STATIC.adapters.find((a) => a.nv_index != null);
  SEL = (nvAd || STATIC.adapters[0] || {}).luid;
  const h = await API.history();
  for (const row of h) pushHist(row);
  setupNav(); setupOverview(); setupProcs(); setupLab(); setupLogs(); renderLearn();
  tick();
}

function selAdapter() { return STATIC.adapters.find((a) => a.luid === SEL) || STATIC.adapters[0]; }
function selNv() { const a = selAdapter(); return a && a.nv_index != null ? a.nv_index : null; }
function nvStatic(i) { return STATIC.nvidia.find((s) => s.index === i); }
function nvLive(i) { return SNAP && SNAP.nvidia.find((g) => g.index === i)?.live; }
function adLive(luid) { return SNAP && SNAP.adapters.find((a) => a.luid === luid); }

function pushHist(row) {
  (row.gpus || []).forEach((g, i) => {
    const a = (HIST[i] = HIST[i] || []);
    a.push({ t: row.t, ...g });
    if (a.length > 3600) a.shift();
  });
}

async function tick() {
  try {
    const r = await API.snapshot(LAST_EVENT);
    if (r && r.snap) {
      SNAP = r.snap;
      pushHist({ t: SNAP.t, gpus: SNAP.nvidia.map((g) => histRow(g.live)) });
      for (const e of r.events) { EVENTS.push(e); LAST_EVENT = Math.max(LAST_EVENT, e.id); onEvent(e); }
      if (EVENTS.length > 5000) EVENTS.splice(0, EVENTS.length - 5000);
      renderHeader();
      renderView();
    }
  } catch (err) { console.error(err); try { API.js_error("tick: " + (err.stack || err)); } catch (_) {} }
  setTimeout(tick, INTERVAL * 1000);
}
function histRow(L) {
  return { util: L.util, mem_util: L.mem_util, temp: L.temp, power_w: L.power_w, clk_sm: L.clk_sm, clk_mem: L.clk_mem,
           vram_used: L.vram_used, pcie_tx_kbs: L.pcie_tx_kbs, pcie_rx_kbs: L.pcie_rx_kbs, enc: L.enc, dec: L.dec,
           pstate: L.pstate, fan: (L.fans || [])[0], reasons: L.reasons };
}
async function onEvent(e) {
  if (e.kind === "lab" && /device finished/.test(e.title)) { STATIC = await API.static(); if (VIEW === "specs") renderSpecs(); buildPipeline(); }
  if (VIEW === "logs") appendLog(e);
}

// ------------------------------------------------------------------ nav / header
function setupNav() {
  $$("#nav a").forEach((a) => a.addEventListener("click", () => {
    $$("#nav a").forEach((x) => x.classList.toggle("on", x === a));
    VIEW = a.dataset.v;
    $$(".view").forEach((v) => v.classList.toggle("on", v.id === "v-" + VIEW));
    if (VIEW === "logs") renderLogs();
    if (VIEW === "specs") renderSpecs();
    if (VIEW === "week") renderWeek();
    if (VIEW === "earn") renderEarn();
    if (VIEW === "pipeline") buildPipeline();
    renderView();
  }));
  $("#h-int").addEventListener("change", async (e) => { INTERVAL = parseFloat(e.target.value); await API.set_interval(INTERVAL); });
}
function renderHeader() {
  const box = $("#adapters");
  if (!box.children.length) {
    box.innerHTML = STATIC.adapters.map((a) => `<div class="chip-ad" data-l="${a.luid}"><div><div>${esc(a.name)}</div><div class="v">${a.vendor}${a.nv_index != null ? " · full telemetry" : " · Windows counters"}</div></div><div class="u" data-u></div></div>`).join("");
    $$(".chip-ad", box).forEach((c) => c.addEventListener("click", () => {
      SEL = c.dataset.l; setupOverview(); buildPipeline(); renderView(); if (VIEW === "specs") renderSpecs();
    }));
  }
  $$(".chip-ad", box).forEach((c) => {
    c.classList.toggle("on", c.dataset.l === SEL);
    const ad = adLive(c.dataset.l);
    const st = STATIC.adapters.find((a) => a.luid === c.dataset.l);
    const L = st && st.nv_index != null ? nvLive(st.nv_index) : null;
    $("[data-u]", c).textContent = (L ? L.util : ad ? ad.util : 0).toFixed(0) + "%";
  });
  $("#h-time").textContent = "live · " + ftime(SNAP.t);
  $("#h-self").textContent = `${fn(SNAP.self.cpu, 1)}% CPU · ${fb(SNAP.self.ram)}`;
}
function renderView() {
  if (!SNAP) return;
  ({ overview: renderOverview, pipeline: updatePipeline, procs: renderProcs, lab: updateLabLive, earn: updateEarn }[VIEW] || (() => {}))();
}

// ================================================================== OVERVIEW
const CHARTS = [
  { id: "c-load", title: "Load", term: "gpu", series: [["util", "GPU load %", "--c-load"], ["mem_util", "memory controller %", "--c-mem"]], max: 100, unit: "%" },
  { id: "c-temp", title: "Temperature & fan", term: "temp", series: [["temp", "°C", "--c-temp"], ["fan", "fan %", "--c-fan"]], max: 100, unit: "" },
  { id: "c-power", title: "Power", term: "power_draw", series: [["power_w", "W", "--c-power"]], maxFn: () => (nvLive(selNv())?.power_limit_w || 300) * 1.05, unit: "W", limitFn: () => nvLive(selNv())?.power_limit_w },
  { id: "c-clk", title: "Clocks", term: "sm_clock", series: [["clk_sm", "SM MHz", "--c-sm"], ["clk_mem_scaled", "mem MHz ÷ 5", "--c-memclk"]], maxFn: () => (nvStatic(selNv())?.max_clocks?.sm || 3000) * 1.05, unit: "MHz" },
];
function setupOverview() {
  $("#ov-charts").innerHTML = "";
  const nvi = selNv();
  if (nvi == null) return;
  $("#ov-charts").innerHTML = CHARTS.map((c) => `<div class="chart"><div class="hd"><span>${T(c.term, c.title)}</span><span class="lg" id="${c.id}-lg"></span></div><canvas id="${c.id}"></canvas></div>`).join("");
  $$("#ov-win button").forEach((b) => b.onclick = () => { WIN = +b.dataset.w; $$("#ov-win button").forEach((x) => x.classList.toggle("on", x === b)); renderOverview(); });
}
function tile(k, term, v, unit, s, barPct, color) {
  return `<div class="tile"><div class="k">${T(term, k)}</div><div class="v">${v}<small>${unit || ""}</small></div><div class="s">${s || ""}</div>${barPct != null ? `<div class="bar"><i style="width:${barPct}%;background:${color || "var(--accent)"}"></i></div>` : ""}</div>`;
}
function renderOverview() {
  const ad = selAdapter();
  const nvi = selNv();
  $("#ov-title").textContent = ad.name;
  $("#ov-win").parentElement.style.display = nvi == null ? "none" : "";
  if (nvi == null) return renderOverviewGeneric(ad);
  const S = nvStatic(nvi), L = nvLive(nvi);
  if (!L) return;
  $("#ov-sub").innerHTML = `${T("arch", S.arch)} · ${T("cc", "compute capability " + S.cc)} · ${S.sms_est} ${T("sm", "SMs")} · ${S.cuda_cores} ${T("cuda_core", "CUDA cores")} · driver ${S.driver} · ${T("wddm", S.driver_model)}`;
  const tempCol = L.temp >= 83 ? "var(--err)" : L.temp >= 75 ? "var(--warn)" : "var(--c-temp)";
  const lim = L.power_limit_w || 1;
  const memGbps = ((L.clk_mem || 0) * 2) / 1000;
  const pcieMax = S.pcie_max_gen_link;
  $("#ov-tiles").innerHTML = [
    tile("GPU load", "gpu", fn(L.util), "%", `P-state ${T("pstate", "P" + L.pstate)}`, L.util, "var(--c-load)"),
    tile("VRAM used", "vram", fn(L.vram_used / GiB, 2), ` / ${fn(L.vram_total / GiB, 1)} GB`, `${fb(L.vram_free)} free · ${fb(L.vram_reserved)} ${T("reserved", "reserved")}`, pct(L.vram_used, L.vram_total), "var(--c-mem)"),
    tile("Memory controller", "mem_util", fn(L.mem_util), "%", "time VRAM was busy reading/writing", L.mem_util, "var(--c-mem)"),
    tile("Temperature", "temp", fn(L.temp), "°C", L.temp_margin != null ? `${T("temp_margin", L.temp_margin + " °C headroom")} before slowdown` : "", pct(L.temp, 95), tempCol),
    tile("Power", "power_draw", fn(L.power_w, 0), ` / ${fn(lim, 0)} W`, `${T("tgp", "limit")} ${fn(lim, 0)} W`, pct(L.power_w, lim), "var(--c-power)"),
    tile("SM clock", "sm_clock", fn(L.clk_sm), "MHz", `max ${S.max_clocks.sm} MHz · video ${L.clk_video} MHz`, pct(L.clk_sm, S.max_clocks.sm), "var(--c-sm)"),
    tile("Memory clock", "mem_clock", fn(L.clk_mem), "MHz", `${fn(memGbps, 1)} Gbps per pin`, pct(L.clk_mem, S.max_clocks.mem), "var(--c-memclk)"),
    tile("Fan", "fan", (L.fans || []).map((f) => fn(f)).join(" / ") || "–", "%", (L.fans || [])[0] === 0 ? "stopped: zero-RPM mode" : "", (L.fans || [])[0], "var(--c-fan)"),
    tile("PCIe link", "pcie_gen", `Gen${L.pcie_gen} x${L.pcie_width}`, "", `max: GPU Gen${S.pcie_max_gen_gpu} · slot Gen${pcieMax} x${S.pcie_max_width}`, null),
    tile("PCIe traffic", "pcie_tput", "", "", `<span class="mono">↓ RX ${fkbs(L.pcie_rx_kbs)}<br>↑ TX ${fkbs(L.pcie_tx_kbs)}</span>`, null),
    tile("Video engines", "e_VideoEncode", `${fn(L.enc)}<small>% enc</small> ${fn(L.dec)}<small>% dec</small>`, "", `JPEG ${fn(L.jpg)} % · ${T("e_OFA", "OFA")} ${fn(L.ofa)} %`, null),
    tile("Energy used", "energy", fn(L.energy_kwh, 2), "kWh", "since the driver loaded", null),
  ].join("");
  // limiters
  $("#ov-lims").innerHTML = REASON_LIST.filter((r) => S.supported_reasons == null || (S.supported_reasons & r[0])).map((r) => {
    const on = (L.reasons & r[0]) !== 0;
    const cls = on ? (r[1] === "GpuIdle" ? "on idle" : /Thermal|HwSlow|Brake/.test(r[1]) ? "on warn" : "on") : "";
    return `<span class="lim ${cls}" data-term="r_${r[1]}">${r[2]}</span>`;
  }).join("");
  drawCharts(nvi);
  renderEngines(ad.luid, L);
  const vc = L.violation_s || {}, rc = L.reason_counters_s || {};
  const rr = L.remapped_rows;
  $("#ov-life").innerHTML = [
    [T("violation", "Held back by power limit"), dur(rc.sw_power_cap ?? vc.power)],
    [T("r_HwThermal", "Hardware thermal slowdown"), dur(rc.hw_thermal ?? vc.thermal)],
    [T("r_SwThermal", "Software thermal slowdown"), dur(rc.sw_thermal)],
    [T("r_HwPowerBrake", "Power-brake slowdown"), dur(rc.hw_power_brake)],
    [T("pcie_replay", "PCIe replays"), fn(L.pcie_replay)],
    [T("remap", "VRAM rows remapped"), rr ? `${rr[0]} correctable · ${rr[1]} uncorrectable · pending ${rr[2] ? "yes" : "no"}` : "n/a"],
    [T("energy", "Energy"), `${fn(L.energy_kwh, 3)} kWh`],
    [T("bar1", "BAR1 window"), `${fb(L.bar1_used)} / ${fb(L.bar1_total)} ${L.bar1_total >= L.vram_total ? "· Resizable BAR on" : ""}`],
  ].map(([k, v]) => `<div class="k">${k}</div><div class="v">${v}</div>`).join("");
}
function dur(s) {
  if (s == null) return "n/a";
  if (s < 60) return s.toFixed(1) + " s";
  if (s < 3600) return (s / 60).toFixed(1) + " min";
  return (s / 3600).toFixed(2) + " h";
}
const REASON_LIST = [
  [0x1, "GpuIdle", "Idle"], [0x2, "AppClocks", "App clocks"], [0x4, "SwPowerCap", "Power cap"], [0x8, "HwSlowdown", "HW slowdown"],
  [0x10, "SyncBoost", "Sync boost"], [0x20, "SwThermal", "SW thermal"], [0x40, "HwThermal", "HW thermal"], [0x80, "HwPowerBrake", "Power brake"],
  [0x100, "DisplayClock", "Display clock"], [0x200, "BoardLimit", "Board limit"], [0x400, "Reliability", "Reliability (voltage)"],
];

function renderEngines(luid, L) {
  const ad = adLive(luid);
  if (!ad) return;
  const rows = Object.entries(ad.engines).map(([k, v]) => { const [idx, ty] = k.split(":"); return { idx: +idx, ty, v }; })
    .sort((a, b) => a.idx - b.idx);
  $("#ov-eng").innerHTML = rows.map((r) => `<div class="eng"><span class="n">${T(ENGINE_TERM(r.ty), r.ty)} <span class="faint">#${r.idx}</span></span><div class="bar"><i style="width:${Math.min(100, r.v)}%"></i></div><span class="p">${r.v.toFixed(1)}%</span></div>`).join("")
    + `<p class="faint" style="font-size:12px;margin:8px 0 0">Task Manager's "GPU %" is the busiest of these. Data: ${T("pdh", "Windows GPU counters")}.</p>`;
}

function renderOverviewGeneric(ad) {
  const a = adLive(ad.luid) || {};
  $("#ov-sub").innerHTML = `${ad.vendor} adapter · GPU Scope reads this one through ${T("pdh", "Windows GPU counters")} only (engines and memory). Temperatures, clocks and power need the vendor's own API, which GPU Scope only has for NVIDIA.`;
  $("#ov-tiles").innerHTML = [
    tile("GPU load (busiest engine)", "engines", fn(a.util, 1), "%", "", a.util),
    tile("Dedicated memory used", "dedicated", fb(a.ded_used), "", `of ${fb(ad.dedicated_vram)} carved out`, pct(a.ded_used, ad.dedicated_vram || 1)),
    tile("Shared memory used", "shared_mem", fb(a.shr_used), "", `of ${fb(ad.shared_sys)} allowed`, pct(a.shr_used, ad.shared_sys || 1)),
  ].join("");
  $("#ov-lims").innerHTML = `<span class="faint">Not available for ${esc(ad.vendor)} adapters.</span>`;
  $("#ov-charts").innerHTML = "";
  $("#ov-life").innerHTML = `<div class="k">Vendor / device</div><div class="v">${hex4(ad.vendor_id)} / ${hex4(ad.device_id)}</div><div class="k">LUID</div><div class="v">${ad.luid}</div>`;
  renderEngines(ad.luid, null);
}
const hex4 = (v) => "0x" + (v >>> 0).toString(16).toUpperCase().padStart(4, "0");

// ------------------------------------------------------------------ charts
function cssv(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim(); }
function prepCanvas(cv, h) {
  const dpr = window.devicePixelRatio || 1;
  const w = cv.clientWidth;
  h = h || cv.clientHeight;
  if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
  const g = cv.getContext("2d");
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, w, h);
  return [g, w, h];
}
function drawCharts(nvi) {
  const H = HIST[nvi] || [];
  const now = SNAP.t;
  const pts = H.filter((p) => p.t >= now - WIN);
  for (const c of CHARTS) {
    const cv = document.getElementById(c.id);
    if (!cv) continue;
    const [g, w, h] = prepCanvas(cv);
    const max = c.maxFn ? c.maxFn() : c.max;
    const pad = 4, top = 4, bot = h - 16;
    g.strokeStyle = cssv("--line"); g.lineWidth = 1; g.fillStyle = cssv("--faint"); g.font = "10px " + cssv("--mono");
    for (let i = 0; i <= 4; i++) {
      const y = top + ((bot - top) * i) / 4;
      g.beginPath(); g.moveTo(pad, y); g.lineTo(w - pad, y); g.stroke();
    }
    g.fillText(fn(max, 0) + " " + c.unit, pad + 2, top + 10);
    g.fillText(`-${WIN >= 60 ? WIN / 60 + " min" : WIN + " s"}`, pad + 2, h - 3);
    g.fillText("now", w - 28, h - 3);
    if (c.limitFn && c.limitFn()) {
      const y = bot - (bot - top) * (c.limitFn() / max);
      g.setLineDash([4, 4]); g.strokeStyle = cssv("--err"); g.beginPath(); g.moveTo(pad, y); g.lineTo(w - pad, y); g.stroke(); g.setLineDash([]);
      g.fillStyle = cssv("--err"); g.fillText("limit", w - 34, y - 3);
    }
    const legend = [];
    for (const [key, label, col] of c.series) {
      const color = cssv(col);
      const val = (p) => (key === "clk_mem_scaled" ? (p.clk_mem || 0) / 5 : p[key]);
      g.strokeStyle = color; g.lineWidth = 1.6; g.beginPath();
      let started = false;
      for (const p of pts) {
        const v = val(p);
        if (v == null) continue;
        const x = pad + (w - 2 * pad) * (1 - (now - p.t) / WIN);
        const y = bot - (bot - top) * Math.min(1, v / max);
        if (!started) { g.moveTo(x, y); started = true; } else g.lineTo(x, y);
      }
      g.stroke();
      const last = pts.length ? val(pts[pts.length - 1]) : null;
      legend.push(`<span style="color:${color}">${fn(key === "clk_mem_scaled" ? last * 5 : last, key === "power_w" ? 0 : 0)} ${label}</span>`);
    }
    $("#" + c.id + "-lg").innerHTML = legend.join("");
  }
}

// ================================================================== PIPELINE
let PIPE_SEL = "sms";
const PIPE_INFO = {
  cpu: ["Your CPU + system RAM", ["pcie", "pinned"], "Your program runs here. It prepares data in RAM, then asks the driver to copy it to VRAM and to launch kernels. Commands are written into queues the GPU reads by itself."],
  pcie: ["PCIe link", ["pcie", "pcie_gen", "pcie_tput", "pcie_replay"], "The highway between CPU and GPU. Arrows show live traffic in each direction. It drops to Gen1 when idle to save power."],
  host: ["Host interface & front end", ["launch", "stream", "wddm"], "Receives commands from the CPU over PCIe (copy this, launch that kernel), checks dependencies and feeds the right engine. The Windows WDDM scheduler decides which app's queue goes next."],
  copy: ["Copy engines (DMA)", ["dma", "e_Copy", "pinned"], "Dedicated movers: they stream data between system RAM and VRAM while the SMs keep computing. Live % is from Windows' Copy engine counters."],
  giga: ["GigaThread engine", ["gigathread", "block", "grid"], "Breaks every kernel launch into thread blocks and hands them to SMs as soon as an SM has room. Try the SM-map test in the Kernel Lab to watch it schedule blocks in waves."],
  sms: ["Streaming Multiprocessors", ["sm", "warp", "cuda_core", "tensor_core", "rt_core", "occupancy"], "Where all the maths happens. Brightness = NVML GPU load: the share of time at least one kernel was running. NVIDIA doesn't expose live per-SM load for other apps; the Kernel Lab SM map shows real per-SM placement for its own kernels."],
  l2: ["L2 cache", ["l2", "cache_line", "latency"], "Shared by every SM. Any VRAM read goes through it, and hits here are ~3× faster than going to GDDR7. Its size is read from the chip by the Lab's device test."],
  mc: ["Memory controllers", ["mem_util", "bandwidth", "bus_width"], "Turn read/write requests into GDDR7 signals. Load % = the share of time they were busy (NVML memory utilisation)."],
  dram: ["VRAM chips", ["vram", "gddr7", "bus_width"], "Each chip has a 32-bit lane to the GPU. Fill shows how full VRAM is overall (Windows/NVML can't tell which chip holds what; the memory is interleaved across all of them)."],
  video: ["Video & media engines", ["e_VideoEncode", "e_VideoDecode", "e_JPEG", "e_OFA"], "Fixed-function blocks for video encode/decode, JPEG and optical flow. They work without touching the SMs, which is why you can record a game with almost no FPS loss."],
  disp: ["Display engine", ["wddm"], "Scans the finished frame out to your monitor. Because this GPU drives a display, Windows enforces the 2 s TDR watchdog on it."],
  pmu: ["Power, clock & thermal control", ["boost", "reasons", "tgp", "temp", "pstate"], "An on-chip microcontroller that reads sensors, sets clocks and voltage many times per second, and enforces the power and temperature limits. NVML reads its numbers."],
};
function buildPipeline() {
  const box = $("#pipe");
  if (!box || !STATIC) return;
  const nvi = selNv();
  if (nvi == null) {
    box.innerHTML = `<div class="empty">The detailed hardware map is only available for NVIDIA GPUs (it needs NVML). The ${esc(selAdapter().name)} is shown in Overview using Windows engine counters.</div>`;
    $("#pipe-info").innerHTML = "";
    return;
  }
  const S = nvStatic(nvi);
  const D = STATIC.lab_device || {};
  const A = attrMap(D);
  const sms = A.MULTIPROCESSOR_COUNT || S.sms_est || 48;
  const l2 = A.L2_CACHE_SIZE;
  const chips = Math.max(1, Math.round((S.bus_width || 192) / 32));
  const cols = Math.ceil(Math.sqrt(sms * 3.2));
  const rows = Math.ceil(sms / cols);
  const gx = 470, gw = 500, gy = 116, gh = 236;
  const tw = (gw - (cols - 1) * 5) / cols, th = Math.min(46, (gh - (rows - 1) * 5) / rows);
  let smt = "";
  for (let i = 0; i < sms; i++) {
    const c = i % cols, r = Math.floor(i / cols);
    const x = gx + c * (tw + 5), y = gy + r * (th + 5);
    smt += `<g><rect class="smt" x="${x}" y="${y}" width="${tw}" height="${th}" rx="4" fill="#4ade80" fill-opacity=".1" stroke="#2c6a45"/><text x="${x + tw / 2}" y="${y + th / 2 + 4}" text-anchor="middle" style="font-size:10px;fill:#8fb9a0">SM${i}</text></g>`;
  }
  const chipW = (gw - (chips - 1) * 10) / chips;
  let ch = "";
  for (let i = 0; i < chips; i++) {
    const x = gx + i * (chipW + 10);
    ch += `<line class="flow fl-mem" x1="${x + chipW / 2}" y1="478" x2="${x + chipW / 2}" y2="520" stroke="#9a8cff" stroke-width="2"/>
      <g class="blk" data-b="dram"><rect class="box" x="${x}" y="520" width="${chipW}" height="78" rx="6"/><rect class="dramfill" x="${x + 6}" y="592" width="${chipW - 12}" height="0" rx="3" fill="#9a8cff" fill-opacity=".45"/>
      <text class="lbl" x="${x + chipW / 2}" y="545" text-anchor="middle">GDDR7</text><text class="val" x="${x + chipW / 2}" y="563" text-anchor="middle">${fb((S.mem_total || 0) / chips, 0)}</text><text class="val" x="${x + chipW / 2}" y="579" text-anchor="middle">32-bit</text></g>`;
  }
  box.innerHTML = `<svg viewBox="0 0 1000 640">
    <defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="#fb923c"/></marker></defs>
    <g class="blk" data-b="cpu"><rect class="box" x="12" y="56" width="140" height="110" rx="8"/><text class="lbl" x="24" y="82">CPU + RAM</text>
      <text class="val" x="24" y="104">${esc((STATIC.cpu && STATIC.cpu.threads) ? STATIC.cpu.cores + "C / " + STATIC.cpu.threads + "T" : "")}</text><text class="val" x="24" y="122">${fb(STATIC.cpu && STATIC.cpu.ram)} RAM</text><text class="val" x="24" y="148">your code</text></g>
    <g class="blk" data-b="pcie"><rect x="152" y="64" width="104" height="132" fill="transparent"/>
      <line class="flow" id="p-rx" x1="156" y1="96" x2="252" y2="96" stroke="#fb923c" stroke-width="3" marker-end="url(#ar)"/>
      <line class="flow" id="p-tx" x1="252" y1="130" x2="156" y2="130" stroke="#fb923c" stroke-width="3" marker-end="url(#ar)"/>
      <text class="val" x="204" y="86" text-anchor="middle" style="font-size:10.5px" id="p-rxv">RX</text><text class="val" x="204" y="148" text-anchor="middle" style="font-size:10.5px" id="p-txv">TX</text>
      <text class="lbl" x="204" y="182" text-anchor="middle" id="p-gen">PCIe</text></g>
    <rect x="256" y="16" width="730" height="610" rx="14" fill="none" stroke="#2f3d52" stroke-dasharray="3 5"/>
    <text class="lbl" x="272" y="40" style="font-size:14px">${esc(S.name)} · ${esc(S.arch)} · sm_${(S.cc || "").replace(".", "")}</text>
    <g class="blk" data-b="host"><rect class="box" x="272" y="56" width="180" height="62" rx="8"/><text class="lbl" x="286" y="80">Host interface</text><text class="val" x="286" y="100">command queues · WDDM</text></g>
    <g class="blk" data-b="copy"><rect class="box" x="272" y="128" width="180" height="62" rx="8"/><text class="lbl" x="286" y="152">Copy engines</text><text class="val" x="286" y="172" id="p-copy">–</text></g>
    <g class="blk" data-b="video"><rect class="box" x="272" y="200" width="180" height="176" rx="8"/><text class="lbl" x="286" y="224">Video & media</text>
      <text class="val" x="286" y="248" id="p-enc">NVENC –</text><text class="val" x="286" y="270" id="p-dec">NVDEC –</text><text class="val" x="286" y="292" id="p-jpg">JPEG –</text><text class="val" x="286" y="314" id="p-ofa">OFA –</text>
      <text class="val" x="286" y="350" style="font-size:10.5px">fixed-function blocks:</text><text class="val" x="286" y="365" style="font-size:10.5px">they don't use the SMs</text></g>
    <g class="blk" data-b="disp"><rect class="box" x="272" y="386" width="180" height="56" rx="8"/><text class="lbl" x="286" y="410">Display engine</text><text class="val" x="286" y="430">${S.display_active ? "driving a monitor" : "no display attached"}</text></g>
    <g class="blk" data-b="pmu"><rect class="box" x="272" y="452" width="180" height="160" rx="8"/><text class="lbl" x="286" y="476">Power & clock control</text>
      <text class="val" x="286" y="498" id="p-clk">–</text><text class="val" x="286" y="515" id="p-mclk">–</text><text class="val" x="286" y="532" id="p-pwr">–</text><text class="val" x="286" y="549" id="p-tmp">–</text><text class="val" x="286" y="566" id="p-ps">–</text>
      <text class="val" x="286" y="586" style="font-size:10.5px">limited by:</text><text class="val" x="286" y="602" id="p-lim" style="fill:#5cc8ff;font-size:11px">–</text></g>
    <line class="flow" id="f-host" x1="452" y1="80" x2="470" y2="80" stroke="#5cc8ff" stroke-width="2"/>
    <g class="blk" data-b="giga"><rect class="box" x="470" y="56" width="500" height="48" rx="8"/><text class="lbl" x="486" y="78">GigaThread engine</text><text class="val" x="486" y="96">hands thread blocks to free SMs</text><text class="val" x="954" y="88" text-anchor="end" id="p-util">–</text></g>
    <g class="blk" data-b="sms"><rect x="${gx - 6}" y="${gy - 6}" width="${gw + 12}" height="${rows * (th + 5) + 7}" rx="8" fill="transparent" stroke="none"/>${smt}</g>
    <text class="val" x="${gx}" y="${gy + rows * (th + 5) + 14}">${sms} SMs · ${S.cuda_cores} CUDA cores · ${sms * 4} Tensor cores · ${sms} RT cores</text>
    <line class="flow fl-mem" x1="720" y1="${gy + rows * (th + 5) + 20}" x2="720" y2="382" stroke="#9a8cff" stroke-width="2"/>
    <g class="blk" data-b="l2"><rect class="box" x="470" y="382" width="500" height="40" rx="8"/><text class="lbl" x="486" y="407">L2 cache</text><text class="val" x="954" y="407" text-anchor="end">${l2 ? fb(l2, 0) + " · shared by all SMs" : "run Lab → device to read size"}</text></g>
    <line class="flow fl-mem" x1="720" y1="422" x2="720" y2="436" stroke="#9a8cff" stroke-width="2"/>
    <g class="blk" data-b="mc"><rect class="box" x="470" y="436" width="500" height="42" rx="8"/><rect id="p-mcfill" x="470" y="436" width="0" height="42" rx="8" fill="#9a8cff" fill-opacity=".22"/><text class="lbl" x="486" y="462">Memory controllers · ${S.bus_width}-bit</text><text class="val" x="954" y="462" text-anchor="end" id="p-mc">–</text></g>
    ${ch}
  </svg>`;
  $$("#pipe .blk").forEach((b) => b.addEventListener("click", () => { PIPE_SEL = b.dataset.b; updatePipeline(); }));
  updatePipeline();
}
function attrMap(D) { const m = {}; (D.attributes || []).forEach((a) => (m[a.name] = a.value)); return m; }
function updatePipeline() {
  const nvi = selNv();
  if (nvi == null || !$("#pipe svg")) return;
  const S = nvStatic(nvi), L = nvLive(nvi), ad = adLive(SEL);
  if (!L) return;
  const set = (id, t) => { const e = document.getElementById(id); if (e) e.textContent = t; };
  set("p-rxv", "RX " + fkbs(L.pcie_rx_kbs)); set("p-txv", "TX " + fkbs(L.pcie_tx_kbs));
  set("p-gen", `Gen${L.pcie_gen} x${L.pcie_width}`);
  const flow = (id, on, speed) => { const e = document.getElementById(id); if (e) { e.style.opacity = on ? 1 : 0.18; e.style.animationDuration = speed + "s"; } };
  flow("p-rx", (L.pcie_rx_kbs || 0) > 2000, 0.6); flow("p-tx", (L.pcie_tx_kbs || 0) > 2000, 0.6);
  flow("f-host", L.util > 0, 0.8);
  const copy = Object.entries(ad?.engines || {}).filter(([k]) => /copy/i.test(k)).reduce((m, [, v]) => Math.max(m, v), 0);
  set("p-copy", `busiest: ${copy.toFixed(1)} %`);
  set("p-enc", `NVENC ${fn(L.enc)} %`); set("p-dec", `NVDEC ${fn(L.dec)} %`); set("p-jpg", `JPEG ${fn(L.jpg)} %`); set("p-ofa", `OFA ${fn(L.ofa)} %`);
  set("p-clk", `SM  ${L.clk_sm} MHz`); set("p-mclk", `mem ${L.clk_mem} MHz`); set("p-pwr", `${fn(L.power_w)} W of ${fn(L.power_limit_w)} W`);
  set("p-tmp", `${L.temp} °C · fan ${(L.fans || [])[0] ?? "–"} %`); set("p-ps", `P-state P${L.pstate}`);
  set("p-lim", L.reasons_active.map((r) => (REASON_LIST.find((x) => x[1] === r) || [0, 0, r])[2].replace(" (voltage)", "")).join(", ") || "nothing");
  set("p-util", `load ${L.util}%`);
  $$("#pipe .smt").forEach((r) => r.setAttribute("fill-opacity", (0.08 + 0.8 * (L.util / 100)).toFixed(2)));
  $$("#pipe .fl-mem").forEach((e) => { e.style.opacity = L.mem_util > 0 ? 1 : 0.18; e.style.animationDuration = Math.max(0.25, 1.5 - L.mem_util / 70) + "s"; });
  const mc = document.getElementById("p-mcfill"); if (mc) mc.setAttribute("width", (500 * L.mem_util) / 100);
  set("p-mc", `busy ${L.mem_util}%`);
  const fr = pct(L.vram_used, L.vram_total) / 100;
  $$("#pipe .dramfill").forEach((r) => { r.setAttribute("height", 70 * fr); r.setAttribute("y", 594 - 70 * fr); });
  $$("#pipe .blk").forEach((b) => b.classList.toggle("sel", b.dataset.b === PIPE_SEL));
  const info = PIPE_INFO[PIPE_SEL];
  const live = {
    cpu: `${fb(STATIC.cpu?.ram)} RAM · ${STATIC.cpu?.threads || "?"} threads`,
    pcie: `Gen${L.pcie_gen} x${L.pcie_width} now · slot max Gen${S.pcie_max_gen_link} · GPU max Gen${S.pcie_max_gen_gpu}<br>RX ${fkbs(L.pcie_rx_kbs)} · TX ${fkbs(L.pcie_tx_kbs)} · replays ${L.pcie_replay}`,
    host: `${SNAP.procs.filter((p) => p.types[SEL]).length} processes have a context on this GPU`,
    copy: `busiest copy engine ${copy.toFixed(1)} %`,
    giga: `GPU load ${L.util} %`,
    sms: `load ${L.util} % · SM clock ${L.clk_sm} MHz`,
    l2: STATIC.lab_device?.attributes ? `${fb(attrMap(STATIC.lab_device).L2_CACHE_SIZE, 0)}` : "",
    mc: `${L.mem_util} % busy · ${L.clk_mem} MHz`,
    dram: `${fb(L.vram_used)} used of ${fb(L.vram_total)}`,
    video: `enc ${L.enc} % · dec ${L.dec} %`,
    disp: S.display_active ? "display attached" : "no display",
    pmu: `${L.clk_sm} MHz · ${fn(L.power_w)} W · ${L.temp} °C · P${L.pstate}`,
  }[PIPE_SEL];
  $("#pipe-info").innerHTML = `<h2>${info[0]}</h2><p class="dim" style="margin-top:0">${info[2]}</p>
    <div class="note" style="margin-bottom:12px">${live}</div>
    <h3>Terms</h3>${info[1].map((k) => `<div style="margin-bottom:8px"><b>${TERMS[k][1]}</b><div class="dim" style="font-size:12.5px">${TERMS[k][2]}</div></div>`).join("")}`;
}

// ================================================================== PROCESSES
let PR_SORT = "vram", PR_DIR = -1;
const CAT_LABEL = { app: "App", windows: "Windows core", system: "System service", driver: "Driver helper", self: "This monitor" };
function setupProcs() {
  ["#pr-q", "#pr-all", "#pr-prot"].forEach((s) => $(s).addEventListener("input", renderProcs));
  $("#pr-free").addEventListener("click", openFree);
}
function procRows(allAdapters) {
  return SNAP.procs.map((p) => {
    const luids = allAdapters ? Object.keys(p.per_adapter).concat(Object.keys(p.types)) : [SEL];
    let ded = 0, shr = 0, eng = {}, ty = new Set();
    for (const l of new Set(luids)) {
      const pa = p.per_adapter[l];
      if (pa) { ded += pa.ded || 0; shr += pa.shr || 0; for (const [k, v] of Object.entries(pa.engines || {})) eng[k] = (eng[k] || 0) + v; }
      if (p.types[l]) p.types[l].split("+").forEach((t) => ty.add(t));
    }
    const on = ded > 0 || shr > 0 || ty.size || Object.keys(eng).length;
    const top = Object.entries(eng).sort((a, b) => b[1] - a[1]);
    return { ...p, ded, shr, eng: top, ty: [...ty].sort().join("+"), on, util: top.length ? top[0][1] : 0 };
  }).filter((r) => r.on);
}
function renderProcs() {
  if (!SNAP) return;
  const all = $("#pr-all").checked, showProt = $("#pr-prot").checked, q = $("#pr-q").value.toLowerCase();
  let rows = procRows(all).filter((r) => (showProt || !r.protected) && (!q || r.name.toLowerCase().includes(q) || String(r.pid).includes(q)));
  const key = { vram: (r) => r.ded, name: (r) => r.name.toLowerCase(), pid: (r) => r.pid, util: (r) => r.util, shr: (r) => r.shr, cat: (r) => r.category, ram: (r) => r.ram || 0 }[PR_SORT];
  rows.sort((a, b) => (key(a) > key(b) ? 1 : key(a) < key(b) ? -1 : 0) * PR_DIR);
  const killable = procRows(false).filter((r) => !r.protected);
  $("#pr-sum").innerHTML = `${rows.length} shown · ${killable.length} closable on this GPU holding ${fb(killable.reduce((s, r) => s + r.ded, 0))}`;
  const th = (k, l, cls = "") => `<th class="${cls}" data-s="${k}">${l}${PR_SORT === k ? (PR_DIR > 0 ? " ▲" : " ▼") : ""}</th>`;
  $("#pr-t").innerHTML = `<thead><tr>${th("name", "Process")}${th("pid", "PID", "num")}${th("cat", "Kind")}<th>${T("ptype", "Type")}</th>${th("vram", T("dedicated", "GPU memory"), "num")}${th("shr", T("shared_mem", "Shared"), "num")}${th("util", T("engines", "Engines in use"))}${th("ram", "RAM", "num")}<th></th></tr></thead><tbody>` +
    rows.map((r) => `<tr><td title="${esc(r.exe || "")}"><b>${esc(r.name)}</b>${r.user ? `<div class="faint" style="font-size:11px">${esc(r.user)}</div>` : ""}</td><td class="num">${r.pid}</td>
      <td><span class="badge ${r.category}" title="${esc(r.why)}">${CAT_LABEL[r.category] || r.category}</span></td>
      <td>${r.ty ? `<span class="ty">${r.ty}</span>` : ""}</td><td class="num">${r.ded ? fb(r.ded) : "–"}${r.ded > (nvLive(selNv())?.vram_total || Infinity) ? ` <span class="t" data-term="dedicated">*</span>` : ""}</td><td class="num">${r.shr ? fb(r.shr) : "–"}</td>
      <td style="font-size:12px">${r.eng.slice(0, 3).map(([k, v]) => `${esc(k)} <span class="mono">${v.toFixed(1)}%</span>`).join(" · ") || '<span class="faint">idle</span>'}</td>
      <td class="num">${fb(r.ram)}</td>
      <td>${r.protected ? `<span class="faint" style="font-size:12px" title="${esc(r.why)}">protected</span>` : `<button class="btn danger sm" data-kill="${r.pid}">Kill</button>`}</td></tr>`).join("") + "</tbody>";
  $$("#pr-t th[data-s]").forEach((h) => h.onclick = () => { if (PR_SORT === h.dataset.s) PR_DIR *= -1; else { PR_SORT = h.dataset.s; PR_DIR = -1; } renderProcs(); });
  $$("#pr-t [data-kill]").forEach((b) => b.onclick = () => confirmKill([+b.dataset.kill]));
}
function confirmKill(pids) {
  const rows = procRows(true).filter((r) => pids.includes(r.pid));
  openModal(`<h2>Kill ${rows.map((r) => esc(r.name)).join(", ")}?</h2>
    <p class="dim">GPU Scope asks the app to close, then force-kills it after 3 s. Anything unsaved in it will be lost.</p>
    <div class="acts"><button class="btn" data-x>Cancel</button><button class="btn danger" data-go>Kill</button></div>`,
    async (dlg) => { $("[data-go]", dlg).onclick = () => doKill(pids); });
}
function openFree() {
  const rows = procRows(false).filter((r) => !r.protected).sort((a, b) => b.ded - a.ded);
  const prot = procRows(false).filter((r) => r.protected);
  openModal(`<h2>Free GPU: ${esc(selAdapter().name)}</h2>
    <p class="dim" style="margin:0">These apps hold memory or a context on this GPU. Untick anything you want to keep. ${prot.length} ${T("protected", "protected")} Windows/driver processes are left alone (desktop, shell, services${prot.some((p) => p.category === "self") ? ", this monitor" : ""}).</p>
    <div class="list">${rows.length ? rows.map((r) => `<label class="item"><input type="checkbox" data-pid="${r.pid}" checked><span><b>${esc(r.name)}</b> <span class="faint mono">pid ${r.pid}</span>${r.ty ? ` <span class="ty">${r.ty}</span>` : ""}</span><span class="mono dim">${r.ded ? fb(r.ded) : ""}</span><span class="faint" style="font-size:12px">${r.util ? r.util.toFixed(0) + "% busy" : ""}</span></label>`).join("") : '<div class="empty">Nothing to free: only protected processes are using this GPU.</div>'}</div>
    <div class="note warn">Apps are asked to close first and force-killed after 3 s. Unsaved work in them is lost. Windows keeps a few hundred MB of VRAM for the desktop no matter what.</div>
    <div class="acts"><span class="dim" id="fr-sum" style="margin-right:auto;align-self:center"></span><button class="btn" data-x>Cancel</button><button class="btn danger" data-go ${rows.length ? "" : "disabled"}>Free GPU</button></div>`,
    (dlg) => {
      const upd = () => { const sel = $$("[data-pid]", dlg).filter((c) => c.checked).map((c) => +c.dataset.pid); $("#fr-sum").textContent = `${sel.length} selected · ~${fb(rows.filter((r) => sel.includes(r.pid)).reduce((s, r) => s + r.ded, 0))} VRAM`; return sel; };
      $$("[data-pid]", dlg).forEach((c) => c.onchange = upd); upd();
      $("[data-go]", dlg).onclick = () => { const sel = upd(); if (sel.length) doKill(sel); };
    });
}
async function doKill(pids) {
  $("#dlg").innerHTML = `<h2><span class="spin"></span> Closing ${pids.length} process(es)…</h2>`;
  const before = nvLive(selNv())?.vram_used;
  const res = await API.kill(pids);
  await new Promise((r) => setTimeout(r, 1500));
  const after = nvLive(selNv())?.vram_used;
  $("#dlg").innerHTML = `<h2>Done</h2><div class="list">${res.map((r) => `<div class="item"><span>${r.ok ? "✔" : "✖"}</span><span><b>${esc(r.name)}</b> <span class="faint mono">pid ${r.pid}</span></span><span class="${r.ok ? "dim" : "err"}">${esc(r.msg)}</span><span></span></div>`).join("")}</div>
    ${before != null && after != null ? `<p class="dim">VRAM in use: ${fb(before)} → ${fb(after)}</p>` : ""}<div class="acts"><button class="btn primary" data-x>Close</button></div>`;
  $$("[data-x]", $("#dlg")).forEach((b) => b.onclick = closeModal);
}
function openModal(html, wire) {
  $("#dlg").innerHTML = html; $("#modal").classList.add("on");
  $$("[data-x]", $("#dlg")).forEach((b) => b.onclick = closeModal);
  wire && wire($("#dlg"));
}
function closeModal() { $("#modal").classList.remove("on"); }
$("#modal").addEventListener("click", (e) => { if (e.target.id === "modal") closeModal(); });

// ================================================================== KERNEL LAB
const LAB_TESTS = [
  { id: "compute", title: "Compute throughput: CUDA cores vs Tensor Cores", terms: ["tflops", "tensor_core", "mma", "fp64"],
    text: "Runs four kernels: chains of FP32 fused multiply-adds, the same in FP64, and real Tensor Core mma.sync instructions accumulating in FP32 and in FP16. Shows how much maths each unit in the silicon can actually do." },
  { id: "bandwidth", title: "Memory bandwidth (GDDR7)", terms: ["bandwidth", "gddr7", "efficiency"],
    text: "Copies 512 MB inside VRAM 20 times with 16-byte vector loads and stores. Bytes read + written ÷ time = real bandwidth, compared with the theoretical peak." },
  { id: "latency", title: "Memory latency ladder: L1 → L2 → VRAM", terms: ["latency", "l1", "l2", "cache_line"],
    text: "A single thread follows a chain of pointers (every load depends on the previous one) through buffers from 8 KB to 128 MB. Each time the buffer outgrows a cache level, latency jumps, so you can read the cache sizes straight off the chart." },
  { id: "smmap", title: "Block scheduler: which SM ran which block", terms: ["gigathread", "block", "smid", "occupancy"],
    text: "Every block spins for a while, then records its SM (%smid) and its start and end time (%globaltimer). The chart shows how the GigaThread engine spreads blocks over the SMs in waves. Change the block size and see how many blocks fit on each SM at once.",
    ctl: `threads / block <select data-p="block"><option>128</option><option>256</option><option>512</option><option selected>1024</option></select> waves <select data-p="waves"><option>1</option><option>2</option><option selected>3</option><option>4</option></select>` },
  { id: "pcie", title: "PCIe transfer speed: pinned vs pageable", terms: ["pcie", "pinned", "dma"],
    text: "Copies 256 MB CPU→GPU and GPU→CPU, once from page-locked ('pinned') memory and once from normal memory, and compares both with the link's theoretical limit." },
  { id: "launch", title: "Kernel launch overhead", terms: ["launch", "launch_overhead", "wddm"],
    text: "Launches an empty kernel 5000 times. This is the fixed cost of telling the GPU to do anything at all." },
  { id: "sustain", title: "Sustained load: watch boost settle", terms: ["sustain", "boost", "reasons"],
    text: "Full FP32 load for a few seconds in 50 ms kernels. Throughput usually starts high and settles as temperature and power stabilise. Open Overview during the run to watch clocks, power and limiters react.",
    ctl: `duration <select data-p="seconds"><option>10</option><option selected>15</option><option>30</option></select> s` },
  { id: "jit", title: "Compiler view: PTX → SASS", terms: ["ptx", "sass", "jit", "registers"],
    text: "Shows the exact PTX source the Lab runs, and what the driver's compiler decided for each kernel: registers per thread, spills, how many blocks fit per SM, and the target machine code version." },
  { id: "device", title: "Every hardware attribute", terms: ["cc", "sm", "registers"],
    text: "Asks the CUDA driver for its hardware attributes: SM count, register file, shared memory, cache sizes, limits. These values come from the chip itself, not a spec sheet." },
];
function setupLab() {
  $("#lab-cards").innerHTML = LAB_TESTS.map((t) => `<div class="card" id="lab-${t.id}"><div class="top"><div><h2 style="margin:0">${t.title}</h2><p>${t.text}</p>
    <div style="margin-top:6px;display:flex;gap:6px;flex-wrap:wrap">${t.terms.map((k) => `<span class="badge" data-term="${k}" style="cursor:help">${TERMS[k][1]}</span>`).join("")}</div></div>
    <button class="btn primary" data-run="${t.id}">Run</button></div>${t.ctl ? `<div class="ctl">${t.ctl}</div>` : ""}<div class="out"></div></div>`).join("");
  $$("[data-run]").forEach((b) => b.onclick = () => runLab(b.dataset.run));
  $("#lab-all").onclick = async () => { for (const t of LAB_TESTS) await runLab(t.id); };
}
let LAB_RUNNING = null;
async function runLab(id) {
  if (LAB_RUNNING) return;
  const card = $("#lab-" + id), out = $(".out", card);
  const params = {};
  $$("[data-p]", card).forEach((s) => (params[s.dataset.p] = +s.value));
  params.device = selNv() ?? 0;
  LAB_RUNNING = id;
  $$("[data-run]").forEach((b) => (b.disabled = true)); $("#lab-all").disabled = true;
  out.innerHTML = `<span class="spin"></span> <span class="dim">running on the GPU…</span> <span class="dim mono" data-live></span>`;
  $("#lab-status").textContent = "Running: " + id;
  const res = await API.lab(id, params);
  LAB_RUNNING = null;
  $$("[data-run]").forEach((b) => (b.disabled = false)); $("#lab-all").disabled = false;
  $("#lab-status").textContent = res.ok ? `${id} done in ${fn(res.wall_ms)} ms (driver JIT ${res.jit_ms} ms)` : "";
  if (!res.ok) { out.innerHTML = `<div class="err">${esc(res.error)}</div>`; return; }
  LAB[id] = res.result;
  (LAB_RENDER[id] || ((o, r) => (o.innerHTML = `<pre class="code">${esc(JSON.stringify(r, null, 2))}</pre>`)))(out, res.result);
}
function updateLabLive() {
  if (!LAB_RUNNING) return;
  const L = nvLive(selNv()); const el = $("#lab-" + LAB_RUNNING + " [data-live]");
  if (L && el) el.textContent = `· live: ${L.util}% load · ${L.clk_sm} MHz · ${fn(L.power_w)} W · ${L.temp} °C`;
}
function hbars(items, max, fmt) {
  return items.map(([label, v, color, note]) => `<div class="hbar"><span>${label}</span><div class="bar"><i style="width:${pct(v, max)}%;background:${color}"></i></div><span class="p">${fmt(v)}${note ? `<div class="faint" style="font-size:11px">${note}</div>` : ""}</span></div>`).join("");
}
const LAB_RENDER = {
  compute(o, r) {
    const items = [
      [T("fp64", "FP64 (CUDA cores)"), r.fp64.tflops, "#94a3b8"],
      [T("cuda_core", "FP32 (CUDA cores)"), r.fp32.tflops, "#4ade80", r.fp32_theoretical_tflops ? `theory ${fn(r.fp32_theoretical_tflops, 1)}` : ""],
    ];
    if (!r.tensor_fp16_fp16acc) {
      o.innerHTML = hbars(items, Math.max(...items.map((i) => i[1])), (v) => fn(v, v < 1 ? 2 : 1) + " TFLOPS") +
        `<div class="note" style="margin-top:10px">FP32 runs at <b>${fn(r.fp32_to_fp64_ratio, 0)}×</b> the speed of FP64. This GPU is older than Ampere (RTX 30), so the Tensor Core test (mma.sync m16n8k16 needs sm_80+) is skipped.</div>`;
      return;
    }
    items.push([T("mma", "Tensor FP16 → FP32 acc"), r.tensor_fp16_fp32acc.tflops, "#9a8cff"], [T("mma", "Tensor FP16 → FP16 acc"), r.tensor_fp16_fp16acc.tflops, "#5cc8ff"]);
    const mx = Math.max(...items.map((i) => i[1]));
    o.innerHTML = hbars(items, mx, (v) => fn(v, v < 1 ? 2 : 1) + " TFLOPS") +
      `<div class="note" style="margin-top:10px">FP32 runs at <b>${fn(r.fp32_to_fp64_ratio, 0)}×</b> the speed of FP64 on this chip.
       Tensor Cores do <b>${fn(r.tensor_fp16_fp16acc.tflops / r.fp32.tflops, 1)}×</b> the FP32 work of the CUDA cores, which is why AI code is written for them.
       FP32 accumulation runs at <b>${fn(r.tensor_fp16_fp32acc.tflops / r.tensor_fp16_fp16acc.tflops * 100, 0)} %</b> of FP16 accumulation: a deliberate GeForce limit (datacenter chips run both at full rate).
       Theory for FP32 = ${r.fp32_cores_assumed} cores × 2 FLOPs × ${fn(r.peak_clock_mhz)} MHz = ${fn(r.fp32_theoretical_tflops, 1)} TFLOPS; a measured number above that means the card boosted past its rated clock.</div>`;
  },
  bandwidth(o, r) {
    o.innerHTML = `<div class="big-num">${fn(r.gb_per_s)} <small class="dim" style="font-size:14px">GB/s</small></div>` +
      hbars([["measured", r.gb_per_s, "#9a8cff"], ["theoretical peak", r.theoretical_gb_per_s, "#3b4a60"]], r.theoretical_gb_per_s, (v) => fn(v) + " GB/s") +
      `<div class="note" style="margin-top:8px">${T("efficiency", "Efficiency")} <b>${fn(r.efficiency * 100, 0)} %</b>. Peak = memory clock × 2 × bus width ÷ 8. Grid ${r.grid} blocks × ${r.block} threads, each thread moving 16-byte float4s.</div>`;
  },
  latency(o, r) {
    o.innerHTML = `<canvas height="230" style="height:230px"></canvas><div class="note" style="margin-top:8px" data-sum></div>`;
    const cv = $("canvas", o);
    const P = r.points;
    const draw = () => {
      const [g, w, h] = prepCanvas(cv, 230);
      const L = 46, R = w - 12, Tp = 12, B = h - 28;
      const xs = P.map((p) => Math.log2(p.kb)), xmin = Math.min(...xs), xmax = Math.max(...xs);
      const ymax = Math.max(...P.map((p) => p.ns)) * 1.1;
      const X = (kb) => L + (R - L) * ((Math.log2(kb) - xmin) / (xmax - xmin)), Y = (ns) => B - (B - Tp) * (ns / ymax);
      g.font = "10px " + cssv("--mono"); g.fillStyle = cssv("--faint"); g.strokeStyle = cssv("--line");
      for (let i = 0; i <= 4; i++) { const y = Tp + ((B - Tp) * i) / 4; g.beginPath(); g.moveTo(L, y); g.lineTo(R, y); g.stroke(); g.fillText(fn(ymax * (1 - i / 4)) + " ns", 2, y + 3); }
      P.forEach((p, i) => { if (i % 2 === 0) g.fillText(p.kb >= 1024 ? p.kb / 1024 + "M" : p.kb + "K", X(p.kb) - 8, h - 10); });
      if (r.l2_bytes) { const x = X(r.l2_bytes / 1024); g.setLineDash([4, 4]); g.strokeStyle = cssv("--accent2"); g.beginPath(); g.moveTo(x, Tp); g.lineTo(x, B); g.stroke(); g.setLineDash([]); g.fillStyle = cssv("--accent2"); g.fillText("L2 size " + fb(r.l2_bytes, 0), x - 70, Tp + 10); }
      g.strokeStyle = cssv("--accent"); g.lineWidth = 2; g.beginPath(); P.forEach((p, i) => (i ? g.lineTo(X(p.kb), Y(p.ns)) : g.moveTo(X(p.kb), Y(p.ns)))); g.stroke();
      g.fillStyle = cssv("--accent"); P.forEach((p) => { g.beginPath(); g.arc(X(p.kb), Y(p.ns), 2.5, 0, 7); g.fill(); });
    };
    draw();
    const l1 = P[0], dram = P[P.length - 1], mid = P.filter((p) => p.kb >= 256 && p.kb <= 4096);
    const l2 = mid.length ? mid[Math.floor(mid.length / 2)] : null;
    $("[data-sum]", o).innerHTML = `${T("l1", "L1")} ≈ <b>${fn(l1.ns)} ns</b> (${fn(l1.cycles)} cycles) · ${T("l2", "L2")} ≈ <b>${l2 ? fn(l2.ns) : "?"} ns</b> (${l2 ? fn(l2.cycles) : "?"} cycles) · ${T("vram", "VRAM")} ≈ <b>${fn(dram.ns)} ns</b> (${fn(dram.cycles)} cycles).
      ${fn(l1.cycles)} cycles ÷ ${fn(l1.ns, 1)} ns ⇒ the SM was running at ~${fn((l1.cycles / l1.ns) * 1000)} MHz during the test. Latency rises before the full L2 size because the L2 is split into partitions and address translation (TLB) misses add up on big buffers.`;
  },
  smmap(o, r) {
    const rowH = Math.max(4, Math.min(10, Math.floor(420 / r.sms)));
    const hgt = rowH * r.sms + 30;
    o.innerHTML = `<canvas height="${hgt}" style="height:${hgt}px"></canvas><div class="note" style="margin-top:8px">${r.grid} blocks × ${r.block} threads landed on <b>${r.distinct_sms_used}</b> of ${r.sms} SMs. At ${r.block} threads per block, <b>${r.blocks_per_sm}</b> block(s) fit on one SM at a time (limit: 1536 threads, registers, 32 blocks per SM), so the grid ran in ~${fn(r.grid / (r.sms * r.blocks_per_sm), 1)} waves. Each bar is one block; colour = launch order. Kernel time ${fn(r.kernel_ms, 2)} ms.</div>`;
    const cv = $("canvas", o);
    const [g, w, h] = prepCanvas(cv, hgt);
    const L = 44, R = w - 8, tmax = Math.max(...r.blocks.map((b) => b.e));
    g.font = "10px " + cssv("--mono"); g.fillStyle = cssv("--faint");
    for (let s = 0; s < r.sms; s += Math.ceil(r.sms / 12)) g.fillText("SM" + s, 2, 6 + s * rowH + rowH);
    g.fillText("0 µs", L, h - 4); g.fillText(fn(tmax) + " µs", R - 50, h - 4);
    const perSm = {};
    r.blocks.forEach((b) => {
      const k = perSm[b.sm] = (perSm[b.sm] || []); const lane = k.filter((x) => x.e > b.s && x.s < b.e).length; k.push(b);
      const x0 = L + (R - L) * (b.s / tmax), x1 = L + (R - L) * (b.e / tmax);
      const sub = rowH / Math.max(1, r.blocks_per_sm);
      g.fillStyle = `hsl(${(b.b / r.grid) * 280 + 180}, 70%, 60%)`;
      g.fillRect(x0, 4 + b.sm * rowH + (lane % r.blocks_per_sm) * sub, Math.max(1, x1 - x0 - 1), Math.max(1, sub - 1));
    });
  },
  pcie(o, r) {
    const S = nvStatic(selNv()) || {};
    const perLane = { 1: 0.25, 2: 0.5, 3: 0.985, 4: 1.969, 5: 3.938, 6: 7.563 }[S.pcie_max_gen_link] || 1.969;
    const theo = perLane * (S.pcie_max_width || 16);
    o.innerHTML = hbars([
      ["link limit (theory)", theo, "#3b4a60", `Gen${S.pcie_max_gen_link} x${S.pcie_max_width}`],
      [T("pinned", "pinned CPU → GPU"), r.pinned.h2d_gb_s, "#fb923c"], [T("pinned", "pinned GPU → CPU"), r.pinned.d2h_gb_s, "#fb923c"],
      ["pageable CPU → GPU", r.pageable.h2d_gb_s, "#7c5a3a"], ["pageable GPU → CPU", r.pageable.d2h_gb_s, "#7c5a3a"],
    ], theo, (v) => fn(v, 1) + " GB/s") +
      `<div class="note" style="margin-top:8px">Pinned memory is <b>${fn(r.pinned.h2d_gb_s / r.pageable.h2d_gb_s, 1)}×</b> faster: the copy engine reads it directly by DMA, while pageable memory is first copied into a hidden pinned buffer by the CPU. ${S.pcie_max_gen_gpu > S.pcie_max_gen_link ? `Your GPU supports Gen${S.pcie_max_gen_gpu} but the slot/CPU link tops out at Gen${S.pcie_max_gen_link}.` : ""}</div>`;
  },
  launch(o, r) {
    o.innerHTML = `<div class="row"><div><div class="dim">GPU time per launch</div><div class="big-num">${fn(r.gpu_us_per_launch, 2)} <small class="dim" style="font-size:14px">µs</small></div></div>
      <div><div class="dim">CPU time to submit one</div><div class="big-num">${fn(r.cpu_submit_us_per_launch, 2)} <small class="dim" style="font-size:14px">µs</small></div></div></div>
      <div class="note" style="margin-top:8px">So at most ~${fn(1e6 / Math.max(r.gpu_us_per_launch, r.cpu_submit_us_per_launch) / 1000)}k kernels per second, however small they are. With ${fn(31e12 * r.gpu_us_per_launch / 1e6 / 1e6, 0)} MFLOP of work possible in that time, a kernel has to be fairly big before launch cost stops mattering. That's why PyTorch fuses operations and uses CUDA Graphs.</div>`;
  },
  sustain(o, r) {
    o.innerHTML = `<canvas height="190" style="height:190px"></canvas><div class="note" style="margin-top:8px">${fn(r.first_tflops, 1)} → ${fn(r.last_tflops, 1)} TFLOPS over ${r.seconds} s (${r.samples.length} kernels). The Logs page has the clock-limiter changes recorded during the run.</div>`;
    const cv = $("canvas", o); const [g, w, h] = prepCanvas(cv, 190);
    const S = r.samples, mx = Math.max(...S.map((s) => s.tflops)) * 1.08, mn = 0, tm = S[S.length - 1].t;
    const L = 40, R = w - 8, Tp = 8, B = h - 20;
    g.font = "10px " + cssv("--mono"); g.fillStyle = cssv("--faint"); g.strokeStyle = cssv("--line");
    for (let i = 0; i <= 4; i++) { const y = Tp + ((B - Tp) * i) / 4; g.beginPath(); g.moveTo(L, y); g.lineTo(R, y); g.stroke(); g.fillText(fn(mx * (1 - i / 4), 0), 4, y + 3); }
    g.fillText("0 s", L, h - 5); g.fillText(fn(tm, 0) + " s", R - 24, h - 5);
    g.strokeStyle = cssv("--c-sm"); g.lineWidth = 1.8; g.beginPath();
    S.forEach((s, i) => { const x = L + (R - L) * (s.t / tm), y = B - (B - Tp) * ((s.tflops - mn) / (mx - mn)); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke();
  },
  jit(o, r) {
    const rows = Object.entries(r.kernels);
    o.innerHTML = `<table><thead><tr><th>kernel</th><th class="num">${T("registers", "regs/thread")}</th><th class="num">local (spill) B</th><th class="num">${T("occupancy", "blocks/SM @256")}</th><th class="num">PTX → SASS</th></tr></thead><tbody>
      ${rows.map(([k, v]) => `<tr><td class="mono">${k}</td><td class="num">${v.registers_per_thread}</td><td class="num">${v.local_bytes_per_thread}</td><td class="num">${v.blocks_per_sm_at_256_threads}</td><td class="num">compute_${v.ptx_version} → sm_${v.binary_version}</td></tr>`).join("")}</tbody></table>
      <div class="note" style="margin:10px 0">The PTX targets <b>sm_80</b> (Ampere). The driver JIT-compiled it to <b>sm_${rows[0][1].binary_version}</b> machine code for this chip in ${r.jit.jit_ms} ms (later runs hit the driver's cache). That's PTX forward-compatibility. ${r.jit.info_log ? "" : "The driver's JIT gives no text log; the register and occupancy numbers above come from the compiled kernels themselves."}</div>
      <div class="tabs" data-codetabs><button class="on" data-c="ptx">PTX (what I wrote)</button><button data-c="sass" ${r.sass ? "" : "disabled"}>SASS ${esc(r.sm || "")} (what the GPU runs)</button>${r.ptxas_log ? '<button data-c="log">ptxas report</button>' : ""}</div>
      <pre class="code" data-code="ptx">${hlPTX(r.ptx)}</pre>
      <pre class="code" data-code="sass" style="display:none">${r.sass ? hlSASS(r.sass) : esc(r.ptxas_log || "")}</pre>
      <pre class="code" data-code="log" style="display:none">${esc(r.ptxas_log || "")}</pre>
      ${r.sass ? "" : `<p class="faint" style="font-size:12px">${esc(r.ptxas_log || "Install the CUDA Toolkit to see SASS.")}</p>`}
      <p class="faint" style="font-size:12px;margin:6px 0 0">${T("sass", "SASS")} is produced by the CUDA Toolkit's ptxas + cuobjdump. Look for FFMA (fused multiply-add), HMMA (Tensor Core), LDG/STG (global memory loads/stores), S2R (reading %tid/%smid), BRA (branches).</p>`;
    $$("[data-codetabs] button", o).forEach((b) => b.onclick = () => { $$("[data-codetabs] button", o).forEach((x) => x.classList.toggle("on", x === b)); $$("[data-code]", o).forEach((p) => (p.style.display = p.dataset.code === b.dataset.c ? "" : "none")); });
  },
  device(o, r) {
    o.innerHTML = `<p class="dim" style="margin:0 0 6px">${esc(r.name)} · CUDA driver API ${r.driver_api_version} · ${fb(r.total_mem)} (${fb(r.free_mem)} free)</p>
      <div style="max-height:360px;overflow:auto"><table><tbody>${r.attributes.map((a) => `<tr><td class="mono" style="font-size:12px">${a.name}</td><td class="dim" style="font-size:12px">${esc(a.desc)}</td><td class="num">${fmtAttr(a)}</td></tr>`).join("")}</tbody></table></div>`;
  },
};
function fmtAttr(a) {
  if (a.value == null) return "–";
  if (/MEMORY|CACHE|SIZE/.test(a.name) && a.value >= 1024 && !/CLOCK|WIDTH|RATIO|COUNT|SUPPORTED/.test(a.name)) return `${a.value.toLocaleString()} <span class="faint">(${fb(a.value, 0)})</span>`;
  if (/CLOCK_RATE/.test(a.name)) return `${(a.value / 1000).toLocaleString()} MHz`;
  return a.value.toLocaleString();
}
function hlSASS(src) {
  return esc(src).split("\n").map((l) => {
    if (/Function :/.test(l)) return `<span class="l">${l}</span>`;
    if (/^\s*\.|code for|^\s*-+/.test(l)) return `<span class="c">${l}</span>`;
    return l.replace(/(\/\*[0-9a-f]{4}\*\/)/, '<span class="c">$1</span>')
      .replace(/\b([A-Z][A-Z0-9]*(?:\.[A-Z0-9_]+)*)(?=\s)/, '<span class="i">$1</span>')
      .replace(/\b(U?R\d+|U?RZ|P\d|PT|SR_[A-Z_.]+)\b/g, '<span class="r">$1</span>');
  }).join("\n");
}
function hlPTX(src) {
  return esc(src).split("\n").map((l) => {
    if (/^\s*\/\//.test(l)) return `<span class="c">${l}</span>`;
    return l.replace(/(\/\/.*)$/, '<span class="c">$1</span>')
      .replace(/^(\s*)(\.[a-z_]+)/, '$1<span class="d">$2</span>')
      .replace(/^(\s*)([A-Z0-9_]+:)/, '$1<span class="l">$2</span>')
      .replace(/^(\s*(?:@%p\d+\s+)?)([a-z][a-z0-9_.]*)/, '$1<span class="i">$2</span>')
      .replace(/(%[a-z]+\d*)/g, '<span class="r">$1</span>');
  }).join("\n");
}

// ================================================================== LOGS
const LOG_KINDS = ["all", "state", "clock", "thermal", "process", "lab", "experiment", "earn", "driver", "kill", "pcie", "memory", "gpu", "app"];
function setupLogs() {
  $("#lg-f").innerHTML = LOG_KINDS.map((k) => `<button data-k="${k}" class="${k === "all" ? "on" : ""}">${k}</button>`).join("");
  $$("#lg-f button").forEach((b) => b.onclick = () => { LOG_FILTER = b.dataset.k; $$("#lg-f button").forEach((x) => x.classList.toggle("on", x === b)); renderLogs(); });
  $("#lg-open").onclick = () => API.open_logs();
  $("#lg-drv").onclick = loadDriverLog;
  $("#lg-dir").textContent = STATIC.log_dir;
}
function logRow(e) {
  return `<div class="e ${e.level}"><span class="tm">${ftime(e.t)}</span><span class="kd">${e.kind}</span><span class="ti">${esc(e.title)}</span>${e.detail ? `<span class="dt">${esc(e.detail)}</span>` : ""}</div>`;
}
function renderLogs() {
  const list = EVENTS.filter((e) => LOG_FILTER === "all" || e.kind === LOG_FILTER).slice(-800).reverse();
  $("#lg-list").innerHTML = list.map(logRow).join("") || '<div class="empty">Nothing yet.</div>';
  if (!$("#lg-drvlist").children.length) loadDriverLog();
}
function appendLog(e) {
  if (LOG_FILTER !== "all" && e.kind !== LOG_FILTER) return;
  const el = $("#lg-list"); if ($(".empty", el)) el.innerHTML = "";
  el.insertAdjacentHTML("afterbegin", logRow(e));
}
async function loadDriverLog() {
  $("#lg-drvlist").innerHTML = '<div class="empty"><span class="spin"></span></div>';
  const r = await API.driver_events();
  $("#lg-drvlist").innerHTML = r.events.length ? r.events.map((e) => `<div class="e ${e.level === "Error" || e.level === "Critical" ? "error" : "warn"}" style="grid-template-columns:150px 1fr">
      <span class="tm">${new Date(e.time).toLocaleString([], { hour12: false })}</span><span class="ti">${esc(e.provider)} · event ${e.id} · ${e.level}</span>
      <span class="dt" style="grid-column:2">${esc(e.data.join(" · "))}</span><span class="dt" style="grid-column:2;color:var(--dim)">${esc(e.meaning)}</span></div>`).join("")
    : '<div class="empty">No GPU driver errors in the Windows System log. 👍</div>';
}

// ================================================================== GPU WEEK
const WK_DEFAULTS = { currency: "₹", rate_per_hour: 9, electricity_per_kwh: 8, platform_fee_pct: 15 };  // same as the network's 15% fee
function wkSettings() {
  try { return { ...WK_DEFAULTS, ...JSON.parse(localStorage.getItem("wk-settings") || "{}") }; } catch (_) { return { ...WK_DEFAULTS }; }
}
function wkSave(s) { try { localStorage.setItem("wk-settings", JSON.stringify(s)); } catch (_) {} }
async function renderWeek() {
  const st = await API.exp_status();
  const c = st.cfg || {};
  if (!c.consent || !c.consent.agreed) return renderConsent(st);
  const ago = st.last_sample ? Math.round(Date.now() / 1000 - st.last_sample) : null;
  const s = wkSettings();
  $("#wk-body").innerHTML = `
    <div class="panel" style="margin-bottom:12px;display:flex;gap:16px;align-items:center;flex-wrap:wrap">
      <div><span class="live-dot" style="background:${st.running ? "var(--ok)" : "var(--faint)"};animation:${st.running ? "" : "none"}"></span>
        <b>${st.running ? "Recording" : "Not recording"}</b> <span class="dim">· participant <span class="mono">${esc(c.participant)}</span> · since ${new Date((c.started || 0) * 1000).toLocaleString([], { hour12: false })} · every ${c.interval}s · ${st.files.length} day file(s), ${fb(st.bytes)}${ago != null ? ` · last sample ${ago < 120 ? ago + " s" : Math.round(ago / 60) + " min"} ago` : ""}</span></div>
      <div class="grow" style="flex:1"></div>
      <button class="btn" id="wk-run">${st.running ? "Pause recorder" : "Start recorder"}</button>
      <label class="ck"><input type="checkbox" id="wk-auto" ${st.autostart ? "checked" : ""}> start with Windows</label>
      <button class="btn primary" id="wk-exp">Export report (.zip)</button>
      <button class="btn" id="wk-dir">Open data folder</button>
      <button class="btn danger" id="wk-del">Withdraw & delete</button>
    </div>
    <div class="panel" style="margin-bottom:12px">
      <div class="toolbar" style="margin:0;gap:14px">
        <h3 style="margin:0">Your numbers ${Q("w_rate")}</h3>
        <label class="ck">currency <input type="text" data-k="currency" value="${esc(s.currency)}" style="min-width:0;width:50px"></label>
        <label class="ck">rental rate / GPU-hour <input type="text" data-k="rate_per_hour" value="${s.rate_per_hour}" style="min-width:0;width:70px"></label>
        <label class="ck">electricity / kWh <input type="text" data-k="electricity_per_kwh" value="${s.electricity_per_kwh}" style="min-width:0;width:70px"></label>
        <label class="ck">platform fee % <input type="text" data-k="platform_fee_pct" value="${s.platform_fee_pct}" style="min-width:0;width:60px"></label>
      </div>
    </div>
    <div id="wk-rep"><div class="empty"><span class="spin"></span></div></div>`;
  $("#wk-run").onclick = async () => { await API.exp_toggle(!st.running); renderWeek(); };
  $("#wk-auto").onchange = async (e) => { await API.exp_autostart(e.target.checked); renderWeek(); };
  $("#wk-dir").onclick = () => API.exp_open_folder();
  $("#wk-exp").onclick = async () => {
    const p = await API.exp_export(wkSettings());
    openModal(`<h2>Report exported</h2><p class="dim">Saved to</p><p class="mono">${esc(p)}</p><p class="dim">It contains the raw samples (CSV), summary.json (every number on this page), consent.json and the benchmark. Open it and check it before you send it to anyone.</p><div class="acts"><button class="btn primary" data-x>OK</button></div>`);
  };
  $("#wk-del").onclick = () => openModal(`<h2>Withdraw from GPU Week?</h2><p class="dim">This stops the recorder, removes it from Windows start-up and permanently deletes every recorded sample on this PC.</p>
    <div class="acts"><button class="btn" data-x>Cancel</button><button class="btn danger" data-go>Delete everything</button></div>`,
    (d) => { $("[data-go]", d).onclick = async () => { await API.exp_withdraw(true); closeModal(); renderWeek(); }; });
  $$("#wk-body [data-k]").forEach((i) => i.onchange = () => {
    const n = wkSettings(); n[i.dataset.k] = i.dataset.k === "currency" ? i.value : parseFloat(i.value) || 0; wkSave(n); drawWeekReport();
  });
  drawWeekReport(c);
}
async function drawWeekReport(cfg) {
  const s = wkSettings();
  const r = await API.exp_summary(s);
  const box = $("#wk-rep");
  if (!box) return;
  if (r.empty) { box.innerHTML = `<div class="panel empty">No samples yet. The recorder writes one every few seconds, so come back in a minute. The real picture needs a few days, ideally a full week.</div>`; return; }
  const cur = esc(s.currency), m = (v) => `${cur}${fn(v, v < 100 ? 2 : 0)}`;
  const H = r.hours, Tm = r.thermal, E = r.earnings;
  const hh = (v) => (v < 1 ? fn(v * 60) + " min" : fn(v, 1) + " h");
  const pctObs = (v) => fn((100 * v) / Math.max(r.period.observed_h, 1e-9)) + "%";
  const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  cfg = cfg || (await API.exp_status()).cfg;
  const B = cfg.benchmark;
  box.innerHTML = `
    <div class="grid tiles">
      ${tile("Observed", "w_observed", hh(r.period.observed_h), "", `${fn(r.period.observed_days, 1)} days · ${r.period.samples.toLocaleString()} samples`, null)}
      ${tile("Busy", "w_busy", hh(H.busy), "", `${pctObs(H.busy)} of on-time · ${hh(H.busy_per_day)}/day`, (100 * H.busy) / r.period.observed_h, "var(--c-load)")}
      ${tile("Rentable", "w_rentable", hh(H.rentable), "", `${pctObs(H.rentable)} of on-time · ${hh(H.rentable_per_day)}/day`, (100 * H.rentable) / r.period.observed_h, "var(--ok)")}
      ${tile("Idle while you're here", "w_present", hh(H.idle_while_present), "", pctObs(H.idle_while_present), (100 * H.idle_while_present) / r.period.observed_h, "var(--faint)")}
      ${tile("Hottest", "temp", Tm.max != null ? fn(Tm.max) : "–", "°C", `avg ${fn(Tm.avg_busy)} °C when busy · ${hh(Tm.h_over_80)} ≥ 80 °C`, null)}
      ${tile("Energy", "energy", fn(r.energy.kwh, 2), "kWh", `≈ ${m(r.energy.cost)} of electricity`, null)}
    </div>
    <div class="row" style="align-items:stretch;margin-bottom:12px">
      <div class="panel" style="flex:1 1 520px">
        <h3>When this GPU is free ${Q("w_heatmap")}</h3>
        <div style="display:grid;grid-template-columns:40px repeat(24,1fr);gap:2px;font-size:10.5px" class="mono">
          <span></span>${Array.from({ length: 24 }, (_, i) => `<span class="faint" style="text-align:center">${i % 3 === 0 ? i : ""}</span>`).join("")}
          ${r.heatmap.map((row, d) => `<span class="dim">${days[d]}</span>` + row.map((v, hr) => `<span title="${days[d]} ${hr}:00 · ${v == null ? "no data" : fn(v * 100) + "% rentable"}" style="height:18px;border-radius:3px;background:${v == null ? "var(--panel2)" : `rgba(52,211,153,${0.08 + 0.92 * v})`}"></span>`).join("")).join("")}
        </div>
        <p class="faint" style="font-size:12px;margin:8px 0 0">Grey = no recording at that hour yet. Bright green = GPU idle and you away for most of that hour.</p>
      </div>
      <div class="panel" style="flex:1 1 380px">
        <h3>What the idle time could earn ${Q("w_net")}</h3>
        <table><thead><tr><th></th><th class="num">recorded period</th><th class="num">per month (projected)</th></tr></thead><tbody>
          <tr><td>${T("w_rentable", "rentable hours")}</td><td class="num">${fn(E.period.hours, 1)}</td><td class="num">${fn(E.month.hours, 0)}</td></tr>
          <tr><td>gross (× ${cur}${s.rate_per_hour}/h)</td><td class="num">${m(E.period.gross)}</td><td class="num">${m(E.month.gross)}</td></tr>
          <tr><td>− platform fee (${s.platform_fee_pct}%)</td><td class="num">${m(E.period.fee)}</td><td class="num">${m(E.month.fee)}</td></tr>
          <tr><td>− electricity (${fn(r.energy.load_w)} W ${Q("w_load_w")} × ${cur}${s.electricity_per_kwh}/kWh)</td><td class="num">${m(E.period.electricity)}</td><td class="num">${m(E.month.electricity)}</td></tr>
          <tr><td><b>net to the owner</b></td><td class="num"><b>${m(E.period.net)}</b></td><td class="num"><b style="color:${E.month.net >= 0 ? "var(--ok)" : "var(--err)"}">${m(E.month.net)}</b></td></tr>
        </tbody></table>
        <p class="faint" style="font-size:11.5px;margin:8px 0 0">${esc(E.formula)}. Load power: ${esc(r.energy.load_w_source)}. These are estimates from your inputs, not an offer.</p>
      </div>
    </div>
    <div class="row" style="align-items:flex-start;margin-bottom:12px">
      <div class="panel" style="flex:1 1 420px">
        <h3>Health findings</h3>
        ${r.findings.length ? r.findings.map((f) => `<div style="margin-bottom:10px"><b style="color:${f.level === "warn" ? "var(--warn)" : f.level === "ok" ? "var(--ok)" : "var(--text)"}">${esc(f.title)}</b><div class="dim" style="font-size:13px">${esc(f.detail)}</div></div>`).join("") : '<div class="dim">Nothing worrying so far.</div>'}
        <div class="kv" style="margin-top:8px">
          <div class="k">${T("r_HwThermal", "slowed by heat")}</div><div class="v">${hh(Tm.h_thermal_limited)}</div>
          <div class="k">${T("r_SwPowerCap", "at the power limit")}</div><div class="v">${hh(Tm.h_power_capped)}</div>
          <div class="k">${T("fan", "fans at 100 %")}</div><div class="v">${hh(Tm.h_fan_100)}</div>
          <div class="k">${T("xid", "driver errors")}</div><div class="v">${r.driver_errors}</div>
        </div>
      </div>
      <div class="panel" style="flex:1 1 380px">
        <h3>${T("w_node", "Node card")}: what a renter would see</h3>
        <div class="kv">
          <div class="k">GPU</div><div class="v">${esc(r.gpu)}</div>
          ${B ? `<div class="k">${T("tflops", "FP32")}</div><div class="v">${B.compute?.fp32 ? fn(B.compute.fp32.tflops, 1) + " TFLOPS" : "–"}</div>
          <div class="k">${T("tensor_core", "Tensor FP16")}</div><div class="v">${B.compute?.tensor_fp16_fp16acc ? fn(B.compute.tensor_fp16_fp16acc.tflops, 0) + " TFLOPS" : "n/a"}</div>
          <div class="k">${T("bandwidth", "VRAM bandwidth")}</div><div class="v">${B.bandwidth?.gb_per_s ? fn(B.bandwidth.gb_per_s) + " GB/s" : "–"}</div>
          <div class="k">${T("pcie", "PCIe (pinned)")}</div><div class="v">${B.pcie?.pinned ? fn(B.pcie.pinned.h2d_gb_s, 1) + " GB/s" : "–"}</div>` : `<div class="k">benchmark</div><div class="v"><button class="btn sm" id="wk-bench">Run once (≈10 s)</button></div>`}
          <div class="k">${T("vram", "VRAM")}</div><div class="v">${fb((r.machine.gpus[0] || {}).mem_total)}</div>
          <div class="k">${T("w_rentable", "available")}</div><div class="v">${hh(H.rentable_per_day)} / day</div>
          <div class="k">${T("temp", "runs at")}</div><div class="v">${Tm.avg_busy != null ? fn(Tm.avg_busy) + " °C when busy" : "–"}</div>
        </div>
        ${r.apps.length ? `<h3 style="margin-top:14px">Apps that kept it busy</h3>${r.apps.map(([a, v]) => `<div class="eng"><span class="n">${esc(a)}</span><div class="bar"><i style="width:${(100 * v) / r.apps[0][1]}%"></i></div><span class="p">${hh(v)}</span></div>`).join("")}` : ""}
      </div>
    </div>
    <div class="panel">
      <h3>Day by day</h3>
      <table><thead><tr><th>day</th><th class="num">on</th><th class="num">busy</th><th class="num">rentable</th><th class="num">energy</th></tr></thead><tbody>
      ${r.days.map((d) => `<tr><td>${d.day}</td><td class="num">${hh(d.obs)}</td><td class="num">${hh(d.busy)}</td><td class="num">${hh(d.rent)}</td><td class="num">${fn(d.kwh, 2)} kWh</td></tr>`).join("")}</tbody></table>
      <p class="faint" style="font-size:12px;margin:10px 0 0">Definitions: ${Object.entries(r.definitions).map(([k, v]) => `<b>${k}</b> = ${esc(v)}`).join(" · ")}</p>
    </div>
    ${r.offline ? `<div class="panel" style="margin-top:12px">
      <h3>When it wasn't recording ${Q("w_off")}</h3>
      <div class="row" style="gap:18px;margin-bottom:10px">${Object.entries(r.offline.hours).map(([k, v]) => `<div><div class="dim" style="font-size:12px">${esc(k)}</div><div class="mono" style="font-size:18px">${hh(v)} <span class="faint" style="font-size:12px">× ${r.offline.counts[k]}</span></div></div>`).join("") || '<span class="dim">No gaps: recorded continuously.</span>'}
        <div><div class="dim" style="font-size:12px">Windows says</div><div class="mono" style="font-size:13px">${r.offline.boots} boots · ${r.offline.sleeps} sleeps · <span style="color:${r.offline.crashes ? "var(--warn)" : "inherit"}">${r.offline.crashes} crashes</span></div></div></div>
      ${r.offline.gaps.length ? `<table><thead><tr><th>from</th><th>to</th><th class="num">length</th><th>why</th></tr></thead><tbody>${r.offline.gaps.slice().reverse().slice(0, 12).map((g) => `<tr><td class="mono">${g.from.replace("T", " ")}</td><td class="mono">${g.ongoing ? "now" : g.to.replace("T", " ")}</td><td class="num">${hh(g.hours)}</td><td>${esc(g.why)}</td></tr>`).join("")}</tbody></table>` : ""}
    </div>` : ""}`;
  const b = $("#wk-bench");
  if (b) b.onclick = async () => { b.disabled = true; b.innerHTML = '<span class="spin"></span>'; await API.exp_benchmark(); drawWeekReport(); };
}
function renderConsent(st) {
  $("#wk-body").innerHTML = `<div class="panel" style="max-width:860px">
    <h2>Join the GPU Week experiment ${Q("w_consent")}</h2>
    <p class="dim">For about a week, GPU Scope quietly records how this GPU is used, a few times a minute, in the background. At the end you get a report: when your GPU is busy, when it sits idle, how hot it runs, what it costs in power, and what its idle time could earn if it were rented out.</p>
    <div class="row" style="align-items:flex-start">
      <div style="flex:1 1 360px"><h3 style="color:var(--ok)">Recorded</h3><ul style="margin:0;padding-left:18px;font-size:13.5px">
        <li>GPU load, memory use, temperature, power, clocks, fan</li><li>Why the GPU slowed down (heat, power limit)</li>
        <li>Seconds since you last touched the keyboard or mouse: <b>a number only</b>, never what you typed</li>
        <li>Which app used the GPU most <i>(only if you tick the box below; otherwise a scrambled code)</i></li></ul></div>
      <div style="flex:1 1 360px"><h3 style="color:var(--err)">Never recorded</h3><ul style="margin:0;padding-left:18px;font-size:13.5px">
        <li>Keystrokes, screenshots, files, browsing, messages</li><li>Your name, accounts or location</li>
        <li>Nothing is uploaded: data stays in <span class="mono">${esc(st.folder)}</span> until <b>you</b> export a zip and choose to send it</li></ul></div>
    </div>
    <div style="display:flex;flex-direction:column;gap:8px;margin:16px 0">
      <label class="ck"><input type="checkbox" id="cs-apps"> Include app names (e.g. "chrome.exe", "game.exe"): makes the report more useful</label>
      <label class="ck"><input type="checkbox" id="cs-bench" checked> Run a 10-second speed benchmark once (briefly puts full load on the GPU)</label>
      <label class="ck"><input type="checkbox" id="cs-auto" checked> Keep recording after restarts (starts with Windows; remove any time)</label>
      <label class="ck">Record every <select id="cs-int"><option value="5" selected>5 s</option><option value="10">10 s</option><option value="30">30 s</option></select> (the recorder uses well under 1 % CPU)</label>
    </div>
    <div class="note" style="margin-bottom:14px">You can pause, stop, or <b>withdraw & delete everything</b> from this page at any time.</div>
    <button class="btn primary big" id="cs-go">I agree: start recording</button>
  </div>`;
  $("#cs-go").onclick = async () => {
    $("#cs-go").disabled = true; $("#cs-go").innerHTML = '<span class="spin"></span> starting…';
    await API.exp_consent({ include_apps: $("#cs-apps").checked, benchmark: $("#cs-bench").checked, autostart: $("#cs-auto").checked, interval: +$("#cs-int").value });
    renderWeek();
  };
}

// ================================================================== EARN (host agent)
let EARN_TICK = 0;
async function renderEarn() {
  const st = await API.agent_status();
  const c = st.cfg;
  const running = st.state !== "stopped" && st.state !== "error";
  $("#earn-body").innerHTML = `
    <div class="row" style="align-items:flex-start">
      <div class="panel" style="flex:1 1 420px">
        <h3>Connection ${Q("e_earn")}</h3>
        <div style="display:grid;grid-template-columns:150px 1fr;gap:8px 12px;align-items:center;font-size:13px">
          <span class="dim">Network (coordinator)</span><input type="text" id="ag-server" value="${esc(c.server)}">
          <span class="dim">This PC's name</span><input type="text" id="ag-name" value="${esc(c.name || "")}" placeholder="e.g. aman-5070">
          <span class="dim">ComfyUI for rented jobs</span><input type="text" id="ag-comfy" value="${esc(c.comfy_url)}">
          <span class="dim">Only when I'm away</span><label class="ck"><input type="checkbox" id="ag-away" ${c.only_when_away ? "checked" : ""}> no keyboard/mouse for <input type="text" id="ag-mins" value="${c.away_minutes}" style="min-width:0;width:44px"> min</label>
        </div>
        <p class="faint" style="font-size:12px">Use a separate ComfyUI just for rented jobs (e.g. a second copy on port 8189), not the one you work in. The agent also refuses to submit while that ComfyUI already has queued work.</p>
        <div class="toolbar" style="margin:10px 0 0">
          ${running ? `<button class="btn danger" id="ag-stop">Stop earning</button>` : `<button class="btn primary big" id="ag-start">${st.registered ? "Start earning" : "Join network & start"}</button>`}
          <button class="btn" id="ag-dash">Open network dashboard</button>
        </div>
      </div>
      <div class="panel" style="flex:1 1 420px" id="ag-status"></div>
    </div>
    <div class="row" style="align-items:flex-start;margin-top:12px">
      <div class="panel" style="flex:1 1 520px;max-height:440px;overflow:auto"><h3>Your earnings statement (from the public ledger)</h3><div id="ag-me" class="dim">Not connected yet.</div></div>
      <div class="panel log" style="flex:1 1 420px;max-height:440px;overflow:auto;padding:0"><div style="padding:12px 14px 4px"><h3 style="margin:0">Agent activity</h3></div><div id="ag-log"></div></div>
    </div>`;
  const cfg = () => ({ server: $("#ag-server").value.trim(), name: $("#ag-name").value.trim(), comfy_url: $("#ag-comfy").value.trim(),
                       only_when_away: $("#ag-away").checked, away_minutes: Math.max(1, parseInt($("#ag-mins").value) || 10) });
  $("#ag-start") && ($("#ag-start").onclick = async () => { await API.agent_start(cfg()); renderEarn(); });
  $("#ag-stop") && ($("#ag-stop").onclick = async () => { await API.agent_stop(); renderEarn(); });
  $("#ag-dash").onclick = () => API.open_url($("#ag-server").value.trim());
  EARN_TICK = 0;
  updateEarn(st);
}
async function updateEarn(st) {
  if (!$("#ag-status")) return;
  st = st || (await API.agent_status());
  const stColor = /error|offline/.test(st.state) ? "var(--err)" : /running/.test(st.state) ? "var(--ok)" : "var(--accent)";
  $("#ag-status").innerHTML = `<h3>Status</h3>
    <div class="big-num" style="font-size:20px;color:${stColor}">${esc(st.state)}</div>
    <div class="kv" style="margin-top:10px">
      <div class="k">host id</div><div class="v">${esc(st.cfg.host_id || "not registered")}</div>
      <div class="k">${T("e_proof", "proof-of-GPU")}</div><div class="v">${st.verified == null ? "–" : st.verified ? '<span style="color:var(--ok)">passed</span>' : '<span style="color:var(--warn)">pending / failed</span>'}</div>
      <div class="k">current job</div><div class="v">${st.job ? `${esc(st.job.id)} · ${esc(st.job.type)} · ${fn(Date.now() / 1000 - st.job.started)} s` : "–"}</div>
      ${st.error ? `<div class="k">last error</div><div class="v" style="color:var(--err)">${esc(st.error)}</div>` : ""}
    </div>`;
  $("#ag-log").innerHTML = st.events.slice().reverse().map((e) => `<div class="e ${e.level}" style="grid-template-columns:70px 1fr"><span class="tm">${ftime(e.t)}</span><span class="ti">${esc(e.msg)}</span></div>`).join("") || '<div class="empty">Nothing yet.</div>';
  if (st.registered && EARN_TICK++ % 5 === 0) {
    const me = await API.agent_me();
    if (!me || me.error) { $("#ag-me").innerHTML = `<span class="dim">${esc(me?.error || "network unreachable")}</span>`; return; }
    const R = me.reliability || {};
    $("#ag-me").innerHTML = `<div class="row" style="gap:22px;margin-bottom:10px">
        <div><div class="dim" style="font-size:12px">balance</div><div class="big-num" style="font-size:22px">₹${fn(me.balance / 100, 2)}</div></div>
        <div><div class="dim" style="font-size:12px">tier</div><div class="big-num" style="font-size:22px">${esc(me.tier)}</div></div>
        <div><div class="dim" style="font-size:12px">reliability</div><div class="big-num" style="font-size:22px">${fn(R.score, 3)}</div></div>
        <div><div class="dim" style="font-size:12px">jobs done / dropped</div><div class="big-num" style="font-size:22px">${me.jobsDone} / ${me.jobsDropped}</div></div></div>
      <p class="faint" style="font-size:12px;margin:0 0 8px">score = ${esc(R.formula || "")} · parts ${esc(JSON.stringify(R.parts || {}))}</p>
      <table><thead><tr><th>#</th><th>what</th><th>job</th><th class="num">amount</th><th class="num">balance</th><th>entry hash</th></tr></thead><tbody>
      ${me.statement.slice().reverse().map((e) => `<tr><td class="mono">${e.seq}</td><td>${esc(e.type)}<div class="faint" style="font-size:11px">${esc(e.memo || "")}</div></td><td class="mono">${esc(e.ref || "")}</td><td class="num" style="color:${e.delta >= 0 ? "var(--ok)" : "var(--err)"}">${e.delta >= 0 ? "+" : ""}₹${fn(e.delta / 100, 2)}</td><td class="num">₹${fn(e.balance / 100, 2)}</td><td class="mono faint" style="font-size:11px">${esc(e.hash.slice(0, 12))}…</td></tr>`).join("") || '<tr><td colspan="6" class="empty">No earnings yet.</td></tr>'}</tbody></table>`;
  }
}

// ================================================================== SPECS
function renderSpecs() {
  const nvi = selNv();
  const ad = selAdapter();
  if (nvi == null) {
    $("#sp-body").innerHTML = specGroup("Adapter (Windows / DXGI)", [["Name", ad.name, "Windows"], ["Vendor", `${ad.vendor} (${hex4(ad.vendor_id)})`, "Windows"], ["Device ID", hex4(ad.device_id), "Windows"],
      [T("dedicated", "Dedicated memory"), fb(ad.dedicated_vram), "Windows"], [T("shared_mem", "Shared system memory"), fb(ad.shared_sys), "Windows"], ["LUID", ad.luid, "Windows"]]);
    return;
  }
  const S = nvStatic(nvi), A = attrMap(STATIC.lab_device || {}), has = Object.keys(A).length > 0;
  const sms = A.MULTIPROCESSOR_COUNT || S.sms_est;
  const memGbps = (S.max_clocks.mem * 2) / 1000;
  const bw = (S.max_clocks.mem * 1e6 * 2 * S.bus_width) / 8 / 1e9;
  const isBwGeForce = S.arch === "Blackwell" && (S.cc || "").startsWith("12");
  let html = !has ? `<div class="note warn" style="margin-bottom:12px">Some rows come from the chip through the Kernel Lab device test, which runs automatically at start-up. If they're missing, run Kernel Lab → "Every hardware attribute".</div>` : "";
  html += specGroup("Identity", [["Name", S.name, "NVML"], [T("arch", "Architecture"), S.arch, "NVML"], [T("cc", "Compute capability"), `${S.cc} (sm_${(S.cc || "").replace(".", "")})`, "NVML"],
    isBwGeForce && /5070(?! Ti)/.test(S.name) ? [T("die", "Die"), "GB205", "published"] : null,
    ["UUID", S.uuid, "NVML"], [T("vbios", "VBIOS"), S.vbios, "NVML"], ["PCI bus", S.pci_bus_id, "NVML"], ["PCI device / subsystem", `${hex4((S.pci_device_id >>> 16))} / ${"0x" + (S.pci_subsys_id >>> 0).toString(16).toUpperCase()}`, "NVML"]]);
  html += specGroup("Compute", [[T("sm", "SMs"), sms, has ? "CUDA" : "derived"], [T("cuda_core", "CUDA cores"), S.cuda_cores, "NVML"], [T("tensor_core", "Tensor Cores"), sms * 4, "derived"], [T("rt_core", "RT cores"), sms, "derived"],
    [T("warp", "Warp size"), A.WARP_SIZE, "CUDA"], ["Max threads per SM", A.MAX_THREADS_PER_MULTIPROCESSOR, "CUDA"], ["Max threads per block", A.MAX_THREADS_PER_BLOCK, "CUDA"],
    ["Max blocks per SM", A.MAX_BLOCKS_PER_MULTIPROCESSOR, "CUDA"], [T("registers", "Registers per SM"), A.MAX_REGISTERS_PER_MULTIPROCESSOR?.toLocaleString(), "CUDA"],
    ["Registers per block", A.MAX_REGISTERS_PER_BLOCK?.toLocaleString(), "CUDA"],
    ["Peak FP32", S.cuda_cores && A.CLOCK_RATE ? `${fn((S.cuda_cores * 2 * A.CLOCK_RATE) / 1e9, 1)} TFLOPS at ${A.CLOCK_RATE / 1000} MHz` : "–", "derived"],
    ["Concurrent kernels", A.CONCURRENT_KERNELS ? "yes" : "no", "CUDA"], ["Async copy engines", A.ASYNC_ENGINE_COUNT, "CUDA"],
    [T("tdr", "Kernel run-time limit"), A.KERNEL_EXEC_TIMEOUT ? "yes: Windows TDR watchdog (~2 s)" : "no", "CUDA"]]);
  html += specGroup("Memory", [[T("vram", "VRAM"), fb(S.mem_total, 2), "NVML"], [T("reserved", "Reserved by driver"), fb(S.mem_reserved), "NVML"],
    isBwGeForce ? [T("gddr7", "Memory type"), "GDDR7", "published"] : null,
    [T("bus_width", "Bus width"), `${S.bus_width}-bit (${Math.round(S.bus_width / 32)} chips × 32-bit)`, "NVML"],
    [T("mem_clock", "Memory clock"), `${S.max_clocks.mem} MHz → ${fn(memGbps, 0)} Gbps per pin`, "NVML"],
    [T("bandwidth", "Peak bandwidth"), `${fn(bw)} GB/s`, "derived"],
    [T("l2", "L2 cache"), A.L2_CACHE_SIZE ? fb(A.L2_CACHE_SIZE, 0) : "–", "CUDA"],
    [T("l1", "Shared memory per SM"), A.MAX_SHARED_MEMORY_PER_MULTIPROCESSOR ? fb(A.MAX_SHARED_MEMORY_PER_MULTIPROCESSOR, 0) : "–", "CUDA"],
    ["Shared memory per block (default / opt-in)", A.MAX_SHARED_MEMORY_PER_BLOCK ? `${fb(A.MAX_SHARED_MEMORY_PER_BLOCK, 0)} / ${fb(A.MAX_SHARED_MEMORY_PER_BLOCK_OPTIN, 0)}` : "–", "CUDA"],
    ["Constant memory", A.TOTAL_CONSTANT_MEMORY ? fb(A.TOTAL_CONSTANT_MEMORY, 0) : "–", "CUDA"],
    ["Persisting-L2 max", A.MAX_PERSISTING_L2_CACHE_SIZE ? fb(A.MAX_PERSISTING_L2_CACHE_SIZE, 0) : "–", "CUDA"],
    [T("bar1", "BAR1 window"), `${fb(S.bar1_total)} ${S.bar1_total >= S.mem_total ? "· Resizable BAR is ON" : "· Resizable BAR off"}`, "NVML"]]);
  html += specGroup("Clocks", [[T("sm_clock", "Max graphics / SM clock"), `${S.max_clocks.graphics} / ${S.max_clocks.sm} MHz`, "NVML"], [T("video_clock", "Max video clock"), `${S.max_clocks.video} MHz`, "NVML"],
    ["Rated peak SM clock", A.CLOCK_RATE ? `${A.CLOCK_RATE / 1000} MHz` : "–", "CUDA"],
    ["Memory clock steps", (S.mem_clocks_supported || []).join(", ") + " MHz", "NVML"]]);
  if (S.perf_levels?.length) {
    html += `<div class="panel specgrp"><h3>${T("perf_levels", "Performance levels")} <span class="src">NVML</span></h3><table><thead><tr><th>level</th><th class="num">graphics clock range</th><th class="num">memory clock</th><th class="num">memory transfer rate</th></tr></thead><tbody>
      ${S.perf_levels.map((p) => `<tr><td>${p.perf}</td><td class="num">${p.nvclockmin}–${p.nvclockmax} MHz</td><td class="num">${p.memclock} MHz</td><td class="num">${p.memTransferRate} MT/s</td></tr>`).join("")}</tbody></table></div>`;
  }
  html += specGroup("Power", [[T("tgp", "Power limit (default)"), `${fn(S.power_default_w)} W`, "NVML"], ["Adjustable range", `${fn(S.power_min_w)}–${fn(S.power_max_w)} W`, "NVML"], [T("fan", "Fans"), S.num_fans, "NVML"]]);
  html += specGroup("Bus", [[T("pcie_gen", "PCIe: GPU supports"), `Gen${S.pcie_max_gen_gpu}`, "NVML"], [T("pcie_gen", "PCIe: link max (slot/CPU)"), `Gen${S.pcie_max_gen_link} x${S.pcie_max_width}`, "NVML"]]);
  html += specGroup("Driver & OS", [["Driver", S.driver, "NVML"], ["CUDA driver version", S.cuda_driver, "NVML"], [T("nvml", "NVML"), S.nvml, "NVML"], [T("driver_model", "Driver model"), S.driver_model, "NVML"],
    [T("compute_mode", "Compute mode"), S.compute_mode, "NVML"], ["Display attached", S.display_active ? "yes" : "no", "NVML"]]);
  html += specGroup("All graphics adapters in this PC", STATIC.adapters.map((a) => [a.name, `${a.vendor} · ${fb(a.dedicated_vram)} dedicated · ${fb(a.shared_sys)} shared · ${a.luid}`, "Windows"]));
  $("#sp-body").innerHTML = html;
}
function specGroup(title, rows) {
  return `<div class="panel specgrp"><h3>${title}</h3><table><tbody>${rows.filter(Boolean).map(([k, v, s]) => `<tr><td>${k}</td><td>${v ?? "–"}</td><td style="text-align:right"><span class="src">${s}</span></td></tr>`).join("")}</tbody></table></div>`;
}

// ================================================================== LEARN
function renderLearn() {
  $("#ln-body").innerHTML = `
  <div class="row" style="align-items:stretch;margin-bottom:14px">
    <div class="panel" style="flex:1 1 460px">
      <h2>How GPU Scope sees your GPU</h2>
      <p class="dim">The monitor itself runs on your CPU, on purpose: it asks, it doesn't add load. It uses three windows into the hardware:</p>
      <ol style="padding-left:18px;margin:0">
        <li><b>${T("nvml", "NVML")}</b> → NVIDIA kernel driver → the GPU's on-board microcontroller, which keeps the sensors: temperatures, clocks, power, limiters, PCIe traffic, memory.</li>
        <li><b>${T("pdh", "Windows GPU counters")}</b> → the Windows (${T("wddm", "WDDM")}) scheduler: which process uses which engine and how much memory, for <i>every</i> GPU including your AMD one.</li>
        <li><b>${T("cuda_api", "CUDA Driver API")}</b> → ${T("ptx", "PTX")} → driver ${T("jit", "JIT")} → ${T("sass", "SASS")} → the SMs. This is the only part that runs on the GPU, and only when you press Run in the Kernel Lab.</li>
      </ol>
    </div>
    <div class="panel" style="flex:1 1 460px">
      <h2>What no monitor can show (and how to get it)</h2>
      <p class="dim" style="margin-top:0">NVIDIA doesn't let one program silently watch another program's GPU code. So no tool, this one included, can show the kernels ComfyUI or a game is running just by watching. To see that level you launch the program <i>under</i> a profiler:</p>
      <ul style="padding-left:18px;margin:0">
        <li>${T("nsight", "Nsight Systems")}: a timeline of every kernel, copy and sync: <span class="mono">nsys profile -o trace python main.py</span></li>
        <li>${T("nsight", "Nsight Compute")}: one kernel in full depth: cache hit rates, stall reasons, SASS line by line: <span class="mono">ncu python main.py</span></li>
        <li>PyTorch: <span class="mono">torch.profiler</span> prints every CUDA kernel name and its time.</li>
      </ul>
      <p class="dim">Both Nsight tools are free from NVIDIA. Per-SM live load and per-kernel names for other apps exist only inside those profilers.</p>
    </div>
  </div>
  <div class="toolbar"><input type="search" id="ln-q" placeholder="Search ${Object.keys(TERMS).length} terms…"><div class="tabs" id="ln-g" style="margin:0"></div></div>
  <div class="gloss" id="ln-list"></div>`;
  const groups = Object.keys(GROUPS);
  let gsel = "all";
  $("#ln-g").innerHTML = ["all", ...groups].map((g) => `<button data-g="${g}" class="${g === "all" ? "on" : ""}">${g === "all" ? "All" : GROUPS[g].name}</button>`).join("");
  const draw = () => {
    const q = $("#ln-q").value.toLowerCase();
    const hl = (s) => (q ? esc(s).replace(new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi"), (m) => `<mark>${m}</mark>`) : esc(s));
    $("#ln-list").innerHTML = groups.filter((g) => gsel === "all" || g === gsel).map((g) => {
      const items = Object.entries(TERMS).filter(([, t]) => t[0] === g && (!q || (t[1] + " " + t[2]).toLowerCase().includes(q)));
      if (!items.length) return "";
      return `<div class="panel grp"><h2><span class="gtag" style="background:${GROUPS[g].color}"></span>${GROUPS[g].name}</h2><p class="dim" style="margin:-6px 0 4px;font-size:12.5px">${GROUPS[g].blurb}</p>
        ${items.map(([, t]) => `<div class="term"><b>${hl(t[1])}</b><span>${hl(t[2])}</span></div>`).join("")}</div>`;
    }).join("") || '<div class="empty">No matching terms.</div>';
  };
  $("#ln-q").addEventListener("input", draw);
  $$("#ln-g button").forEach((b) => b.onclick = () => { gsel = b.dataset.g; $$("#ln-g button").forEach((x) => x.classList.toggle("on", x === b)); draw(); });
  draw();
}
window.addEventListener("resize", () => renderView());
