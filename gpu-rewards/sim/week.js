// One simulated week of the network, end to end, with a verifiable ledger.
//
//   node sim/week.js                      synthetic friends' GPUs
//   node sim/week.js a/summary.json ...   real GPU Week exports from GPU Scope
//
// Renter workload: ComfyUI-style batch jobs (image/video generation), the
// workload this project's own content pipeline already runs for days.
import { readFileSync, writeFileSync } from "node:fs";
import { Market } from "../core/market.js";
import { newNodeKeys, signReceipt } from "../core/receipts.js";
import { nodeFromGpuWeek, reliability, availableProb, tierFor } from "../core/nodes.js";
import { match } from "../core/matcher.js";
import { hostFloorPerHour } from "../core/pricing.js";

let seed = 42;
const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 2 ** 32);

// ------------------------------------------------------------------ hosts
function synthWeek(profile) {
  // profile: hours (local) the PC is on & owner away → rentable
  const heat = Array.from({ length: 7 }, (_, d) => Array.from({ length: 24 }, (_, h) => profile(d, h)));
  const perDay = heat.flat().reduce((a, b) => a + b, 0) / 7;
  return { gpu: "", heatmap: heat, hours: { rentable_per_day: perDay }, period: { observed_days: 7, observed_h: 7 * 18 },
           thermal: { h_thermal_limited: 0 }, energy: { load_w: 0 }, driver_errors: 0, machine: { gpus: [{}] } };
}
const SYNTH = [
  ["aman-5070", "RTX 5070", 12, 12.0, 32, 140, 235, (d, h) => (d < 5 && h >= 10 && h < 18 ? 1 : h < 2 ? 0.8 : 0)],      // office worker
  ["riya-4060", "RTX 4060", 8, 8.9, 15, 90, 115, (d, h) => (h >= 1 && h < 7 ? 0.9 : 0)],                                 // PC left on at night
  ["kabir-3080", "RTX 3080", 10, 8.6, 30, 120, 320, (d, h) => (h >= 9 && h < 21 && d >= 5 ? 0.3 : h >= 9 && h < 17 ? 0.7 : 0)],
  ["dev-4090", "RTX 4090", 24, 8.9, 82, 330, 420, (d, h) => (h >= 0 && h < 9 ? 0.95 : 0.2)],                            // always-on workstation
  ["neha-2060", "RTX 2060", 6, 7.5, 13, 0, 160, (d, h) => (h >= 13 && h < 17 ? 0.6 : 0)],                                // old card, no mma.sync
];

const M = new Market({ clock: () => now });
let now = Date.UTC(2026, 10, 30, 0, 0) - 5.5 * 3600 * 1000; // Monday 00:00 IST
const keys = new Map();
const files = process.argv.slice(2);
const hosts = files.length
  ? files.map((f, i) => nodeFromGpuWeek(`host-${i + 1}`, JSON.parse(readFileSync(f, "utf8")), { models: ["sdxl", "flux"] }))
  : SYNTH.map(([id, gpu, vram, cc, fp32, tc, w, prof]) => ({
      ...nodeFromGpuWeek(id, synthWeek(prof)), gpu, vramGB: vram, cc, fp32Tflops: fp32, tensorTflops: tc || null, loadW: w,
      models: ["sdxl", "flux"], historyDays: 7,
      reliability: reliability({ uptime: 0.85 + rnd() * 0.15, completion: 0.9 + rnd() * 0.1 }),
    }));
for (const h of hosts) { const k = newNodeKeys(); keys.set(h.id, k); M.registerNode(h, k.publicKey); }
M.stake(hosts[0].id, 50_000); // one friend posts a ₹500 refundable stake to reach "pro"
M.nodes.get(hosts[0].id).historyDays = 7;

// ------------------------------------------------------------------ renters
M.topUp("you", 5_000_00);                 // you, running your own content pipeline: ₹5,000 prepaid
M.enterprisePrepay("studio", 10_000_00);  // one small studio: ₹10,000 prepay → +10 % credit
const cheaters = new Set([hosts[Math.min(2, hosts.length - 1)].id]); // one host returns fake results to test the verifier

