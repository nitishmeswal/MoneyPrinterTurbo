import { test } from "node:test";
import assert from "node:assert/strict";
import { Ledger } from "../core/ledger.js";
import { newNodeKeys, signReceipt, meter } from "../core/receipts.js";
import { reliability, tierFor } from "../core/nodes.js";
import { quote, hostFloorPerHour } from "../core/pricing.js";
import { match } from "../core/matcher.js";
import { Market } from "../core/market.js";

const node = (id, o = {}) => ({ id, gpu: "RTX 5070", vramGB: 12, cc: 12, fp32Tflops: 32, tensorTflops: 140, loadW: 235,
  models: ["sdxl"], rttMs: 15, staked: 0, historyDays: 10, reliability: reliability(), availability: null, ...o });

function receipts(keys, job, nodeId, n, { secs = 300, util = 95, t0 = 0 } = {}) {
  return Array.from({ length: n }, (_, i) => signReceipt(keys.privateKey,
    { job, node: nodeId, seq: i, t0: t0 + i * secs * 1000, t1: t0 + (i + 1) * secs * 1000, avgUtil: util, outHash: "h" + i }));
}

test("ledger: balances, conservation and tamper detection", () => {
  const L = new Ledger();
  L.post({ type: "topup", from: "external:bank", to: "renter:a", amount: 1000 });
  L.post({ type: "hold", from: "renter:a", to: "escrow:j", amount: 600 });
  assert.equal(L.balance("renter:a"), 400);
  assert.throws(() => L.post({ type: "x", from: "renter:a", to: "host:h", amount: 401 }), /insufficient/);
  assert.throws(() => L.post({ type: "x", from: "renter:a", to: "host:h", amount: 1.5 }), /integer/);
  assert.deepEqual(L.verify().ok, true);
  const forged = Ledger.fromJSON(L.toJSON().map((e, i) => (i === 0 ? { ...e, amount: 999999 } : e)));
  const v = forged.verify();
  assert.equal(v.ok, false); assert.equal(v.seq, 0);
});

test("receipts: forged, replayed and idle receipts are not billed", () => {
  const k = newNodeKeys();
  const rs = receipts(k, "j1", "n1", 4);
  assert.equal(meter(rs, { publicKey: k.publicKey, job: "j1", node: "n1" }).seconds, 1200);
  const forged = [...rs.slice(0, 3), { ...rs[3], t1: rs[3].t1 + 3_600_000 }];       // stretched the last receipt
  const m1 = meter(forged, { publicKey: k.publicKey, job: "j1", node: "n1" });
  assert.equal(m1.seconds, 900); assert.equal(m1.rejected[0].why, "bad signature");
  const replay = [...rs, rs[1]];
  assert.equal(meter(replay, { publicKey: k.publicKey, job: "j1", node: "n1" }).seconds, 1200);
  const idle = receipts(k, "j1", "n1", 2, { util: 3 });
  assert.equal(meter(idle, { publicKey: k.publicKey, job: "j1", node: "n1" }).seconds, 0);
});

test("receipts: an unbilled model-loading minute doesn't stop the minutes after it being paid", () => {
  // Real LTX job on 2026-12-03: minute 0 loading weights at 20% load, minute 1 rendering at 68%, a 2 s tail at 1%.
  const k = newNodeKeys();
  const at = (seq, t0, t1, avgUtil) => signReceipt(k.privateKey, { job: "j", node: "n", seq, t0, t1, avgUtil, outHash: null });
  const rs = [at(0, 0, 60_000, 20), at(1, 60_000, 120_000, 68), at(2, 120_000, 122_000, 1)];
  const m = meter(rs, { publicKey: k.publicKey, job: "j", node: "n" });
  assert.equal(m.seconds, 60);
  assert.deepEqual(m.accepted, [1]);
  assert.deepEqual(m.rejected.map((r) => r.seq), [0, 2]);
  assert.ok(m.rejected.every((r) => /below 50%/.test(r.why)));
  // a replay of an unbilled receipt is still a replay
  assert.equal(meter([...rs, rs[0]], { publicKey: k.publicKey, job: "j", node: "n" }).seconds, 60);
});

test("pricing: quote breakdown adds up and floor covers electricity", () => {
  const q = quote({ node: node("n"), hours: 2 });
  assert.equal(q.gross, q.platformFee + q.hostGets);
  assert.equal(q.hostNetEst, q.hostGets - q.hostElectricityEst);
  const f = hostFloorPerHour(node("n"));
  assert.ok(f.floor > f.electricityPerHour);
});

test("matcher: excludes with reasons and ranks reliable nodes first", () => {
  const good = node("good"), flaky = node("flaky", { reliability: reliability({ uptime: 0.8, completion: 0.6 }) });
  const small = node("small", { vramGB: 8 }), far = node("far", { rttMs: 80 });
  const cheat = node("cheat", { reliability: reliability({ verification: 0.2 }) });
  const r = match({ vramGB: 12, models: ["sdxl"], maxRttMs: 40 }, [flaky, good, small, far, cheat]);
  assert.deepEqual(r.ranked.map((x) => x.node), ["good", "flaky"]);
  assert.match(r.excluded.find((e) => e.node === "cheat").reasons[0], /quarantined/);
  assert.match(r.excluded.find((e) => e.node === "small").reasons[0], /VRAM/);
  assert.match(r.excluded.find((e) => e.node === "far").reasons[0], /round-trip/);
});

