// gpu-rewards coordinator: the control plane.
//
//   renters ──HTTPS──▶ coordinator ◀──HTTPS (outbound only)── host agents (GPU Scope)
//                        │ queue · scheduler · ledger · proofs
//                        └── dashboard (same origin) + live event stream (SSE)
//
// Hosts never accept inbound connections: the agent long-polls /v1/agent/next,
// the same "workers pull jobs" pattern Salad's job-queue worker and Vast's host
// daemon use. That's what lets a PC behind a home router join with zero setup.
//
//   node server/server.js            (PORT=8797, DATA=./data)
import http from "node:http";
import { createHash, randomBytes } from "node:crypto";
import { readFileSync, writeFileSync, mkdirSync, existsSync, renameSync, createReadStream } from "node:fs";
import { join, dirname, extname, basename } from "node:path";
import { fileURLToPath } from "node:url";
import { Ledger } from "../core/ledger.js";
import { Market } from "../core/market.js";
import { verifyReceipt } from "../core/receipts.js";
import { reliability, tierFor, TIERS } from "../core/nodes.js";
import { match } from "../core/matcher.js";
import { newChallenge, verifyProof, verifyChunks } from "../core/proof.js";
import { DEFAULT_MARKET, hostFloorPerHour } from "../core/pricing.js";

const HERE = dirname(fileURLToPath(import.meta.url));
// 8797, not 8787: another local app took 8787 on the founder's PC (found 2026-12-03).
const PORT = +(process.env.PORT || 8797);
const DATA = process.env.DATA || join(HERE, "..", "data");
const OFFLINE_AFTER_MS = 60_000;
const MAX_ATTEMPTS = 3;          // like Salad's job queue: survive up to 3 node failures
const LONG_POLL_MS = 25_000;
const MAX_INPUT_BYTES = 64 * 2 ** 20; // one input file (a still, an encoded prompt)
mkdirSync(join(DATA, "outputs"), { recursive: true });
mkdirSync(join(DATA, "inputs"), { recursive: true });
const SAFE_NAME = /^[\w][\w.\-]{0,119}$/;
const SHA = /^[0-9a-f]{64}$/;

// ------------------------------------------------------------------ state + persistence
const S = { renters: {}, hosts: {}, jobs: {}, seq: 0 };
let M = new Market({ market: DEFAULT_MARKET });
const STATE = join(DATA, "state.json");
function load() {
  if (!existsSync(STATE)) return;
  const d = JSON.parse(readFileSync(STATE, "utf8"));
  Object.assign(S, d.S);
  M = new Market({ market: DEFAULT_MARKET, ledger: Ledger.fromJSON(d.ledger) });
  for (const [k, v] of Object.entries(d.market.nodes)) M.nodes.set(k, v);
  for (const [k, v] of Object.entries(d.market.jobs)) M.jobs.set(k, v);
  for (const [k, v] of Object.entries(d.market.keys)) M.keys.set(k, v);
  const v = M.ledger.verify();
  if (!v.ok) throw new Error(`ledger on disk failed verification at entry ${v.seq}: ${v.reason}`);
  console.log(`loaded ${Object.keys(S.hosts).length} hosts, ${Object.keys(S.jobs).length} jobs, ${v.entries} ledger entries (verified)`);
}
let saveTimer = null;
function save() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => {
    const d = { S, ledger: M.ledger.toJSON(), market: { nodes: Object.fromEntries(M.nodes), jobs: Object.fromEntries(M.jobs), keys: Object.fromEntries(M.keys) } };
    writeFileSync(STATE + ".tmp", JSON.stringify(d));
    renameSync(STATE + ".tmp", STATE);
  }, 150);
}

// ------------------------------------------------------------------ helpers
const now = () => Date.now();
const sha = (s) => createHash("sha256").update(s).digest("hex");
const newToken = (p) => p + "_" + randomBytes(24).toString("base64url");
const nextId = (p) => `${p}${(++S.seq).toString(36).padStart(4, "0")}`;
const rupees = (paise) => `₹${(paise / 100).toFixed(2)}`;

const clients = new Set(); // SSE dashboards
function emit(type, data = {}) {
  const msg = `event: ${type}\ndata: ${JSON.stringify({ t: now(), ...data })}\n\n`;
  for (const c of clients) c.write(msg);
}

