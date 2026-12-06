/* Shared maths for the organic beat-morph series (S21-S30).
 *
 * The core idea (the "essence" of S07 Liquid, generalised): the picture is a continuous field (radii,
 * positions, distances, displacements) and every beat pushes it to a NEW STATE through a spring. States
 * are superposed, value = S0 + sum_k (S_k - S_(k-1)) * spring(t - t_k), so a new beat can arrive before the
 * last one settled and nothing ever jumps. Overshoot + settle is what makes it read as alive.
 *
 * - sp(): closed-form damped spring (cheap enough to run per dot, per sample, per frame).
 * - morph() / morphNum(): the superposition over beat events.
 * - beatAt() / throb(): where we are on the grid, and a 1 -> 0 envelope that fires on each kick.
 * - closedPath() / openPath(): Catmull-Rom smoothing for sampled outlines.
 * - wave(): smooth deterministic 1D noise for wobble.
 */
export type V2 = [number, number];
export type Spring = { z: number; f: number };
export const JELLY: Spring = { z: 0.28, f: 2.2 }; // loose, many wobbles
export const BOUNCE: Spring = { z: 0.42, f: 2.8 }; // one clear overshoot + a small one
export const SNAPPY: Spring = { z: 0.62, f: 3.8 }; // quick, a hint of overshoot
export const SOFT: Spring = { z: 0.9, f: 1.6 }; // no overshoot, slow

/** Damped spring step response 0 -> 1 (tau seconds after the trigger). */
export const sp = (tau: number, s: Spring = BOUNCE) => {
  if (tau <= 0) return 0;
  const w = 2 * Math.PI * s.f;
  if (s.z >= 1) return 1 - (1 + w * tau) * Math.exp(-w * tau);
  const wd = w * Math.sqrt(1 - s.z * s.z);
  return 1 - Math.exp(-s.z * w * tau) * (Math.cos(wd * tau) + ((s.z * w) / wd) * Math.sin(wd * tau));
};
/** Damped oscillation that starts at 1 (an impulse response): jelly wobble, string ring. */
export const ring = (tau: number, freq = 3, decay = 5, phase = 0) => (tau < 0 ? 0 : Math.exp(-decay * tau) * Math.cos(2 * Math.PI * freq * tau + phase));

const SETTLE = 1.8;
/** Superposed spring morph between array states. `times` ascending; state(k) is the array at event k. */
export const morph = (t: number, times: number[], state: (k: number) => number[], s: Spring = BOUNCE, delay: (i: number) => number = () => 0): number[] => {
  let k = -1;
  for (let i = 0; i < times.length; i++) if (times[i] <= t) k = i;
  if (k <= 0) return state(0).slice();
  let base = k;
  while (base > 0 && t - times[base] < SETTLE + 0.6) base--;
  const out = state(base).slice();
  for (let j = base + 1; j <= k; j++) {
    const a = state(j), b = state(j - 1);
    for (let i = 0; i < out.length; i++) out[i] += (a[i] - b[i]) * sp(t - times[j] - delay(i), s);
  }
  return out;
};
export const morphNum = (t: number, times: number[], state: (k: number) => number, s: Spring = BOUNCE, delay = 0): number => {
  let k = -1;
  for (let i = 0; i < times.length; i++) if (times[i] <= t) k = i;
  if (k <= 0) return state(0);
  let v = state(0);
  for (let j = 1; j <= k; j++) v += (state(j) - state(j - 1)) * sp(t - times[j] - delay, s);
  return v;
};
/** Index of the last event at or before t (-1 before the first). */
export const lastEvent = (t: number, times: number[]) => {
  let k = -1;
  for (let i = 0; i < times.length; i++) if (times[i] <= t) k = i;
  return k;
};

/** Beat clock: n = whole beats since beat `a`, f = seconds since that beat. */
export const beatAt = (t: number, B: (n: number) => number, a = 0) => {
  const spb = B(1);
  const x = (t - B(a)) / spb;
  const n = Math.floor(x);
  return { n, x, f: (x - n) * spb, spb };
};
/** 1 on every beat, falling to 0 over `decay` seconds (the kick envelope). 0 before beat `a` / after `b`. */
export const throb = (t: number, B: (n: number) => number, a = 0, b = 1e9, decay = 0.3) => {
  if (t < B(a) || t >= B(b)) return 0;
  const { f } = beatAt(t, B, a);
  return Math.max(0, 1 - f / decay) ** 2;
};
/** Evenly spaced event times in seconds: beats a, a+step, ... < b. */
export const beats = (B: (n: number) => number, a: number, b: number, step = 1) => {
  const out: number[] = [];
  for (let x = a; x < b - 1e-6; x += step) out.push(B(x));
  return out;
};

/** Smooth closed outline through points (Catmull-Rom -> cubic Bezier). */
export const closedPath = (p: V2[]) => {
  const n = p.length;
  let d = `M${p[0][0].toFixed(1)} ${p[0][1].toFixed(1)}`;
  for (let i = 0; i < n; i++) {
    const p0 = p[(i - 1 + n) % n], p1 = p[i], p2 = p[(i + 1) % n], p3 = p[(i + 2) % n];
    d += `C${(p1[0] + (p2[0] - p0[0]) / 6).toFixed(1)} ${(p1[1] + (p2[1] - p0[1]) / 6).toFixed(1)} ${(p2[0] - (p3[0] - p1[0]) / 6).toFixed(1)} ${(p2[1] - (p3[1] - p1[1]) / 6).toFixed(1)} ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
  }
  return d + 'Z';
};
export const openPath = (p: V2[]) => {
  const n = p.length;
  let d = `M${p[0][0].toFixed(1)} ${p[0][1].toFixed(1)}`;
  for (let i = 0; i < n - 1; i++) {
    const p0 = p[Math.max(0, i - 1)], p1 = p[i], p2 = p[i + 1], p3 = p[Math.min(n - 1, i + 2)];
    d += `C${(p1[0] + (p2[0] - p0[0]) / 6).toFixed(1)} ${(p1[1] + (p2[1] - p0[1]) / 6).toFixed(1)} ${(p2[0] - (p3[0] - p1[0]) / 6).toFixed(1)} ${(p2[1] - (p3[1] - p1[1]) / 6).toFixed(1)} ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
  }
  return d;
};
/** Polar outline: radius function sampled at n angles around (cx, cy). */
export const polar = (r: number[], cx: number, cy: number, rot = 0): V2[] =>
  r.map((v, i) => {
    const a = (i / r.length) * Math.PI * 2 + rot;
    return [cx + Math.cos(a) * v, cy + Math.sin(a) * v];
  });

/** Smooth deterministic noise in about [-1, 1]. */
export const wave = (x: number, seed = 0) =>
  Math.sin(x + seed * 1.31) * 0.5 + Math.sin(x * 2.17 + seed * 2.07 + 1.3) * 0.3 + Math.sin(x * 4.31 + seed * 3.71 + 2.1) * 0.2;
export const smooth01 = (x: number) => {
  const c = Math.max(0, Math.min(1, x));
  return c * c * (3 - 2 * c);
};
