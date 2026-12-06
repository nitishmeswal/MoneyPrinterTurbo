// The market: money rules + job lifecycle on top of the ledger.
//
// Accounts
//   external:bank            the outside world (top-ups in, payouts out)
//   renter:<id>              renter's refundable cash
//   renter:<id>:bonus        renter's non-refundable bonus credit (enterprise prepay perk)
//   escrow:<job>             money locked for one job until it's settled
//   host:<id>                host's earned, withdrawable balance
//   stake:<id>               host's refundable deposit; can be slashed for cheating/no-shows
//   platform:fees            platform revenue
//   platform:promo           funds bonus credit (platform marketing budget)
//   platform:insurance       part of every slash, pays SLA credits
//
// Job states: created → held → assigned → running → settled | failed
import { Ledger } from "./ledger.js";
import { meter } from "./receipts.js";
import { tierFor, TIERS, reliability } from "./nodes.js";
import { quote, DEFAULT_MARKET } from "./pricing.js";

export const RULES = {
  enterprisePrepayBonus: [ // prepay ≥ amount → bonus %, bonus is credit only (not refundable)
    { min: 10_000_00, pct: 10 }, { min: 1_00_000_00, pct: 15 },
  ],
  slashPct: { verificationFail: 50, noShow: 5 },   // % of stake
  slashToRenterPct: 70,                            // rest goes to platform:insurance
  stakeCooldownMs: 7 * 24 * 3600 * 1000,           // stake can be withdrawn a week after last job
};

export class Market {
  constructor({ market = DEFAULT_MARKET, clock = () => Date.now(), ledger = new Ledger() } = {}) {
    this.market = market; this.clock = clock; this.ledger = ledger;
    this.nodes = new Map(); this.jobs = new Map(); this.keys = new Map(); this.log = [];
  }
  post(e) { return this.ledger.post(e, this.clock()); }
  note(msg, data = {}) { this.log.push({ t: this.clock(), msg, ...data }); }

  // ------------------------------------------------------------- renters
  topUp(renter, amount) { return this.post({ type: "topup", from: "external:bank", to: `renter:${renter}`, amount }); }

  /** Enterprise "pay to get in": prepay cash (refundable if unused) and get bonus credit on top. */
  enterprisePrepay(renter, amount) {
    this.topUp(renter, amount);
    const tier = [...RULES.enterprisePrepayBonus].reverse().find((t) => amount >= t.min);
    let bonus = 0;
    if (tier) {
      bonus = Math.round((amount * tier.pct) / 100);
      if (this.ledger.balance("platform:promo") < bonus) this.post({ type: "promo-fund", from: "external:bank", to: "platform:promo", amount: bonus - this.ledger.balance("platform:promo") });
      this.post({ type: "bonus", from: "platform:promo", to: `renter:${renter}:bonus`, amount: bonus, memo: `${tier.pct}% prepay bonus (credit, not refundable)` });
    }
    return { cash: amount, bonus };
  }

  /** Refund unused cash. Bonus credit is never paid out as money. */
  refundRenter(renter) {
    const cash = this.ledger.balance(`renter:${renter}`);
    if (cash > 0) this.post({ type: "refund", from: `renter:${renter}`, to: "external:bank", amount: cash, memo: "unused prepaid balance" });
    return cash;
  }

  // ------------------------------------------------------------- hosts
  registerNode(node, publicKey) { this.nodes.set(node.id, { ...node, staked: node.staked || 0, lastJobAt: 0 }); this.keys.set(node.id, publicKey); }

  stake(hostId, amount) {
    this.post({ type: "host-deposit", from: "external:bank", to: `host:${hostId}`, amount });
    this.post({ type: "stake", from: `host:${hostId}`, to: `stake:${hostId}`, amount });
    this.nodes.get(hostId).staked = this.ledger.balance(`stake:${hostId}`);
  }

  unstake(hostId) {
    const n = this.nodes.get(hostId);
    if (this.clock() - n.lastJobAt < RULES.stakeCooldownMs) throw new Error("stake is locked until 7 days after the node's last job");
    const amt = this.ledger.balance(`stake:${hostId}`);
    if (amt > 0) this.post({ type: "unstake", from: `stake:${hostId}`, to: `host:${hostId}`, amount: amt });
    n.staked = 0;
    return amt;
  }