function auth(req, kind) {
  const h = req.headers.authorization || "";
  const tok = h.startsWith("Bearer ") ? h.slice(7) : new URL(req.url, "http://x").searchParams.get("token");
  if (!tok) return null;
  const th = sha(tok);
  const pool = kind === "host" ? S.hosts : S.renters;
  return Object.values(pool).find((a) => a.tokenHash === th) || null;
}

function send(res, code, body, headers = {}) {
  const isBuf = Buffer.isBuffer(body);
  res.writeHead(code, { "content-type": isBuf ? "application/octet-stream" : "application/json; charset=utf-8",
                        "access-control-allow-origin": "*", ...headers });
  res.end(isBuf ? body : JSON.stringify(body));
}
async function readBody(req, limit = 512 * 2 ** 20) {
  const chunks = []; let n = 0;
  for await (const c of req) { n += c.length; if (n > limit) throw Object.assign(new Error("body too large"), { code: 413 }); chunks.push(c); }
  return Buffer.concat(chunks);
}
const json = async (req) => { const b = await readBody(req, 8 * 2 ** 20); return b.length ? JSON.parse(b.toString("utf8")) : {}; };

// ------------------------------------------------------------------ hosts
function publicHost(h) {
  const n = M.nodes.get(h.id);
  return { id: h.id, name: h.name, online: now() - (h.lastSeen || 0) < OFFLINE_AFTER_MS, verified: h.verified,
           proof: h.proof, card: h.card, live: h.live, tier: n ? tierFor(n) : "casual",
           reliability: n?.reliability, staked: n?.staked || 0, jobsDone: n?.done || 0, jobsDropped: n?.dropped || 0,
           busy: !!h.currentJob, currentJob: h.currentJob, onlyWhenAway: h.onlyWhenAway,
           floor: n ? hostFloorPerHour(n) : null, created: h.created };
}

function registerHost({ name, publicKey, card = {}, onlyWhenAway = true }) {
  if (!publicKey || !String(publicKey).includes("PUBLIC KEY")) throw Object.assign(new Error("publicKey (ed25519 PEM) required"), { code: 400 });
  const id = nextId("h");
  const token = newToken("h");
  S.hosts[id] = { id, name: String(name || id).slice(0, 40), tokenHash: sha(token), publicKey, card, onlyWhenAway,
                  verified: false, proof: null, created: now(), lastSeen: now() };
  M.registerNode({
    id, gpu: card.gpu, vramGB: card.vramGB, cc: card.cc, fp32Tflops: card.fp32Tflops ?? null,
    tensorTflops: card.tensorTflops ?? null, bandwidthGBs: card.bandwidthGBs ?? null, loadW: card.loadW || 200,
    availability: card.availability || null, rentableHoursPerDay: card.rentableHoursPerDay || 0,
    historyDays: card.historyDays || 0, models: card.models || [], nodes: card.nodes || [], region: card.region || "unknown", rttMs: card.rttMs ?? null,
    reliability: reliability(),
  }, publicKey);
  queueProof(id);
  emit("host", { host: publicHost(S.hosts[id]), msg: `${S.hosts[id].name} joined (${card.gpu || "GPU"}): proof-of-GPU queued` });
  save();
  return { id, token };
}

// Proof-of-GPU: a free, server-chosen challenge every new host must pass before
// it gets paid work (io.net runs a similar hourly check).
function queueProof(hostId) {
  const memMB = Math.max(256, Math.min(2048, Math.floor(((S.hosts[hostId].card.vramGB || 4) * 1024) / 8)));
  const id = nextId("p");
  S.jobs[id] = { id, type: "proof", renter: null, status: "queued", spec: { onlyHost: hostId }, payload: newChallenge({ memMB }),
                 created: now(), attempts: 1, outputs: [] };
}

// ------------------------------------------------------------------ jobs
const JOB_TYPES = {
  "compute-check": { desc: "Verifiable GPU compute (proof chunks for N seconds)", defaultMinutes: 1 },
  comfyui: { desc: "ComfyUI workflow (API format) run on the host's local ComfyUI", defaultMinutes: 30 },
};

