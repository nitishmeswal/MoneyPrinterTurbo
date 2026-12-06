/* beat-films core: plan types, the beat clock over the song's REAL beat grid, springs, envelopes.
 *
 * Every scene is a pure function of a Ctx built per frame:
 *   - where we are on the grid (global beat position from the analysed beat times, not a fixed BPM,
 *     so live-played or drifting songs stay locked),
 *   - which "state" we are in (step = one state change every `rate` beats: ½ on drops, 1, 2 or 4 when calm),
 *   - envelopes that fire on the beat (kick), on real transients (hit) and on kick peaks (imp),
 *   - the per-frame spectrum of the actual song (12 bands + rms/low/mid/high/onset).
 */
import { Easing } from 'remotion';

export const FPS = 30;
export const W = 1080;
export const H = 1920;

export type Tier = 0 | 1 | 2 | 3;
export type Kind = 'intro' | 'calm' | 'mid' | 'build' | 'drop' | 'high' | 'break' | 'outro' | 'hook' | 'end';
export type Scheme = { bg: string; ink: string; acc: string; sub: string };
export type Look = { schemes: Scheme[]; display: string; text: string; mono: string; extra?: string; grain: number; vignette: number; upper?: boolean; letterbox?: boolean };
/** x = per-scene extras for the Flayel films (real footage source + crops, Vox props, b-roll file, masthead...) */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type X = Record<string, any>;
export type Block = { uses: number; scene: string; a: number; b: number; tier: Tier; kind: Kind; rate: number; copy: string[]; seed: number; tin: string; sch: number; label: string; x?: X };
export type Env = { rms: string; low: string; mid: string; high: string; onset: string; spec: string[] };
export type Plan = {
  id: string; title: string; artist: string; template: 'teaser' | 'promo' | 'viral'; song: string; duration: number; frames: number;
  beats: number[]; mutes: number[]; hits: number[]; impacts: number[]; env: Env; look: Look; blocks: Block[]; brand: string; world: string; bigDrop: number;
};

// ------------------------------------------------------------------ curves + springs
export const EXPO = Easing.bezier(0.16, 1, 0.3, 1);
export const EIO = Easing.bezier(0.83, 0, 0.17, 1);
export const INOUT = Easing.bezier(0.65, 0, 0.35, 1);
export const INX = Easing.bezier(0.7, 0, 0.84, 0);
export const OUTQ = Easing.bezier(0.25, 1, 0.5, 1);
export const BACK = Easing.bezier(0.34, 1.56, 0.64, 1);
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const mix = (a: number, b: number, p: number) => a + (b - a) * p;
/** eased progress of t over [a, b] */
export const prog = (t: number, a: number, b: number, ease: (x: number) => number = EXPO) => (b <= a ? (t >= b ? 1 : 0) : ease(clamp01((t - a) / (b - a))));

export type Spring = { z: number; f: number };
export const JELLY: Spring = { z: 0.28, f: 2.2 };
export const BOUNCE: Spring = { z: 0.42, f: 2.8 };
export const SNAPPY: Spring = { z: 0.62, f: 3.8 };
export const SLAM: Spring = { z: 0.5, f: 5.2 };
export const SOFT: Spring = { z: 0.9, f: 1.6 };
/** closed-form damped spring 0 -> 1, tau seconds after the trigger */
export const sp = (tau: number, s: Spring = BOUNCE) => {
  if (tau <= 0) return 0;
  const w = 2 * Math.PI * s.f;
  if (s.z >= 1) return 1 - (1 + w * tau) * Math.exp(-w * tau);
  const wd = w * Math.sqrt(1 - s.z * s.z);
  return 1 - Math.exp(-s.z * w * tau) * (Math.cos(wd * tau) + ((s.z * w) / wd) * Math.sin(wd * tau));
};
/** damped oscillation from 1 (impulse response) */
export const ring = (tau: number, freq = 3, decay = 5) => (tau < 0 ? 0 : Math.exp(-decay * tau) * Math.cos(2 * Math.PI * freq * tau));
/** superposed spring morph between array states at event times (seconds, ascending) */
export const morph = (t: number, times: number[], state: (k: number) => number[], s: Spring = BOUNCE, delay: (i: number) => number = () => 0): number[] => {
  let k = -1;
  for (let i = 0; i < times.length; i++) if (times[i] <= t + 1e-6) k = i;
  if (k <= 0) return state(0).slice();
  let base = k;
  while (base > 0 && t - times[base] < 2.2) base--;
  const out = state(base).slice();
  for (let j = base + 1; j <= k; j++) {
    const a = state(j), b = state(j - 1);
    for (let i = 0; i < out.length; i++) out[i] += (a[i] - b[i]) * sp(t - times[j] - delay(i), s);
  }
  return out;
};
export const morphNum = (t: number, times: number[], state: (k: number) => number, s: Spring = BOUNCE): number => {
  let v = state(0);
  for (let j = 1; j < times.length; j++) {
    if (times[j] > t) break;
    v += (state(j) - state(j - 1)) * sp(t - times[j], s);
  }
  return v;
};
/** deterministic hash noise 0..1 */
export const rnd = (a: number, b = 0) => {
  const x = Math.sin(a * 127.1 + b * 311.7 + 74.7) * 43758.5453;
  return x - Math.floor(x);
};
export const wave = (x: number, seed = 0) => Math.sin(x + seed * 1.31) * 0.5 + Math.sin(x * 2.17 + seed * 2.07 + 1.3) * 0.3 + Math.sin(x * 4.31 + seed * 3.71 + 2.1) * 0.2;