test("matcher: a ComfyUI job only goes to hosts that have every node type it needs", () => {
  const ready = node("ready", { nodes: ["MeshLoadCond", "VHS_VideoCombine"] });
  const bare = node("bare", { nodes: ["VHS_VideoCombine"] });
  const r = match({ vramGB: 12, nodes: ["MeshLoadCond", "VHS_VideoCombine"] }, [bare, ready]);
  assert.deepEqual(r.ranked.map((x) => x.node), ["ready"]);
  assert.match(r.excluded.find((e) => e.node === "bare").reasons[0], /missing node type\(s\): MeshLoadCond/);
});

test("tiers: stake + score + history unlock pro/enterprise", () => {
  assert.equal(tierFor(node("a")), "casual");
  assert.equal(tierFor(node("b", { staked: 50_000 })), "pro");
  assert.equal(tierFor(node("c", { staked: 250_000, historyDays: 20 })), "enterprise");
  // 70 % uptime → score 0.895: too low for enterprise (0.95), still fine for pro (0.85)
  assert.equal(tierFor(node("d", { staked: 250_000, historyDays: 20, reliability: reliability({ uptime: 0.7 }) })), "pro");
  assert.equal(tierFor(node("e", { staked: 250_000, historyDays: 20, reliability: reliability({ uptime: 0.3, completion: 0.5 }) })), "casual");
});

test("market: full job pays host for verified time, refunds the rest, books the fee", () => {
  const M = new Market(); const k = newNodeKeys();
  M.registerNode(node("n1"), k.publicKey);
  M.topUp("r1", 10_000);
  const job = M.submitJob({ id: "job-1", renter: "r1", maxHours: 2, spec: { maxRatePerHour: 1500 } });
  assert.equal(M.ledger.balance("escrow:job-1"), 3000);
  M.assign("job-1", "n1");
  for (const r of receipts(k, "job-1", "n1", 6)) M.addReceipt("job-1", r); // 30 min
  const res = M.settle("job-1", { resultHash: "out" });
  assert.equal(res.billedHours, 0.5);
  assert.equal(res.gross, 450);                       // 0.5 h × 900 (12GB class, casual tier)
  assert.equal(M.ledger.balance("host:n1"), res.hostGets);
  assert.equal(M.ledger.balance("platform:fees"), res.fee);
  assert.equal(M.ledger.balance("escrow:job-1"), 0);
  assert.equal(M.ledger.balance("renter:r1"), 10_000 - 450);
  assert.ok(M.ledger.verify().ok);
});

test("market: failed job + failed spot check slash the stake and compensate the renter", () => {
  const M = new Market(); const k = newNodeKeys();
  M.registerNode(node("n1"), k.publicKey);
  M.stake("n1", 50_000);
  M.topUp("r1", 10_000);
  M.submitJob({ id: "j", renter: "r1", maxHours: 1, spec: { maxRatePerHour: 2000 } });
  M.assign("j", "n1");
  for (const r of receipts(k, "j", "n1", 2)) M.addReceipt("j", r);
  const res = M.settle("j", { resultHash: "wrong" });
  const before = M.ledger.balance("renter:r1");
  assert.equal(M.resolveSpotCheck("j", "right"), false);
  const slashed = 25_000;                               // 50 % of stake
  assert.equal(M.ledger.balance("stake:n1"), 50_000 - slashed);
  // renter gets 70 % of the slash AND the host's earnings for the bad job back
  assert.equal(M.ledger.balance("renter:r1"), before + slashed * 0.7 + res.hostGets);
  assert.equal(M.ledger.balance("host:n1"), 0);
  assert.ok(M.nodes.get("n1").reliability.parts.verification < 1);
  assert.equal(M.ledger.balance("platform:insurance"), slashed * 0.3);
  assert.ok(M.ledger.verify().ok);
});

test("market: enterprise prepay bonus is spendable credit but never refunded as cash", () => {
  const M = new Market(); const k = newNodeKeys();
  M.registerNode(node("n1", { staked: 0 }), k.publicKey);
  const p = M.enterprisePrepay("ent", 10_000_00);
  assert.equal(p.bonus, 1_000_00);
  M.submitJob({ id: "e1", renter: "ent", maxHours: 1, spec: { maxRatePerHour: 1_200_00 } }); // uses all bonus + some cash
  M.assign("e1", "n1");
  M.settle("e1", {});                                    // no receipts: nothing billed, everything returned
  assert.equal(M.ledger.balance("renter:ent:bonus"), 1_000_00);
  assert.equal(M.refundRenter("ent"), 10_000_00);         // only the cash comes back
  assert.equal(M.ledger.balance("renter:ent:bonus"), 1_000_00);
  assert.ok(M.ledger.verify().ok);
});

test("market: stake cannot be pulled right after a job", () => {
  let now = 0; const M = new Market({ clock: () => now }); const k = newNodeKeys();
  M.registerNode(node("n1"), k.publicKey); M.stake("n1", 50_000);
  M.topUp("r", 5000); M.submitJob({ id: "j", renter: "r", maxHours: 1, spec: { maxRatePerHour: 1000 } }); M.assign("j", "n1");
  assert.throws(() => M.unstake("n1"), /locked/);
  now += 8 * 24 * 3600 * 1000;
  assert.equal(M.unstake("n1"), 50_000);
});
