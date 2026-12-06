// Matching jobs to nodes. Every exclusion has a reason, so a host can always
// see why their node did or didn't get work.
import { tierFor, TIERS, availableProb } from "./nodes.js";

const TIER_RANK = { casual: 0, pro: 1, enterprise: 2 };
export const QUARANTINE_BELOW = 0.75;

/**
 * job: { vramGB, minCC, needsTensor, minTier, models[], nodes[], maxRttMs, workload }
 * (models = files the host's ComfyUI lists; nodes = ComfyUI node types the workflow needs)
 * Returns { ranked: [{node, score, why}], excluded: [{node, reasons[]}] }
 */
export function match(job, nodes, now = new Date(), { online = () => true, busy = () => false } = {}) {
  const ranked = [], excluded = [];
  for (const n of nodes) {
    const reasons = [];
    const tier = tierFor(n);
    if (n.reliability.score < QUARANTINE_BELOW) reasons.push(`quarantined: reliability ${n.reliability.score} < ${QUARANTINE_BELOW} (recovers as spot-checks pass)`);
    if (!online(n)) reasons.push("offline");
    if (busy(n)) reasons.push("already running a job");
    if (job.vramGB && (n.vramGB || 0) < job.vramGB) reasons.push(`needs ${job.vramGB} GB VRAM, has ${n.vramGB}`);
    if (job.minCC && (n.cc || 0) < job.minCC) reasons.push(`needs compute capability ${job.minCC}+, has ${n.cc}`);
    if (job.needsTensor && !n.tensorTflops) reasons.push("needs Tensor Cores");
    if (job.minTier && TIER_RANK[tier] < TIER_RANK[job.minTier]) reasons.push(`job needs ${job.minTier} tier, node is ${tier}`);
    const missing = (job.models || []).filter((m) => !(n.models || []).includes(m));
    if (missing.length) reasons.push(`missing model(s): ${missing.join(", ")}`);
    const noNode = (job.nodes || []).filter((x) => !(n.nodes || []).includes(x));
    if (noNode.length) reasons.push(`ComfyUI is missing node type(s): ${noNode.join(", ")}`);
    if (job.maxRttMs != null && (n.rttMs == null || n.rttMs > job.maxRttMs)) reasons.push(`round-trip ${n.rttMs ?? "?"} ms > ${job.maxRttMs} ms allowed`);
    if (reasons.length) { excluded.push({ node: n.id, reasons }); continue; }
    // Higher is better: reliability first, then how likely the node stays free, then speed per rupee.
    const avail = n.availability ? availableProb(n, now) : 0.5;
    const speed = n.tensorTflops || n.fp32Tflops || 1;
    const score = n.reliability.score * 0.6 + avail * 0.25 + Math.min(1, speed / 200) * 0.15;
    ranked.push({ node: n.id, tier, score: Math.round(score * 1000) / 1000,
                  why: `0.6×reliability ${n.reliability.score} + 0.25×free-now ${avail.toFixed(2)} + 0.15×speed ${speed}` });
  }
  ranked.sort((a, b) => b.score - a.score);
  return { ranked, excluded, spotCheckRate: (t) => TIERS[t].spotCheck };
}
