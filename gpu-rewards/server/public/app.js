"use strict";
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const rs = (p) => `₹${((p || 0) / 100).toFixed(2)}`;
const tm = (t) => new Date(t).toLocaleTimeString([], { hour12: false });
let TOKEN = null; try { TOKEN = localStorage.getItem("renterToken"); } catch (_) {}
let NET = null;

async function api(method, path, body) {
  const r = await fetch(path, { method, headers: { "content-type": "application/json", ...(TOKEN ? { authorization: "Bearer " + TOKEN } : {}) }, body: body ? JSON.stringify(body) : undefined });
  const j = r.status === 204 ? null : await r.json();
  if (!r.ok) throw new Error(j?.error || r.statusText);
  return j;
}

$$("#nav a").forEach((a) => a.onclick = () => {
  $$("#nav a").forEach((x) => x.classList.toggle("on", x === a));
  $$(".view").forEach((v) => v.classList.toggle("on", v.id === "v-" + a.dataset.v));
  ({ ledger: loadLedger, rent: loadAcct, how: loadRules })[a.dataset.v]?.();
});

// ------------------------------------------------------------------ network
async function loadNet() {
  NET = await api("GET", "/v1/network");
  const on = NET.hosts.filter((h) => h.online);
  $("#stats").innerHTML = [
    ["GPUs online", `${on.length} / ${NET.hosts.length}`], ["verified", NET.hosts.filter((h) => h.verified).length],
    ["jobs queued / running", `${NET.queue.queued} / ${NET.queue.running}`], ["jobs done / failed", `${NET.queue.done} / ${NET.queue.failed}`],
    ["ledger entries", NET.ledger.entries], ["platform fees", rs(NET.fees)],
  ].map(([k, v]) => `<div class="panel stat"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");
  $("#hosts").innerHTML = NET.hosts.map((h) => {
    const c = h.card || {}, L = h.live || {};
    return `<div class="panel host"><div class="top"><div><span class="dot ${h.online ? "on" : ""}"></span><b>${esc(h.name)}</b> <span class="faint mono">${h.id}</span></div>
      <div class="row" style="gap:6px">${h.verified ? '<span class="badge ok">proof ✓</span>' : h.proof ? '<span class="badge err">proof failed</span>' : '<span class="badge warn">proof pending</span>'}<span class="badge">${esc(h.tier)}</span></div></div>
      <div class="gpu">${esc(c.gpu || "GPU")} · ${c.vramGB || "?"} GB${c.comfyui ? " · ComfyUI" : ""}${c.models?.length ? ` · ${c.models.length} models` : ""}</div>
      <div class="kv">
        <span class="k">now</span><span class="v">${h.online ? `${esc(L.state || "")}${L.util != null ? ` · ${L.util}% · ${L.temp}°C · ${Math.round(L.power_w || 0)} W` : ""}` : "offline"}</span>
        <span class="k">reliability</span><span class="v">${h.reliability?.score ?? "–"} <span class="faint">(${h.jobsDone} done / ${h.jobsDropped} dropped)</span></span>
        ${h.proof ? `<span class="k">proof</span><span class="v">${h.proof.pass ? `${h.proof.memMB} MB VRAM checked · ${Math.round(h.proof.memGBs || 0)} GB/s` : `<span style="color:var(--err)">rejected: ${esc(h.proof.reasons.join(", "))}: gets no paid work</span>`}</span>` : ""}
        ${c.rentableHoursPerDay ? `<span class="k">free</span><span class="v">${c.rentableHoursPerDay} h/day (GPU Week)</span>` : ""}
        <span class="k">floor</span><span class="v">${h.floor ? rs(h.floor.floor) + "/h" : "–"} <span class="faint">(own electricity +25%)</span></span>
        ${h.currentJob ? `<span class="k">job</span><span class="v">${esc(h.currentJob)}</span>` : ""}
      </div></div>`;
  }).join("") || '<div class="panel dim">No hosts yet. Open GPU Scope → Earn on a PC with an NVIDIA GPU and point it at this address.</div>';
}
function feed(msg, t = Date.now()) {
  const f = $("#feed");
  f.insertAdjacentHTML("afterbegin", `<div><span class="t">${tm(t)}</span>${esc(msg)}</div>`);
  while (f.children.length > 200) f.lastChild.remove();
}
function live() {
  const es = new EventSource("/v1/events");
  es.addEventListener("hello", () => { $("#live").textContent = "● live"; $("#live").style.color = "var(--accent)"; });
  for (const ev of ["job", "host", "ledger"]) es.addEventListener(ev, (e) => { const d = JSON.parse(e.data); if (d.msg) feed(d.msg, d.t); refreshSoon(); });
  es.addEventListener("hostlive", () => refreshSoon(4000));
  es.onerror = () => { $("#live").textContent = "reconnecting…"; $("#live").style.color = "var(--warn)"; };
}
let rt = null;
function refreshSoon(ms = 400) { clearTimeout(rt); rt = setTimeout(() => { loadNet(); if ($("#v-rent").classList.contains("on")) loadAcct(); }, ms); }

// ------------------------------------------------------------------ renter
async function loadAcct() {
  if (!TOKEN) {
    $("#acct").innerHTML = `<div class="panel" style="max-width:520px"><h2>Create a renter account</h2><div class="row"><input id="rname" placeholder="your name / company"><button class="btn primary" id="mk">Create</button></div><p class="faint" style="font-size:12px">You get a private token stored in this browser. Losing it means losing access to this test account.</p></div>`;
    $("#mk").onclick = async () => { const r = await api("POST", "/v1/renters", { name: $("#rname").value || "renter" }); TOKEN = r.token; try { localStorage.setItem("renterToken", TOKEN); } catch (_) {} loadAcct(); };
    return;
  }
  let me;
  try { me = await api("GET", "/v1/me"); } catch (e) { TOKEN = null; try { localStorage.removeItem("renterToken"); } catch (_) {} return loadAcct(); }
  const hosts = NET?.hosts || [];
  $("#acct").innerHTML = `
    <div class="grid g4" style="margin-bottom:12px">
      <div class="panel stat"><div class="k">account</div><div class="v" style="font-size:16px">${esc(me.name)} <span class="faint mono" style="font-size:12px">${me.id}</span></div></div>
      <div class="panel stat"><div class="k">cash (refundable)</div><div class="v">${rs(me.cash)}</div></div>
      <div class="panel stat"><div class="k">bonus credit</div><div class="v">${rs(me.bonus)}</div></div>
      <div class="panel stat"><div class="k">add test credits</div><div class="row" style="margin-top:6px"><input id="amt" value="200" style="width:80px"><button class="btn" id="top">Add ₹</button></div></div>
    </div>
    <div class="grid g2" style="margin-bottom:12px">
      <div class="panel"><h2>Verifiable compute job</h2><p class="dim" style="margin-top:0;font-size:13px">Runs integer GPU work for N seconds on a host. The server re-computes random chunks itself, so you can see verification happen.</p>
        <div class="row"><label class="dim">seconds <input id="secs" value="60" style="width:70px"></label><button class="btn primary" id="cc">Submit</button></div></div>
      <div class="panel"><h2>ComfyUI workflow</h2><p class="dim" style="margin-top:0;font-size:13px">Paste a workflow saved with <b>Export (API)</b> in ComfyUI. It runs on a host with a ComfyUI for rented jobs; output images come back here. ${hosts.some((h) => h.card?.comfyui) ? "" : '<span style="color:var(--warn)">No host with ComfyUI online right now.</span>'}</p>
        <textarea id="wf" placeholder='{"3": {"class_type": "KSampler", ...}}'></textarea>
        <div class="row" style="margin-top:8px"><label class="dim">max minutes <input id="wfmin" value="20" style="width:60px"></label><button class="btn primary" id="cu">Submit workflow</button><span id="cuerr" style="color:var(--err)"></span></div></div>
    </div>
    <div class="panel" style="margin-bottom:12px;padding:0;overflow:auto"><table><thead><tr><th>job</th><th>type</th><th>status</th><th>host</th><th class="num">verified time</th><th class="num">paid</th><th>verification / outputs</th></tr></thead><tbody>
      ${me.jobs.map((j) => `<tr><td class="mono">${j.id}${j.retryOf ? `<div class="faint">retry of ${j.retryOf}</div>` : ""}</td><td>${j.type}</td>
        <td><span class="badge ${j.status === "done" ? "ok" : j.status === "failed" ? "err" : "warn"}">${j.status}</span>${j.waiting && j.status === "queued" ? `<div class="faint" style="font-size:11px;max-width:220px">waiting: ${esc(j.waiting)}</div>` : ""}${j.error ? `<div class="faint" style="font-size:11px">${esc(j.error)}</div>` : ""}</td>
        <td class="mono">${esc(j.host || "–")}</td><td class="num">${j.result ? (j.result.billedHours * 60).toFixed(1) + " min" : `${j.receipts} rcpt`}</td><td class="num">${j.result ? rs(j.result.gross) : `held ${rs(j.hold)}`}</td>
        <td class="out">${j.verification ? (j.verification.pass ? `✓ ${j.verification.checked?.length || 0} random chunks of ${j.verification.chunks} re-computed` : `✗ ${esc((j.verification.reasons || []).join(", "))}`) : ""}
          ${j.outputs.filter((o) => /\.(png|jpe?g|webp|gif)$/i.test(o.name)).map((o) => `<a href="/v1/jobs/${j.id}/outputs/${encodeURIComponent(o.name)}?token=${encodeURIComponent(TOKEN)}" target="_blank"><img src="/v1/jobs/${j.id}/outputs/${encodeURIComponent(o.name)}?token=${encodeURIComponent(TOKEN)}"></a>`).join("")}</td></tr>`).join("") || '<tr><td colspan="7" class="dim">No jobs yet.</td></tr>'}
    </tbody></table></div>
    <div class="panel" style="padding:0;overflow:auto"><table><thead><tr><th>#</th><th>what</th><th>job</th><th class="num">amount</th><th class="num">balance</th></tr></thead><tbody>
      ${me.statement.slice().reverse().map((e) => `<tr><td class="mono">${e.seq}</td><td>${esc(e.type)} <span class="faint">${esc(e.memo || "")}</span></td><td class="mono">${esc(e.ref || "")}</td><td class="num" style="color:${e.delta >= 0 ? "var(--accent)" : "var(--err)"}">${e.delta >= 0 ? "+" : ""}${rs(e.delta)}</td><td class="num">${rs(e.balance)}</td></tr>`).join("")}
    </tbody></table></div>`;
  $("#top").onclick = async () => { await api("POST", "/v1/credits", { rupees: +$("#amt").value }); loadAcct(); };
  $("#cc").onclick = async () => { await api("POST", "/v1/jobs", { type: "compute-check", payload: { seconds: +$("#secs").value || 60 }, maxMinutes: Math.ceil((+$("#secs").value || 60) / 60) + 1 }); loadAcct(); };
  $("#cu").onclick = async () => {
    try { const wf = JSON.parse($("#wf").value); await api("POST", "/v1/jobs", { type: "comfyui", payload: { workflow: wf }, maxMinutes: +$("#wfmin").value || 20 }); loadAcct(); }
    catch (e) { $("#cuerr").textContent = e.message; }
  };
}

// ------------------------------------------------------------------ ledger
async function loadLedger() {
  const L = await api("GET", "/v1/ledger");
  $("#ledger").innerHTML = `<thead><tr><th>#</th><th>time</th><th>type</th><th>from → to</th><th class="num">amount</th><th>memo</th><th>hash (prev → this)</th></tr></thead><tbody>${L.slice().reverse().map((e) =>
    `<tr><td class="mono">${e.seq}</td><td class="mono">${tm(e.ts)}</td><td>${esc(e.type)}</td><td class="mono" style="font-size:12px">${esc(e.from)} → ${esc(e.to)}</td><td class="num">${rs(e.amount)}</td><td class="dim" style="font-size:12px">${esc(e.memo || "")} ${e.ref ? `<span class="mono">${esc(e.ref)}</span>` : ""}</td><td class="mono faint" style="font-size:11px">${e.prev.slice(0, 8)} → ${e.hash.slice(0, 8)}</td></tr>`).join("")}</tbody>`;
}
$("#verify").onclick = async () => { const v = await api("GET", "/v1/ledger/verify"); $("#vres").innerHTML = v.ok ? `<span style="color:var(--accent)">✓ verified: ${v.entries} entries, money conserved, head ${v.head.slice(0, 16)}…</span>` : `<span style="color:var(--err)">✗ broken at entry ${v.seq}: ${esc(v.reason)}</span>`; };

// ------------------------------------------------------------------ rules
function loadRules() {
  const m = NET?.market, T = NET?.tiers;
  if (!m) return;
  const card = (t, body) => `<div class="panel"><h2>${t}</h2><div class="dim" style="font-size:13.5px">${body}</div></div>`;
  $("#rules").innerHTML = [
    card("Pull-based workers", "Hosts never open a port. GPU Scope's agent long-polls this server for work over plain HTTPS, so any PC behind any home router can join. It's the pattern Salad's job-queue worker and Vast's host daemon use."),
    card("Proof-of-GPU", "Every new host gets a free challenge with a random seed: exact integer maths on 65,536 GPU threads plus filling and reading back a block of VRAM. The server recomputes the answer on its own CPU, so a fake or smaller GPU can't pass."),
    card("Signed metering", "While a job runs, the host signs a receipt every minute (job, time window, measured GPU load) with its ed25519 key. Only valid, in-order receipts with ≥50% load are billed. Forged, replayed or idle time is rejected and shown."),
    card("Escrow & refunds", `The worst-case cost is held when a job is submitted. At the end the host gets verified time × rate − ${m.platformFeePct}% fee, and every unused paisa returns to the renter at once.`),
    card("Verification", "Compute jobs: the server re-computes 4 random chunks; faking even a third of the work is caught ~80% of the time on each job. A failed check claws back the host's earnings, slashes any stake and drops their score (quarantined below 0.75)."),
    card("Retries", "If a host goes silent for 60 s mid-job, it's paid only for signed minutes, the rest is refunded, and the job is re-queued (up to 3 attempts), like Salad's job queue."),
    card("Tiers", Object.entries(T).map(([k, t]) => `<b>${k}</b>: score ≥ ${t.minScore}, stake ${rs(t.stake)}, ${t.minHistoryDays}+ days, ${t.rateMultiplier}× rate, ${Math.round(t.spotCheck * 100)}% spot-checks`).join("<br>")),
    card("Prices", `Base rate per GPU-hour by VRAM: ${Object.entries(m.baseRatePerHour).map(([k, v]) => `${k} ${rs(v)}`).join(" · ")}. Every host sees their own electricity floor.`),
  ].join("");
}

// "#token=…&view=rent" lets a renter open their account from a link (the hash never reaches the server)
const hp = new URLSearchParams(location.hash.slice(1));
if (hp.get("token")) { TOKEN = hp.get("token"); try { localStorage.setItem("renterToken", TOKEN); } catch (_) {} history.replaceState(null, "", location.pathname); }
loadNet().then(() => { if (!hp.get("static")) live(); const v = hp.get("view"); if (v) $(`#nav a[data-v="${v}"]`)?.click(); });
setInterval(loadNet, 15000);