function submitJob(renter, { type, payload = {}, spec = {}, maxMinutes }) {
  if (!JOB_TYPES[type]) throw Object.assign(new Error(`type must be one of ${Object.keys(JOB_TYPES).join(", ")}`), { code: 400 });
  if (type === "comfyui" && (!payload.workflow || typeof payload.workflow !== "object")) throw Object.assign(new Error("payload.workflow (ComfyUI API-format JSON) required"), { code: 400 });
  if (type === "comfyui") {
    // Input files (a start still, encoded prompts) are uploaded first with PUT /v1/inputs, then named here.
    // The agent copies each one into the host's ComfyUI input folder under `name` before queueing the workflow.
    const inputs = payload.inputs || [];
    if (!Array.isArray(inputs) || inputs.length > 32) throw Object.assign(new Error("payload.inputs must be a list of at most 32 {name, sha256}"), { code: 400 });
    for (const i of inputs) {
      if (!SAFE_NAME.test(String(i?.name)) || !SHA.test(String(i?.sha256))) throw Object.assign(new Error(`bad input entry ${JSON.stringify(i)}: name must be a plain file name, sha256 64 hex chars`), { code: 400 });
      if (!existsSync(join(DATA, "inputs", i.sha256))) throw Object.assign(new Error(`input ${i.name} (${i.sha256.slice(0, 12)}…) was never uploaded: PUT /v1/inputs first`), { code: 400 });
    }
    payload = { workflow: payload.workflow, inputs: inputs.map((i) => ({ name: i.name, sha256: i.sha256 })) };
  }
  const minutes = Math.max(1, Math.min(600, +maxMinutes || JOB_TYPES[type].defaultMinutes));
  const id = nextId("j");
  if (type === "compute-check") payload = { seed: randomBytes(4).readUInt32LE(0) >>> 1, iters: 2000, seconds: Math.min(minutes * 60, +payload.seconds || 30) };
  const s = { vramGB: +spec.vramGB || 0, models: spec.models || [], nodes: spec.nodes || [], minTier: spec.minTier, maxRatePerHour: +spec.maxRatePerHour || 2500 };
  M.submitJob({ id, renter: renter.id, maxHours: minutes / 60, spec: s }); // throws if funds are short
  S.jobs[id] = { id, type, renter: renter.id, status: "queued", spec: s, payload, maxMinutes: minutes, created: now(), attempts: 1, outputs: [] };
  emit("job", { job: publicJob(S.jobs[id]), msg: `${renter.name} queued ${type} job ${id} (up to ${minutes} min, ${rupees(M.jobs.get(id).hold)} held in escrow)` });
  save();
  pump();
  return S.jobs[id];
}

function publicJob(j) {
  const mj = M.jobs.get(j.id);
  return { id: j.id, type: j.type, renter: j.renter, status: j.status, host: j.host, attempts: j.attempts, retryOf: j.retryOf,
           retriedAs: j.retriedAs, created: j.created, assignedAt: j.assignedAt, finishedAt: j.finishedAt, maxMinutes: j.maxMinutes,
           waiting: j.waiting, outputs: j.outputs, verification: j.verification, error: j.error, spec: j.spec,
           receipts: mj?.receipts?.length || j.receiptCount || 0, hold: mj?.hold, quote: mj?.quote, result: mj?.result };
}

// ------------------------------------------------------------------ scheduler (pull-based)
const waiting = new Map(); // hostId -> { res, timer }

function eligible(job, host) {
  if (job.type === "proof") return job.spec.onlyHost === host.id ? { ok: true } : { ok: false };
  if (!host.verified) return { ok: false, reasons: ["not yet verified (proof-of-GPU pending)"] };
  if (job.type === "comfyui" && !host.card.comfyui) return { ok: false, reasons: ["no local ComfyUI"] };
  const r = match(job.spec, [M.nodes.get(host.id)], new Date());
  return r.ranked.length ? { ok: true } : { ok: false, reasons: r.excluded[0]?.reasons || [] };
}

function pickFor(host) {
  const queued = Object.values(S.jobs).filter((j) => j.status === "queued").sort((a, b) => a.created - b.created);
  // proofs first, then FIFO
  for (const j of [...queued.filter((j) => j.type === "proof"), ...queued.filter((j) => j.type !== "proof")]) {
    const e = eligible(j, host);
    if (e.ok) return j;
    if (e.reasons) j.waiting = `${host.name}: ${e.reasons.join("; ")}`;
  }
  return null;
}