  payout(hostId) {
    const amt = this.ledger.balance(`host:${hostId}`);
    if (amt > 0) this.post({ type: "payout", from: `host:${hostId}`, to: "external:bank", amount: amt });
    return amt;
  }

  // ------------------------------------------------------------- jobs
  /** Renter asks for up to `maxHours` of GPU time; the worst-case cost is locked in escrow. */
  submitJob({ id, renter, maxHours, spec = {}, sla = null }) {
    // Lock the worst case: the renter's own rate cap, or the most expensive possible rate.
    const ratePerHour = spec.maxRatePerHour ?? Math.max(...Object.values(this.market.baseRatePerHour)) * TIERS.enterprise.rateMultiplier;
    const hold = Math.ceil(ratePerHour * maxHours);
    // spend bonus credit first, then cash; remember the split so refunds go back where they came from
    const fromBonus = Math.min(hold, this.ledger.balance(`renter:${renter}:bonus`));
    const fromCash = hold - fromBonus;
    if (fromBonus) this.post({ type: "hold", from: `renter:${renter}:bonus`, to: `escrow:${id}`, amount: fromBonus, ref: id, memo: "bonus credit" });
    if (fromCash) this.post({ type: "hold", from: `renter:${renter}`, to: `escrow:${id}`, amount: fromCash, ref: id });
    const job = { id, renter, maxHours, spec, sla, state: "held", hold, fromBonus, fromCash, node: null, receipts: [], created: this.clock() };
    this.jobs.set(id, job);
    return job;
  }

  assign(jobId, nodeId) {
    const job = this.jobs.get(jobId), n = this.nodes.get(nodeId);
    job.node = nodeId; job.tier = tierFor(n); job.state = "assigned";
    job.quote = quote({ node: n, hours: job.maxHours, tierMultiplier: TIERS[job.tier].rateMultiplier, market: this.market, hostMinRate: n.minRate || 0 });
    n.lastJobAt = this.clock();
    this.note("assigned", { job: jobId, node: nodeId, tier: job.tier });
    return job;
  }

  addReceipt(jobId, receipt) { const j = this.jobs.get(jobId); j.receipts.push(receipt); j.state = "running"; }

  /** Pay for verified GPU time only; everything else goes back to the renter. */
  settle(jobId, { resultHash = null, failed = false } = {}) {
    const job = this.jobs.get(jobId);
    const m = meter(job.receipts, { publicKey: this.keys.get(job.node), job: jobId, node: job.node });
    const hours = Math.min(m.seconds / 3600, job.maxHours);
    const rate = job.quote.ratePerHour;
    const gross = Math.min(Math.round(rate * hours), this.ledger.balance(`escrow:${jobId}`));
    const fee = Math.round((gross * this.market.platformFeePct) / 100);
    if (gross - fee > 0) this.post({ type: "earn", from: `escrow:${jobId}`, to: `host:${job.node}`, amount: gross - fee, ref: jobId, memo: `${hours.toFixed(3)} h × ${rate}/h − fee` });
    if (fee > 0) this.post({ type: "fee", from: `escrow:${jobId}`, to: "platform:fees", amount: fee, ref: jobId, memo: `${this.market.platformFeePct}%` });
    this._refundEscrow(job);
    job.state = failed ? "failed" : "settled";
    job.result = { resultHash, billedHours: hours, gross, fee, hostGets: gross - fee, rejectedReceipts: m.rejected };
    if (failed && job.sla) this._slaCredit(job);
    // Casual hosts may walk back to their PC at any time; only hosts who took a
    // job at a committed tier (pro/enterprise) lose stake for dropping it.
    if (failed && job.tier !== "casual") this.slash(job.node, "noShow", job);
    const n = this.nodes.get(job.node);
    n.done = (n.done || 0) + (failed ? 0 : 1); n.dropped = (n.dropped || 0) + (failed ? 1 : 0);
    this._rescore(n);
    return job.result;
  }