// ------------------------------------------------------------------ run the week, hour by hour
const busyUntil = new Map();
let jobN = 0, unmatched = 0, interrupted = 0, checks = 0, caught = 0;
const local = (t) => new Date(t + 5.5 * 3600 * 1000); // IST wall clock for availability lookups
for (let hour = 0; hour < 7 * 24; hour++, now += 3600 * 1000) {
  const wall = local(now);
  const demand = 1 + Math.round(rnd() * 3);   // 1-4 job batches per hour
  for (let q = 0; q < demand; q++) {
    const renter = rnd() < 0.7 ? "you" : "studio";
    const id = `job-${++jobN}`;
    const gpuHours = 0.25 + rnd() * 0.75;      // 15-60 min of GPU time per batch
    const spec = { vramGB: rnd() < 0.3 ? 12 : 8, models: ["sdxl"], maxRatePerHour: 2_500 };
    const online = (n) => rnd() < availableProb(n, wall);
    const r = match(spec, [...M.nodes.values()], wall, { online, busy: (n) => (busyUntil.get(n.id) || 0) > now });
    if (!r.ranked.length) { unmatched++; continue; }
    if (M.ledger.balance(`renter:${renter}`) + M.ledger.balance(`renter:${renter}:bonus`) < spec.maxRatePerHour) { unmatched++; continue; }
    const nodeId = r.ranked[0].node;
    M.submitJob({ id, renter, maxHours: 1, spec });
    const job = M.assign(id, nodeId);
    // the host may come back to their PC mid-job (that's what "interruptible" means)
    const done = rnd() < 0.92 ? 1 : 0.3 + rnd() * 0.5;
    const secs = Math.round(gpuHours * done * 3600);
    const k = keys.get(nodeId);
    for (let s = 0, i = 0; s < secs; s += 300, i++) {
      M.addReceipt(id, signReceipt(k.privateKey, { job: id, node: nodeId, seq: i, t0: now + s * 1000,
        t1: now + Math.min(secs, s + 300) * 1000, avgUtil: 90 + Math.round(rnd() * 9), outHash: null }));
    }
    busyUntil.set(nodeId, now + secs * 1000);
    const truth = `out-${id}`;
    M.settle(id, { resultHash: cheaters.has(nodeId) ? "garbage" : truth, failed: done < 1 });
    if (done < 1) interrupted++;
    if (M.isSpotChecked(job)) { checks++; if (!M.resolveSpotCheck(id, truth)) caught++; }
  }
}

// ------------------------------------------------------------------ transparent report
const rs = (p) => `₹${(p / 100).toFixed(2)}`;
const v = M.ledger.verify();
const hostRows = hosts.map((h) => {
  const n = M.nodes.get(h.id);
  const jobs = [...M.jobs.values()].filter((j) => j.node === h.id);
  const hours = jobs.reduce((s, j) => s + (j.result?.billedHours || 0), 0);
  const earned = M.ledger.statement(`host:${h.id}`).filter((e) => e.type === "earn" || e.type === "clawback").reduce((s, e) => s + e.delta, 0);
  const elec = Math.round(hours * (h.loadW / 1000) * M.market.electricityPaisePerKWh);
  return { host: h.id, gpu: h.gpu, tier: tierFor(n), score: n.reliability.score, jobs: jobs.length, gpuHours: +hours.toFixed(2), earned: rs(earned),
           electricity: rs(elec), net: rs(earned - elec), stake: rs(M.ledger.balance(`stake:${h.id}`)),
           floorPerHour: rs(hostFloorPerHour(h).floor) };
});
console.log(`\nOne simulated week · ${jobN} job batches requested · ${jobN - unmatched} ran · ${unmatched} found no free GPU · ${interrupted} interrupted (host came back)`);
console.table(hostRows);
console.log(`Spot checks: ${checks} re-run on a second GPU · ${caught} fake result(s) caught · cheater stake left: ${rs(M.ledger.balance(`stake:${[...cheaters][0]}`))} (unstaked casual hosts can't be slashed, only down-ranked)`);
console.log(`Renters: you spent ${rs(5_000_00 - M.ledger.balance("renter:you"))} · studio cash left ${rs(M.ledger.balance("renter:studio"))} + bonus credit ${rs(M.ledger.balance("renter:studio:bonus"))}`);
const promo = M.ledger.entries.filter((e) => e.type === "bonus").reduce((s, e) => s + e.amount, 0);
console.log(`Platform: fees ${rs(M.ledger.balance("platform:fees"))} · insurance pool ${rs(M.ledger.balance("platform:insurance"))} · bonus credit granted ${rs(promo)}`);
console.log(`Supply check: ${((100 * unmatched) / jobN).toFixed(0)}% of batches found no free GPU. With ${hosts.length} hosts, demand outruns supply at peak hours: queueing or more hosts needed.`);
console.log(`Ledger: ${v.ok ? "VERIFIED" : "BROKEN at " + v.seq} · ${v.entries} entries · head ${String(v.head).slice(0, 16)}…  (anyone can re-check with Ledger.verify())`);
writeFileSync(new URL("./last-week-ledger.json", import.meta.url), JSON.stringify(M.ledger, null, 0));
