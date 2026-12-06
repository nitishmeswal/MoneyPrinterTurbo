/* Shared toolkit for the worlds: measured text, per-frame canvas, noise, colour, copy parsing. */
import React, { useLayoutEffect, useRef } from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { createNoise2D, createNoise3D } from 'simplex-noise';
import { Ctx, H, W, clamp01, isIndic, rnd, textW } from './core';
import GEO_JSON from './propgeo.json';

export { AbsoluteFill, Img, staticFile };
export type M = React.FC<{ c: Ctx }>;

// ------------------------------------------------------------------ noise (seeded, deterministic across render tabs)
const alea = (seed: number) => {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};
export const N2 = createNoise2D(alea(11));
export const N3 = createNoise3D(alea(23));

// ------------------------------------------------------------------ copy
/** "*word" = accent, "a|b" = line break; returns clean text + accent flag */
export const cp = (s: string | undefined) => {
  const v = s ?? '';
  return { s: v.replace(/\*/g, ''), acc: v.includes('*'), lines: v.replace(/\*/g, '').split('|') };
};
export const at = <T,>(a: T[], i: number): T => a[((i % a.length) + a.length) % a.length];
export const word = (c: Ctx, k = 0) => cp(at(c.copy.length ? c.copy : [c.title], c.step + k));
export const up = (c: Ctx, s: string) => (c.upper && !isIndic(s) ? s.toUpperCase() : s);

// ------------------------------------------------------------------ measured text
/** font size so the longest line of text fills `width` */
export const fitW = (text: string, fam: string, width: number, max: number, min = 18, weight = 400) => {
  const longest = Math.max(1, ...text.split('|').map((l) => textW(l, fam, weight)));
  return Math.max(min, Math.min(max, (width * 100) / longest));
};
export const Txt: React.FC<{
  s: string; fam: string; width: number; max: number; color: string; weight?: number; lh?: number; ls?: number;
  style?: React.CSSProperties; align?: 'center' | 'left' | 'right'; min?: number;
}> = ({ s, fam, width, max, color, weight = 400, lh = 0.92, ls = 0, style, align = 'center', min }) => {
  const fs = fitW(s, fam, width * (1 - Math.max(0, ls) * 0.6), max, min, weight);
  return (
    <div style={{ fontFamily: fam, fontWeight: weight, fontSize: fs, lineHeight: lh, color, textAlign: align, letterSpacing: `${ls}em`, whiteSpace: 'pre', ...style }}>
      {s.split('|').join('\n')}
    </div>
  );
};

// ------------------------------------------------------------------ canvas drawn every frame
export const Cv: React.FC<{ draw: (g: CanvasRenderingContext2D, w: number, h: number) => void; scale?: number; style?: React.CSSProperties }> = ({ draw, scale = 1, style }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const w = Math.round(W * scale), h = Math.round(H * scale);
  useLayoutEffect(() => {
    const g = ref.current?.getContext('2d');
    if (!g) return;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, w, h);
    g.scale(scale, scale);
    draw(g, W, H);
  });
  return <canvas ref={ref} width={w} height={h} style={{ position: 'absolute', left: 0, top: 0, width: W, height: H, ...style }} />;
};

// ------------------------------------------------------------------ colour
export const hex = (h: string) => {
  const m = h.match(/rgba?\(([^)]+)\)/);
  if (m) return m[1].split(',').slice(0, 3).map((x) => parseFloat(x));
  const v = h.replace('#', '');
  return [parseInt(v.slice(0, 2), 16), parseInt(v.slice(2, 4), 16), parseInt(v.slice(4, 6), 16)];
};
export const rgba = (h: string, a: number) => {
  const [r, g, b] = hex(h);
  return `rgba(${r},${g},${b},${clamp01(a)})`;
};
export const lerpC = (a: string, b: string, p: number) => {
  const x = hex(a), y = hex(b);
  return `rgb(${x.map((v, i) => Math.round(v + (y[i] - v) * clamp01(p))).join(',')})`;
};

// ------------------------------------------------------------------ misc
export const img = (n: string) => staticFile(`img/${n}.jpg`);
/** Flayel films: real props generated on the GPU (beat-films-flayel/props.py): cut-outs .png, textures .jpg */
export const prop = (n: string) => staticFile(`flayel/props/${n}`);
/** Flayel films: an image under public/flayel (real screenshots, crops, b-roll stills) */
export const fimg = (p: string) => staticFile(`flayel/${p}`);
/** measured dial/screen geometry of the generated props (measure_props.py), fractions of each cut-out */
export const GEO = GEO_JSON as Record<'clock' | 'stopwatch' | 'speedo' | 'phone' | 'crt', { w: number; h: number; cx: number; cy: number; r: number; box: number[] }>;
/** a generated dial/screen prop placed so its measured centre sits at (cx, cy); returns the screen box in frame px */
export const geoBox = (name: keyof typeof GEO, size: number, cx: number, cy: number) => {
  const g = GEO[name];
  const h = (size * g.h) / g.w, left = cx - g.cx * size, top = cy - g.cy * h;
  return { left, top, w: size, h, box: { x: left + g.box[0] * size, y: top + g.box[1] * h, w: (g.box[2] - g.box[0]) * size, h: (g.box[3] - g.box[1]) * h }, r: g.r * size };
};
export const RealDial: React.FC<{ name: keyof typeof GEO; size: number; cx: number; cy: number; style?: React.CSSProperties }> = ({ name, size, cx, cy, style }) => {
  const b = geoBox(name, size, cx, cy);
  return <Img src={prop(`${name}.png`)} style={{ position: 'absolute', left: b.left, top: b.top, width: b.w, height: b.h, filter: 'drop-shadow(0 30px 40px rgba(0,0,0,0.6))', ...style }} />;
};
export const range = (n: number) => Array.from({ length: n }, (_, i) => i);
export const r2 = (a: number, b: number) => rnd(a, b);
export const deg = (r: number) => (r * 180) / Math.PI;
/** smooth beat bump: 1 at the beat, decays over `w` beats */
export const bump = (ph: number, w = 0.35) => (ph < w ? (1 - ph / w) ** 2 : 0);
export const full: React.CSSProperties = { position: 'absolute', left: 0, top: 0, width: W, height: H };
// explicit sides (not `inset`) so a caller's `top: 1300` overrides in place when merged into AbsoluteFill's defaults
export const center: React.CSSProperties = { position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column' };
/** flex-centering only (for boxes that size/position themselves) */
export const flexC: React.CSSProperties = { display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column' };
/** jittered polyline path string (hand-drawn boil) */
export const boil = (pts: [number, number][], amp: number, seed: number) =>
  pts.map(([x, y], i) => `${i ? 'L' : 'M'}${(x + (rnd(seed, i * 2) - 0.5) * amp).toFixed(1)},${(y + (rnd(seed, i * 2 + 1) - 0.5) * amp).toFixed(1)}`).join(' ');
export { W, H, clamp01, rnd, isIndic };