  /** Reliability follows behaviour: dropped jobs and failed spot-checks lower the score. */
  _rescore(n) {
    const p = n.reliability.parts;
    const completion = (n.done || 0) + (n.dropped || 0) ? n.done / (n.done + n.dropped) : p.completion;
    // Prior of 3 passed checks: one bad check quarantines a host (score < 0.75)
    // without zeroing an honest one forever; repeated fails sink it.
    const verification = n.checks ? (n.checks - n.checkFails + 3) / (n.checks + 3) : p.verification;
    n.reliability = reliability({ uptime: p.uptime, completion, verification, thermalLimitedFrac: (1 - p.health) / 2 });
  }

  _refundEscrow(job) {
    const left = this.ledger.balance(`escrow:${job.id}`);
    if (left <= 0) return;
    // return the unused part in the same proportion it came in (bonus credit vs refundable cash)
    const bonusShare = job.hold ? Math.round((left * job.fromBonus) / job.hold) : 0;
    const cashShare = left - bonusShare;
    if (cashShare > 0) this.post({ type: "release", from: `escrow:${job.id}`, to: `renter:${job.renter}`, amount: cashShare, ref: job.id, memo: "unused hold returned" });
    if (bonusShare > 0) this.post({ type: "release", from: `escrow:${job.id}`, to: `renter:${job.renter}:bonus`, amount: bonusShare, ref: job.id, memo: "unused bonus credit returned" });
  }

  /** Enterprise SLA breach: credit the renter from the insurance pool (funded by slashes). */
  _slaCredit(job) {
    const want = job.sla.creditOnFail || 0;
    const have = this.ledger.balance("platform:insurance");
    const amt = Math.min(want, have);
    if (amt > 0) this.post({ type: "sla-credit", from: "platform:insurance", to: `renter:${job.renter}:bonus`, amount: amt, ref: job.id, memo: "SLA breach credit" });
  }

  // ------------------------------------------------------------- verification & penalties
  /** Did this job get picked for a duplicate run on a second node? Deterministic per job id for auditability. */
  isSpotChecked(job) {
    const rate = TIERS[job.tier || "casual"].spotCheck;
    let h = 0; for (const c of job.id) h = (h * 31 + c.charCodeAt(0)) >>> 0;
    return (h % 10_000) / 10_000 < rate;
  }

  /** Compare a spot-check re-run; a mismatch slashes the original host. */
  resolveSpotCheck(jobId, checkResultHash) {
    const job = this.jobs.get(jobId);
    const pass = job.result?.resultHash === checkResultHash;
    const n = this.nodes.get(job.node);
    n.checks = (n.checks || 0) + 1; n.checkFails = (n.checkFails || 0) + (pass ? 0 : 1);
    if (!pass) {
      this.slash(job.node, "verificationFail", job);
      // the renter shouldn't pay for a wrong result: claw back the host's earnings for this job
      const earned = job.result.hostGets;
      const back = Math.min(earned, this.ledger.balance(`host:${job.node}`));
      if (back > 0) this.post({ type: "clawback", from: `host:${job.node}`, to: `renter:${job.renter}`, amount: back, ref: jobId, memo: "result failed verification" });
    }
    this._rescore(n);
    this.note("spot-check", { job: jobId, node: job.node, pass });
    return pass;
  }

  slash(hostId, reason, job) {
    const staked = this.ledger.balance(`stake:${hostId}`);
    const amt = Math.floor((staked * RULES.slashPct[reason]) / 100);
    if (amt <= 0) { this.note("penalty (no stake to slash)", { host: hostId, reason }); return 0; }
    const toRenter = Math.floor((amt * RULES.slashToRenterPct) / 100);
    if (toRenter > 0) this.post({ type: "slash", from: `stake:${hostId}`, to: `renter:${job.renter}`, amount: toRenter, ref: job.id, memo: `${reason}: compensation` });
    if (amt - toRenter > 0) this.post({ type: "slash", from: `stake:${hostId}`, to: "platform:insurance", amount: amt - toRenter, ref: job.id, memo: `${reason}: insurance pool` });
    this.nodes.get(hostId).staked = this.ledger.balance(`stake:${hostId}`);
    return amt;
  }

  /** One host's statement: every paisa in and out, with the hash of each ledger entry. */
  hostStatement(hostId) {
    return { earned: this.ledger.statement(`host:${hostId}`), stake: this.ledger.statement(`stake:${hostId}`),
             balance: this.ledger.balance(`host:${hostId}`), staked: this.ledger.balance(`stake:${hostId}`) };
  }
}
