// Node cards and reliability scores, built from measured data (GPU Scope's
// GPU Week export + Kernel Lab benchmark), never from what a host types in.

/**
 * Explicit, published weights: a host can see exactly why their score is what it is.
 *   score = (0.4×uptime + 0.4×completion + 0.2×health) × verification²
 * Verification multiplies (squared) instead of adding: honest-but-flaky hosts
 * lose a little, hosts caught faking results lose almost everything.
 */
export const RELIABILITY_WEIGHTS = {
  uptime: 0.4,        // was online for the hours it promised
  completion: 0.4,    // jobs finished vs jobs dropped
  health: 0.2,        // not thermally throttling / no driver resets
};

export function reliability({ uptime = 1, completion = 1, verification = 1, thermalLimitedFrac = 0, driverErrorsPerWeek = 0 } = {}) {
  const health = Math.max(0, 1 - thermalLimitedFrac * 2 - Math.min(0.5, driverErrorsPerWeek * 0.05));
  const parts = { uptime, completion, verification, health };
  const base = Object.entries(RELIABILITY_WEIGHTS).reduce((s, [k, w]) => s + w * clamp01(parts[k]), 0);
  const score = base * clamp01(verification) ** 2;
  return {
    score: round3(score),
    parts: Object.fromEntries(Object.entries(parts).map(([k, v]) => [k, round3(clamp01(v))])),
    formula: "(0.4×uptime + 0.4×completion + 0.2×health) × verification²",
  };
}

/**
 * Tiers decide which jobs a node may take.
 *  casual     : anyone; interruptible, low-stakes jobs only; no deposit needed
 *  pro        : refundable stake posted + score ≥ 0.85; normal jobs
 *  enterprise : bigger stake + score ≥ 0.95 + 2 weeks of history; SLA jobs
 */
export const TIERS = {
  casual: { minScore: 0, stake: 0, minHistoryDays: 0, rateMultiplier: 1.0, spotCheck: 0.15 },
  pro: { minScore: 0.85, stake: 50_000, minHistoryDays: 7, rateMultiplier: 1.2, spotCheck: 0.05 },
  enterprise: { minScore: 0.95, stake: 250_000, minHistoryDays: 14, rateMultiplier: 1.5, spotCheck: 0.03 },
};

export function tierFor(node) {
  const order = ["enterprise", "pro", "casual"];
  for (const t of order) {
    const T = TIERS[t];
    if (node.reliability.score >= T.minScore && (node.staked || 0) >= T.stake && (node.historyDays || 0) >= T.minHistoryDays) return t;
  }
  return "casual";
}

/** Build a node card from a GPU Week summary.json (as exported by GPU Scope). */
export function nodeFromGpuWeek(id, week, { benchmark = null, models = [], region = "unknown", rttMs = null } = {}) {
  const gpu = (week.machine?.gpus || [])[0] || {};
  const days = week.period?.observed_days || 0;
  const thermalFrac = week.period?.observed_h ? (week.thermal?.h_thermal_limited || 0) / week.period.observed_h : 0;
  return {
    id,
    gpu: gpu.name || week.gpu,
    vramGB: gpu.mem_total ? Math.round(gpu.mem_total / 2 ** 30) : null,
    cc: gpu.cc ? parseFloat(gpu.cc) : null,
    fp32Tflops: benchmark?.compute?.fp32?.tflops ?? null,
    tensorTflops: benchmark?.compute?.tensor_fp16_fp16acc?.tflops ?? null,
    bandwidthGBs: benchmark?.bandwidth?.gb_per_s ?? null,
    loadW: week.energy?.load_w ?? gpu.power_default_w ?? 200,
    availability: week.heatmap || null, // 7×24 fraction of each hour that was rentable
    rentableHoursPerDay: week.hours?.rentable_per_day ?? 0,
    historyDays: days,
    models,
    region,
    rttMs,
    staked: 0,
    reliability: reliability({ thermalLimitedFrac: thermalFrac, driverErrorsPerWeek: (week.driver_errors || 0) / Math.max(days / 7, 1e-9) }),
  };
}

/** Probability the node is free at a given time, from its measured weekly pattern. */
export function availableProb(node, date) {
  if (!node.availability) return 0;
  const wd = (date.getDay() + 6) % 7; // Mon=0 like Python's weekday()
  const v = node.availability[wd]?.[date.getHours()];
  return v == null ? 0 : v;
}

const clamp01 = (v) => Math.max(0, Math.min(1, v));
const round3 = (v) => Math.round(v * 1000) / 1000;