function assign(job, host) {
  job.status = "assigned"; job.host = host.id; job.assignedAt = now(); job.waiting = null;
  host.currentJob = job.id;
  if (job.type !== "proof") M.assign(job.id, host.id);
  emit("job", { job: publicJob(job), msg: `${job.id} → ${host.name}` });
  save();
  return { id: job.id, type: job.type, payload: job.payload, maxMinutes: job.maxMinutes || 5,
           receiptEverySec: 60, quote: M.jobs.get(job.id)?.quote || null };
}

function pump() {
  for (const [hid, w] of waiting) {
    const h = S.hosts[hid];
    if (!h || h.currentJob) continue;
    const j = pickFor(h);
    if (j) { clearTimeout(w.timer); waiting.delete(hid); send(w.res, 200, assign(j, h)); }
  }
}

// ------------------------------------------------------------------ completion
function finish(job, host, { failed = false, error = null, resultHash = null, result = null, verification = null } = {}) {
  job.finishedAt = now(); job.error = error; job.verification = verification;
  host.currentJob = null;
  if (job.type === "proof") {
    job.status = failed ? "failed" : "done";
    return;
  }
  const r = M.settle(job.id, { resultHash, failed });
  job.status = failed ? "failed" : "done";
  emit("job", { job: publicJob(job), msg: `${job.id} ${job.status}: host gets ${rupees(r.hostGets)} for ${(r.billedHours * 60).toFixed(1)} verified min, fee ${rupees(r.fee)}${r.rejectedReceipts.length ? `, ${r.rejectedReceipts.length} receipt(s) rejected` : ""}` });
  if (failed && job.attempts < MAX_ATTEMPTS) retry(job);
}

function retry(job) {
  const renter = S.renters[job.renter];
  try {
    const n = submitJob(renter, { type: job.type, payload: job.type === "comfyui" ? job.payload : { seconds: job.payload.seconds }, spec: job.spec, maxMinutes: job.maxMinutes });
    n.attempts = job.attempts + 1; n.retryOf = job.id; job.retriedAs = n.id;
    emit("job", { job: publicJob(n), msg: `${job.id} failed on ${S.hosts[job.host]?.name}: retrying as ${n.id} (attempt ${n.attempts}/${MAX_ATTEMPTS})` });
  } catch (e) {
    emit("job", { job: publicJob(job), msg: `${job.id} not retried: ${e.message}` });
  }
}

// watchdog: hosts that disappear mid-job
setInterval(() => {
  for (const h of Object.values(S.hosts)) {
    const off = now() - (h.lastSeen || 0) > OFFLINE_AFTER_MS;
    if (off && h.wasOnline) { h.wasOnline = false; emit("host", { host: publicHost(h), msg: `${h.name} went offline` }); }
    if (off && h.currentJob) {
      const j = S.jobs[h.currentJob];
      if (j) finish(j, h, { failed: true, error: "host went offline mid-job" });
      save();
    }
  }
}, 10_000);

// ------------------------------------------------------------------ HTTP routes
const routes = [];
const route = (method, path, fn) => routes.push({ method, re: new RegExp("^" + path.replace(/:(\w+)/g, "(?<$1>[^/]+)") + "$"), fn });

// --- public (anyone can audit)
route("GET", "/v1/network", () => {
  const hosts = Object.values(S.hosts).map(publicHost);
  const jobs = Object.values(S.jobs).filter((j) => j.type !== "proof");
  return { hosts, market: DEFAULT_MARKET, tiers: TIERS, jobTypes: JOB_TYPES,
           queue: { queued: jobs.filter((j) => j.status === "queued").length, running: jobs.filter((j) => ["assigned", "running"].includes(j.status)).length,
                    done: jobs.filter((j) => j.status === "done").length, failed: jobs.filter((j) => j.status === "failed").length },
           ledger: { entries: M.ledger.entries.length, head: M.ledger.entries.at(-1)?.hash || "GENESIS" },
           fees: M.ledger.balance("platform:fees") };
});
route("GET", "/v1/ledger", (req) => {
  const acct = new URL(req.url, "http://x").searchParams.get("account");
  return acct ? M.ledger.statement(acct) : M.ledger.toJSON();
});
route("GET", "/v1/ledger/verify", () => M.ledger.verify());
route("GET", "/v1/jobs/recent", () => Object.values(S.jobs).filter((j) => j.type !== "proof").sort((a, b) => b.created - a.created).slice(0, 50).map(publicJob));

