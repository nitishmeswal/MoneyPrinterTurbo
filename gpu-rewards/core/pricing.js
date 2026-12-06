// Pricing with every input visible. All money in integer minor units (paise).

export const DEFAULT_MARKET = {
  currency: "INR",
  // Base rate per GPU-hour by class, in paise. Placeholder anchored to mid-2026
  // public trackers (RTX 5070 ≈ $0.08–0.20/hr on community clouds); tune with real demand.
  baseRatePerHour: { "8GB": 600, "12GB": 900, "16GB": 1400, "24GB": 2400, "32GB+": 4000 },
  platformFeePct: 15,
  electricityPaisePerKWh: 800, // the HOST's price; each host should set their own
};

export function gpuClass(vramGB) {
  if (!vramGB) return "8GB";
  if (vramGB >= 32) return "32GB+";
  if (vramGB >= 24) return "24GB";
  if (vramGB >= 16) return "16GB";
  if (vramGB >= 12) return "12GB";
  return "8GB";
}

/** The least a host should accept: their own electricity at full load, plus a margin. */
export function hostFloorPerHour(node, market = DEFAULT_MARKET, marginPct = 25) {
  const elec = Math.ceil((node.loadW / 1000) * market.electricityPaisePerKWh);
  return { floor: Math.ceil(elec * (1 + marginPct / 100)), electricityPerHour: elec,
           formula: `${node.loadW} W ÷ 1000 × ${market.electricityPaisePerKWh} paise/kWh × (1 + ${marginPct}%)` };
}

/**
 * Quote for running `hours` of work on `node` at `tierMultiplier`.
 * Returns what the renter pays, what the platform keeps, what the host gets,
 * and the host's estimated electricity: the same breakdown every party sees.
 */
export function quote({ node, hours, tierMultiplier = 1, market = DEFAULT_MARKET, hostMinRate = 0 }) {
  const base = market.baseRatePerHour[gpuClass(node.vramGB)];
  const rate = Math.max(Math.round(base * tierMultiplier), hostMinRate);
  const gross = Math.round(rate * hours);
  const fee = Math.round((gross * market.platformFeePct) / 100);
  const host = gross - fee;
  const electricity = Math.round(hours * (node.loadW / 1000) * market.electricityPaisePerKWh);
  return {
    ratePerHour: rate, hours, gross, platformFee: fee, hostGets: host,
    hostElectricityEst: electricity, hostNetEst: host - electricity,
    lines: [
      `rate = max(base ${base} × tier ${tierMultiplier}, host minimum ${hostMinRate}) = ${rate} paise/h`,
      `gross = ${rate} × ${hours} h = ${gross}`,
      `platform fee = ${market.platformFeePct}% of gross = ${fee}`,
      `host gets = gross − fee = ${host}`,
      `host electricity ≈ ${hours} h × ${node.loadW} W × ${market.electricityPaisePerKWh}/kWh = ${electricity}`,
    ],
  };
}