// ------------------------------------------------------------------ beat clock on the real grid
export const beatTime = (beats: number[], x: number) => {
  const n = beats.length;
  if (x <= 0) return beats[0] + x * (beats[1] - beats[0]);
  if (x >= n - 1) return beats[n - 1] + (x - (n - 1)) * (beats[n - 1] - beats[n - 2]);
  const i = Math.floor(x);
  return beats[i] + (x - i) * (beats[i + 1] - beats[i]);
};
export const beatPos = (beats: number[], t: number) => {
  const n = beats.length;
  if (t <= beats[0]) return (t - beats[0]) / (beats[1] - beats[0]);
  if (t >= beats[n - 1]) return n - 1 + (t - beats[n - 1]) / (beats[n - 1] - beats[n - 2]);
  let lo = 0, hi = n - 1;
  while (hi - lo > 1) {
    const m = (lo + hi) >> 1;
    if (beats[m] <= t) lo = m; else hi = m;
  }
  return lo + (t - beats[lo]) / (beats[lo + 1] - beats[lo]);
};
/** 1 -> 0 envelope after the most recent event in a sorted time list */
export const envAfter = (times: number[], t: number, decay: number) => {
  let lo = 0, hi = times.length - 1, k = -1;
  while (lo <= hi) {
    const m = (lo + hi) >> 1;
    if (times[m] <= t) { k = m; lo = m + 1; } else hi = m - 1;
  }
  if (k < 0) return 0;
  const d = t - times[k];
  return d < decay ? (1 - d / decay) ** 2 : 0;
};
export const unpack = (s: string, f: number) => (s.length ? (s.charCodeAt(Math.max(0, Math.min(s.length - 1, f))) - 48) / 63 : 0);

// ------------------------------------------------------------------ the per-frame scene context
export type Ctx = {
  f: number; t: number; lt: number; dur: number; spb: number;
  /** beats since block start (float), integer beat, phase in beat */
  k: number; i: number; ph: number;
  /** state index, number of states, seconds since this state began, local start time of every state */
  step: number; nSteps: number; stepT: number; steps: number[];
  /** bar index in block, beats into bar */
  bar: number; barK: number;
  kick: number; hit: number; imp: number;
  e: (band: 'rms' | 'low' | 'mid' | 'high' | 'onset') => number;
  spec: (i: number) => number;
  /** spectrum band i at another frame (peak hold, trails) */
  specF: (i: number, frame: number) => number;
  tier: Tier; kind: Kind; rate: number; copy: string[]; seed: number; P: Scheme; F: { d: string; t: string; m: string; x: string }; dk: string; uses: number; bi: number; beats: number[];
  template: Plan['template']; title: string; brand: string; upper: boolean; first: boolean; last: boolean;
  /** local time of beat x (block-relative, may be fractional) */
  at: (x: number) => number;
  /** scene extras (Flayel films) */
  x: X;
};

// ------------------------------------------------------------------ real text measurement (canvas, cached once the font is loaded)
const widthCache = new Map<string, number>();
let c2d: CanvasRenderingContext2D | null = null;
/** width of `text` at 100px in `family` */
export const textW = (text: string, family: string, weight = 400) => {
  const key = `${family}|${weight}|${text}`;
  const hit = widthCache.get(key);
  if (hit !== undefined) return hit;
  if (typeof document === 'undefined') return text.length * 60;
  c2d = c2d ?? document.createElement('canvas').getContext('2d');
  const f = `${weight} 100px '${family}'`;
  c2d!.font = f;
  const w = c2d!.measureText(text).width;
  if (fontReady(family)) widthCache.set(key, w);
  return w;
};
const readyFamilies = new Set<string>();
/** true only once a face of this family is actually loaded (fonts.check() is true for unknown families) */
const fontReady = (family: string) => {
  if (readyFamilies.has(family)) return true;
  let ok = false;
  document.fonts.forEach((ff) => {
    if (ff.family.replace(/["']/g, '') === family && ff.status === 'loaded') ok = true;
  });
  if (ok) readyFamilies.add(family);
  return ok;
};
/** scripts whose letters must not be animated one code point at a time (combining marks, conjuncts) */
export const isIndic = (s: string) => /[ऀ-෿]/.test(s);
/** font size so the longest line of `text` fills `width` */
export const fitF = (text: string, family: string, width: number, max: number, min = 40) => {
  const longest = Math.max(1, ...text.split('|').map((l) => textW(l, family)));
  return Math.max(min, Math.min(max, (width * 100) / longest));
};

/** "*word" marks the accent word; "a|b" is a line break */
export const accent = (s: string) => ({ text: s.replace(/\*/g, ''), acc: s.startsWith('*') });
/** font size that fits `text` (longest line) into `width` px for a face whose average glyph is `aspect` em wide */
export const fit = (text: string, width: number, aspect: number, max: number, min = 40) => {
  const longest = Math.max(1, ...text.split('|').map((l) => l.length));
  return Math.max(min, Math.min(max, width / (longest * aspect)));
};
export const ASPECT: Record<string, number> = {
  anton: 0.43, bebas: 0.38, archivo: 0.62, archivoBlack: 0.68, mont: 0.72, syne: 0.66, unbounded: 0.78, bigshoulders: 0.42, bangers: 0.5,
  teko: 0.42, oswald: 0.48, playfair: 0.55, dmserif: 0.52, fraunces: 0.56, rubikmono: 0.82, khand: 0.5, tiro: 0.55, marker: 0.62,
  cinzel: 0.7, instrument: 0.45, michroma: 0.85, rajdhani: 0.5, space: 0.6, mono: 0.6, inter: 0.58, tight: 0.56,
};