route("POST", "/v1/renters", async (req) => {
  const { name } = await json(req);
  const id = nextId("r"), token = newToken("r");
  S.renters[id] = { id, name: String(name || id).slice(0, 40), tokenHash: sha(token), created: now() };
  save();
  return { id, token };
});
route("POST", "/v1/hosts", async (req) => registerHost(await json(req)));

// --- renters
route("GET", "/v1/me", (req) => {
  const r = auth(req, "renter"), h = !r && auth(req, "host");
  if (r) return { kind: "renter", id: r.id, name: r.name, cash: M.ledger.balance(`renter:${r.id}`), bonus: M.ledger.balance(`renter:${r.id}:bonus`),
                  statement: M.ledger.statement(`renter:${r.id}`).concat(M.ledger.statement(`renter:${r.id}:bonus`)).sort((a, b) => a.seq - b.seq),
                  jobs: Object.values(S.jobs).filter((j) => j.renter === r.id).sort((a, b) => b.created - a.created).map(publicJob) };
  if (h) return { kind: "host", ...publicHost(h), balance: M.ledger.balance(`host:${h.id}`), statement: M.ledger.statement(`host:${h.id}`),
                  stake: M.ledger.balance(`stake:${h.id}`) };
  throw Object.assign(new Error("unauthorized"), { code: 401 });
});
route("POST", "/v1/credits", async (req) => {
  const r = auth(req, "renter"); if (!r) throw Object.assign(new Error("unauthorized"), { code: 401 });
  const { rupees: amt } = await json(req);
  const paise = Math.round(Math.max(1, Math.min(10_000, +amt || 0)) * 100);
  M.ledger.post({ type: "topup", from: "external:test-credits", to: `renter:${r.id}`, amount: paise, memo: "TEST CREDITS: not real money" }, now());
  emit("ledger", { msg: `${r.name} added ${rupees(paise)} test credits` });
  save();
  return { cash: M.ledger.balance(`renter:${r.id}`) };
});
// Content-addressed input files: the same still or prompt uploaded twice is stored once.
route("PUT", "/v1/inputs", async (req) => {
  const r = auth(req, "renter"); if (!r) throw Object.assign(new Error("unauthorized"), { code: 401 });
  const buf = await readBody(req, MAX_INPUT_BYTES);
  if (!buf.length) throw Object.assign(new Error("empty body"), { code: 400 });
  const sha256 = sha(buf), f = join(DATA, "inputs", sha256);
  if (!existsSync(f)) writeFileSync(f, buf);
  return { sha256, bytes: buf.length };
});
route("POST", "/v1/jobs", async (req) => {
  const r = auth(req, "renter"); if (!r) throw Object.assign(new Error("unauthorized"), { code: 401 });
  return publicJob(submitJob(r, await json(req)));
});
route("GET", "/v1/jobs/:id", (req, p) => { const j = S.jobs[p.id]; if (!j) throw Object.assign(new Error("no such job"), { code: 404 }); return publicJob(j); });
route("GET", "/v1/jobs/:id/outputs/:name", (req, p, res) => {
  const r = auth(req, "renter"), j = S.jobs[p.id];
  if (!r || !j || j.renter !== r.id) throw Object.assign(new Error("not yours"), { code: 403 });
  const f = join(DATA, "outputs", j.id, basename(p.name));
  if (!existsSync(f)) throw Object.assign(new Error("no such output"), { code: 404 });
  const types = { ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".mp4": "video/mp4", ".gif": "image/gif", ".bin": "application/octet-stream" };
  res.writeHead(200, { "content-type": types[extname(f).toLowerCase()] || "application/octet-stream" });
  createReadStream(f).pipe(res);
  return undefined;
});

// --- host agents
function hostAuth(req) { const h = auth(req, "host"); if (!h) throw Object.assign(new Error("unauthorized host"), { code: 401 }); return h; }
route("POST", "/v1/agent/heartbeat", async (req) => {
  const h = hostAuth(req); const b = await json(req);
  const wasOff = !h.wasOnline;
  h.lastSeen = now(); h.wasOnline = true; h.live = b.live || null;
  if (b.card) {
    Object.assign(h.card, b.card); const n = M.nodes.get(h.id);
    if (b.card.models) n.models = b.card.models;
    if (b.card.nodes) n.nodes = b.card.nodes;
    if (b.card.vramGB) n.vramGB = b.card.vramGB;
  }
  if (wasOff) emit("host", { host: publicHost(h), msg: `${h.name} is online` });
  else emit("hostlive", { id: h.id, live: h.live });
  return { ok: true, verified: h.verified, currentJob: h.currentJob };
});
route("GET", "/v1/agent/next", (req, p, res) => {
  const h = hostAuth(req);
  h.lastSeen = now(); h.wasOnline = true;
  if (h.currentJob) return { busy: h.currentJob };
  const j = pickFor(h);
  if (j) return assign(j, h);
  const old = waiting.get(h.id); if (old) { clearTimeout(old.timer); send(old.res, 204, {}); }
  const timer = setTimeout(() => { waiting.delete(h.id); send(res, 204, {}); }, LONG_POLL_MS);
  waiting.set(h.id, { res, timer });
  req.on("close", () => { if (waiting.get(h.id)?.res === res) { clearTimeout(timer); waiting.delete(h.id); } });
  return undefined; // response sent later
});
route("POST", "/v1/agent/jobs/:id/receipts", async (req, p) => {
  const h = hostAuth(req); const j = S.jobs[p.id];
  if (!j || j.host !== h.id) throw Object.assign(new Error("not your job"), { code: 403 });
  const rcpt = await json(req);
  h.lastSeen = now();
  const ok = verifyReceipt(h.publicKey, rcpt) && rcpt.job === j.id && rcpt.node === h.id;
  if (!ok) { emit("job", { job: publicJob(j), msg: `${j.id}: rejected a receipt with a bad signature from ${h.name}` }); throw Object.assign(new Error("bad receipt signature"), { code: 400 }); }
  if (j.type !== "proof") M.addReceipt(j.id, rcpt); else j.receiptCount = (j.receiptCount || 0) + 1;
  j.status = "running";
  emit("job", { job: publicJob(j), msg: `${j.id}: signed receipt #${rcpt.seq} from ${h.name} (${((rcpt.t1 - rcpt.t0) / 1000).toFixed(0)} s at ${rcpt.avgUtil}% load)` });
  save();
  return { ok: true };
});
route("GET", "/v1/agent/jobs/:id/inputs/:sha", (req, p, res) => {
  const h = hostAuth(req); const j = S.jobs[p.id];
  if (!j || j.host !== h.id) throw Object.assign(new Error("not your job"), { code: 403 });
  if (!(j.payload.inputs || []).some((i) => i.sha256 === p.sha)) throw Object.assign(new Error("not an input of this job"), { code: 404 });
  const f = join(DATA, "inputs", p.sha);
  if (!SHA.test(p.sha) || !existsSync(f)) throw Object.assign(new Error("input missing on the coordinator"), { code: 404 });
  h.lastSeen = now();
  res.writeHead(200, { "content-type": "application/octet-stream" });
  createReadStream(f).pipe(res);
  return undefined;
});
route("PUT", "/v1/agent/jobs/:id/outputs/:name", async (req, p) => {
  const h = hostAuth(req); const j = S.jobs[p.id];
  if (!j || j.host !== h.id) throw Object.assign(new Error("not your job"), { code: 403 });
  const buf = await readBody(req);
  const dir = join(DATA, "outputs", j.id); mkdirSync(dir, { recursive: true });
  const name = basename(p.name).replace(/[^\w.\-]/g, "_");
  writeFileSync(join(dir, name), buf);
  j.outputs = [...j.outputs.filter((o) => o.name !== name), { name, bytes: buf.length, sha256: sha(buf) }];
  save();
  return { ok: true, sha256: sha(buf) };
});
route("POST", "/v1/agent/jobs/:id/complete", async (req, p) => {
  const h = hostAuth(req); const j = S.jobs[p.id];
  if (!j || j.host !== h.id) throw Object.assign(new Error("not your job"), { code: 403 });
  const b = await json(req);
  h.lastSeen = now();
  if (b.failed) { finish(j, h, { failed: true, error: String(b.error || "failed").slice(0, 500) }); save(); return { ok: true }; }
  if (j.type === "proof") {
    const v = verifyProof(j.payload, b.result || {});
    // only record measured speed when the answer was right: a cheater's numbers are meaningless
    h.verified = v.pass; h.proof = { at: now(), pass: v.pass, reasons: v.reasons, memGBs: v.pass ? v.memGBs : null, memMB: j.payload.mem_mb };
    const n = M.nodes.get(h.id);
    if (v.pass && v.memGBs) n.bandwidthGBs = Math.round(v.memGBs);
    if (!v.pass) n.reliability = reliability({ verification: 0 }); // fake GPU: score 0, quarantined
    finish(j, h, { verification: v });
    emit("host", { host: publicHost(h), msg: v.pass ? `${h.name} passed proof-of-GPU (${j.payload.mem_mb} MB VRAM checked, ${Math.round(v.memGBs)} GB/s): eligible for paid jobs`
                                                     : `${h.name} FAILED proof-of-GPU: ${v.reasons.join(", ")}` });
    save(); pump();
    return { ok: true, verified: v.pass };
  }
  let verification = null, failed = false;
  if (j.type === "compute-check") {
    const f = join(DATA, "outputs", j.id, "chunks.bin");
    if (!existsSync(f)) { failed = true; verification = { pass: false, reasons: ["no chunks.bin uploaded"] }; }
    else verification = verifyChunks(j.payload, readFileSync(f)); // a failure is handled like a failed spot-check below
  }
  const resultHash = j.outputs.length ? sha(j.outputs.map((o) => o.sha256).sort().join("")) : (b.resultHash || null);
  finish(j, h, { resultHash, failed, verification, result: b.result || null });
  if (verification && !verification.pass && !failed) {
    M.resolveSpotCheck(j.id, "expected-" + j.id); // mismatch → clawback + slash + score drop
    emit("job", { job: publicJob(j), msg: `${j.id}: verification FAILED (${verification.reasons.join(", ")}): host earnings clawed back` });
  } else if (verification?.pass) {
    emit("job", { job: publicJob(j), msg: `${j.id}: verified ${verification.checked.length} random chunks of ${verification.chunks} exactly ✓` });
  }
  save(); pump();
  return { ok: true, verification };
});

// --- dashboard + events
route("GET", "/v1/events", (req, p, res) => {
  res.writeHead(200, { "content-type": "text/event-stream", "cache-control": "no-cache", connection: "keep-alive", "access-control-allow-origin": "*" });
  res.write(`event: hello\ndata: {}\n\n`);
  clients.add(res);
  const ka = setInterval(() => res.write(": ka\n\n"), 20_000);
  req.on("close", () => { clearInterval(ka); clients.delete(res); });
  return undefined;
});
const STATIC = join(HERE, "public");
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".svg": "image/svg+xml" };
function serveStatic(req, res) {
  const u = new URL(req.url, "http://x").pathname;
  const f = join(STATIC, u === "/" ? "index.html" : basename(u));
  if (!existsSync(f)) return false;
  res.writeHead(200, { "content-type": MIME[extname(f)] || "application/octet-stream" });
  createReadStream(f).pipe(res);
  return true;
}

const server = http.createServer(async (req, res) => {
  if (req.method === "OPTIONS") return send(res, 204, {}, { "access-control-allow-headers": "authorization, content-type", "access-control-allow-methods": "GET,POST,PUT" });
  const path = new URL(req.url, "http://x").pathname;
  for (const r of routes) {
    const m = r.method === req.method && path.match(r.re);
    if (!m) continue;
    try {
      const out = await r.fn(req, m.groups || {}, res);
      if (out !== undefined && !res.headersSent) send(res, 200, out);
    } catch (e) {
      if (!res.headersSent) send(res, e.code && Number.isInteger(e.code) ? e.code : 400, { error: e.message });
    }
    return;
  }
  if (req.method === "GET" && serveStatic(req, res)) return;
  send(res, 404, { error: "not found" });
});

load();
server.listen(PORT, () => console.log(`gpu-rewards coordinator on http://localhost:${PORT}  (data: ${DATA})`));
