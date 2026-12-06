/* Field + graphic scenes: the picture is a continuous field and every step springs it to a new state.
 *  morph     radial shape-shifter (circle, polygon, star, flower, gear, blob, burst...), ghost outline per step
 *  ripple    dot field: every step emits a shockwave from a choreographed origin; waves superpose
 *  halftone  fixed dots, radius = coverage of an SDF shape; new shape per step ripples out from the centre
 *  tunnel    rings spawn on every step and fly at the camera; shape changes per bar
 *  spectrum  radial visualiser driven by the song's real 12-band spectrum; ring rotates per step
 *  eq        LED column meter (real spectrum, peak hold) under a title that changes per step
 *  tiles     66 tiles flip in a pattern per step (checker, columns, ring, diagonal...) as a ripple
 *  split     the frame divides 1 -> 2 -> 4 -> 8 panels on successive steps (spring), inverted panels
 *  orbit     planets jump along their orbits per step and line up on the bar
 *  strings   plucked strings: pulled before the beat, released on it, real modal ring-out
 *  comic     panels slam onto the page one per step: halftone, speed lines, burst + action word
 *  tape      caution tapes sweep across one per step, landing on the beat
 *  montage   photo per step, zoom punch, duotone in the film's accent, a word per cut
 */
import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { BOUNCE, Ctx, EIO, EXPO, H, INX, JELLY, SLAM, SNAPPY, SOFT, W, accent, clamp01, fit, mix, morph, morphNum, prog, ring, rnd, sp, wave } from '../core';
import { Hud, Lines, Reveal, SceneFC, asp, fitD, pick, tf, up } from './ui';

type V2 = [number, number];
const closedPath = (p: V2[]) => {
  const n = p.length;
  let d = `M${p[0][0].toFixed(1)} ${p[0][1].toFixed(1)}`;
  for (let i = 0; i < n; i++) {
    const p0 = p[(i - 1 + n) % n], p1 = p[i], p2 = p[(i + 1) % n], p3 = p[(i + 2) % n];
    d += `C${(p1[0] + (p2[0] - p0[0]) / 6).toFixed(1)} ${(p1[1] + (p2[1] - p0[1]) / 6).toFixed(1)} ${(p2[0] - (p3[0] - p1[0]) / 6).toFixed(1)} ${(p2[1] - (p3[1] - p1[1]) / 6).toFixed(1)} ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
  }
  return d + 'Z';
};
const polar = (r: number[], cx: number, cy: number, rot = 0): V2[] => r.map((v, i) => {
  const a = (i / r.length) * Math.PI * 2 + rot;
  return [cx + Math.cos(a) * v, cy + Math.sin(a) * v];
});
const invert = (c: Ctx, on: boolean) => (on ? { bg: c.P.ink, ink: c.P.bg } : { bg: c.P.bg, ink: c.P.ink });

// ------------------------------------------------------------------ morph
const NR = 150;
const poly = (n: number) => (a: number) => { const s = (2 * Math.PI) / n; const x = ((a % s) + s) % s - s / 2; return Math.cos(Math.PI / n) / Math.cos(x); };
const SHAPES: { name: string; f: (a: number, seed: number) => number }[] = [
  { name: 'CIRCLE', f: () => 1 },
  { name: 'TRIANGLE', f: poly(3) },
  { name: 'SQUARE', f: (a) => poly(4)(a + Math.PI / 4) },
  { name: 'STAR', f: (a) => 0.55 + 0.45 * Math.pow(Math.abs(Math.cos(2.5 * a)), 2.5) },
  { name: 'FLOWER', f: (a) => 0.78 + 0.22 * Math.cos(6 * a) },
  { name: 'GEAR', f: (a) => 0.84 + 0.16 * Math.tanh(5 * Math.cos(12 * a)) },
  { name: 'HEXAGON', f: poly(6) },
  { name: 'BLOB', f: (a, s) => 0.82 + 0.18 * wave(a * 2, s) },
  { name: 'BURST', f: (a) => 0.62 + 0.38 * Math.pow(Math.abs(Math.cos(8 * a)), 6) },
  { name: 'TREFOIL', f: (a) => 0.7 + 0.3 * Math.abs(Math.cos(1.5 * a)) },
  { name: 'DIAMOND', f: (a) => poly(4)(a) },
  { name: 'PILL', f: (a) => 1 / Math.pow(Math.pow(Math.abs(Math.cos(a)) / 1, 6) + Math.pow(Math.abs(Math.sin(a)) / 0.5, 6), 1 / 6) * 0.55 },
];
const shapeR = (k: number, seed: number) => {
  const s = SHAPES[(k * 5 + seed) % SHAPES.length];
  const r = Array.from({ length: NR }, (_, i) => s.f((i / NR) * Math.PI * 2, k + seed));
  const m = Math.max(...r);
  return r.map((v) => v / m);
};
export const Morph: SceneFC = ({ c }) => {
  const R = 360;
  const cx = 540, cy = 860;
  const r = morph(c.lt, c.steps, (k) => shapeR(k, c.seed), BOUNCE);
  const rot = (morphNum(c.lt, c.steps, (k) => k * 45, BOUNCE) * Math.PI) / 180;
  const throb = 1 + 0.07 * c.kick * tf(c);
  const inv = invert(c, c.bar % 2 === 1);
  const ghostP = prog(c.stepT, 0, 0.6, EXPO);
  const prev = c.step > 0 ? shapeR(c.step - 1, c.seed) : null;
  const name = SHAPES[(c.step * 5 + c.seed) % SHAPES.length].name;
  const word = up(c, accent(pick(c, c.bar)).text);
  const barT = c.at(c.bar * 4);
  return (
    <AbsoluteFill style={{ background: inv.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {prev && ghostP < 1 ? <path d={closedPath(polar(prev.map((v) => v * R * (1 + ghostP * 0.7)), cx, cy, rot - Math.PI / 4))} fill="none" stroke={inv.ink} strokeWidth={4} opacity={0.5 * (1 - ghostP)} /> : null}
        <path d={closedPath(polar(r.map((v) => v * R * throb), cx, cy, rot))} fill={c.P.acc} />
        <path d={closedPath(polar(r.map((v) => v * R * 0.62 * (1 + 0.04 * c.kick)), cx, cy, -rot * 0.7))} fill="none" stroke={inv.bg} strokeWidth={6} opacity={0.6} />
      </svg>
      <div style={{ position: 'absolute', left: 72, top: 1340, right: 72 }}>
        <Reveal key={c.bar} lt={c.lt} at={barT} text={word} style={{ fontFamily: c.F.d, fontSize: fitD(c, word, 936, 200), color: inv.ink, lineHeight: 1 }} />
        <div style={{ fontFamily: c.F.m, fontSize: 28, letterSpacing: 6, color: inv.ink, opacity: 0.6, marginTop: 20 }}>{String(c.step + 1).padStart(2, '0')} / {name}</div>
      </div>
      <Hud c={c} color={inv.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ ripple
const ORIGINS: V2[] = [[540, 900], [90, 260], [990, 1640], [990, 260], [90, 1640], [540, 200], [540, 1700], [80, 900], [1000, 900]];
export const Ripple: SceneFC = ({ c }) => {
  const cols = 15, rows = 27, gx = 72, gy = 71;
  const waves = c.steps.map((ts, s) => ({ ts, o: c.tier >= 3 && s % 2 ? ORIGINS[0] : ORIGINS[(s + c.seed) % ORIGINS.length] })).filter((w) => w.ts <= c.lt && c.lt - w.ts < 2.4);
  const word = up(c, accent(pick(c, c.bar)).text);
  let centerD = 0;
  const dots: React.ReactNode[] = [];
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
    const px = 36 + x * gx, py = 30 + y * gy;
    let D = 0, dx = 0, dy = 0;
    for (const w of waves) {
      const ddx = px - w.o[0], ddy = py - w.o[1];
      const d = Math.hypot(ddx, ddy) + 1e-3;
      const r = (c.lt - w.ts) * 1150;
      const g = Math.exp(-(((d - r) / 120) ** 2)) * Math.exp(-1.1 * (c.lt - w.ts));
      D += g;
      dx += (ddx / d) * g; dy += (ddy / d) * g;
    }
    if (x === 7 && y === 13) centerD = D;
    const k = clamp01(D);
    dots.push(<circle key={`${x}-${y}`} cx={px + dx * 30} cy={py + dy * 30} r={5 + 15 * k} fill={k > 0.25 ? c.P.acc : c.P.ink} opacity={0.35 + 0.65 * k} />);
  }
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>{dots}</svg>
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ fontFamily: c.F.d, fontSize: fitD(c, word, 940, 300), color: c.P.ink, lineHeight: 0.9, textAlign: 'center', transform: `scale(${1 + 0.12 * clamp01(centerD)})`, textShadow: `0 0 0 ${c.P.bg}`, background: c.P.bg, padding: '10px 30px' }}><Lines s={word} /></div>
      </AbsoluteFill>
      <Hud c={c} color={c.P.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ halftone
type SDF = (x: number, y: number) => number;
const SDFS: SDF[] = [
  (x, y) => Math.hypot(x, y) - 0.8,
  (x, y) => Math.max(Math.abs(x), Math.abs(y)) - 0.68,
  (x, y) => Math.max(Math.abs(x) * 0.866 + y * 0.5, -y) - 0.45,
  (x, y) => { const yy = -y + 0.25; const a = Math.atan2(x, yy); const r = Math.hypot(x, yy); return r - 0.62 * (1 - 0.35 * Math.pow(Math.abs(Math.sin(a)), 0.9)) - 0.0 + (yy < 0 ? -yy * 0.5 : 0); },
  (x, y) => { const a = Math.atan2(y, x); const r = Math.hypot(x, y); return r - (0.48 + 0.34 * Math.pow(Math.abs(Math.cos(2.5 * a)), 3)); },
  (x, y) => Math.min(Math.max(Math.abs(x) - 0.75, Math.abs(y) - 0.22), Math.max(Math.abs(x) - 0.22, Math.abs(y) - 0.75)),
  (x, y) => Math.abs(Math.hypot(x, y) - 0.6) - 0.17,
  (x, y) => Math.abs(x) + Math.abs(y) - 0.85,
  (x, y) => Math.max(Math.hypot(x, y) - 0.8, -(Math.hypot(x - 0.35, y + 0.15) - 0.62)),
  (x, y) => Math.min(Math.max(Math.abs(x) - 0.2, Math.abs(y + 0.15) - 0.6), Math.max(Math.abs(x) + y * 1.0 - 0.75, -y - 0.05 + 0.0) ),
];
export const Halftone: SceneFC = ({ c }) => {
  const cols = 20, rows = 36, g = 54;
  const pts: V2[] = [];
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) pts.push([27 + x * g, 6 + y * g]);
  const unit = 480, cx = 540, cy = 860;
  const state = (k: number) => {
    const f = SDFS[(k * 3 + c.seed) % SDFS.length];
    return pts.map(([px, py]) => clamp01(0.5 - f((px - cx) / unit, (py - cy) / unit) * 7));
  };
  const reverse = c.tier >= 3;
  const cov = morph(c.lt, c.steps, state, SNAPPY, (i) => {
    const d = Math.hypot(pts[i][0] - cx, pts[i][1] - cy);
    return (reverse ? 1200 - d : d) * 0.00045;
  });
  const inv = invert(c, reverse && c.bar % 2 === 1);
  const word = up(c, accent(pick(c, c.step)).text);
  return (
    <AbsoluteFill style={{ background: inv.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {pts.map(([x, y], i) => (cov[i] > 0.03 ? <circle key={i} cx={x} cy={y} r={Math.min(30, 26 * cov[i] * (1 + 0.1 * c.kick))} fill={c.P.acc} /> : <circle key={i} cx={x} cy={y} r={2.5} fill={inv.ink} opacity={0.25} />))}
      </svg>
      <div style={{ position: 'absolute', left: 72, right: 72, top: 1480, fontFamily: c.F.d, fontSize: fitD(c, word, 936, 170), color: inv.ink, lineHeight: 1, background: inv.bg, padding: '8px 0' }}><Lines s={word} /></div>
      <Hud c={c} color={inv.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ tunnel
export const Tunnel: SceneFC = ({ c }) => {
  const life = 6;
  const rings = c.steps.map((ts, s) => ({ ts, s })).filter((r) => c.lt >= r.ts - 0.001 && c.lt - r.ts < life * c.spb);
  const pre = Array.from({ length: 6 }, (_, j) => ({ ts: -(j + 1) * c.spb * c.rate, s: -(j + 1) }));
  const all = [...pre.filter((r) => c.lt - r.ts < life * c.spb), ...rings];
  const word = up(c, accent(pick(c, c.bar)).text);
  const shape = c.bar % 3;
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {all.map(({ ts, s }) => {
          const age = (c.lt - ts) / c.spb;
          const z = Math.max(0.12, life - age);
          const sc = 1 / z;
          const R = 330 * sc * (1 + 0.05 * c.kick);
          if (R > 2600) return null;
          const col = ((s % 2) + 2) % 2 ? c.P.acc : c.P.ink;
          const sw = Math.max(1, 26 * sc);
          const rot = s * 12 + c.lt * 8;
          const op = clamp01(age * 2) * clamp01((2600 - R) / 600);
          if (shape === 0) return <circle key={s} cx={540} cy={900} r={R} fill="none" stroke={col} strokeWidth={sw} opacity={op} />;
          const n = shape === 1 ? 4 : 6;
          const pts = Array.from({ length: n }, (_, j) => { const a = (j / n) * Math.PI * 2 + (rot * Math.PI) / 180; return `${540 + Math.cos(a) * R},${900 + Math.sin(a) * R}`; }).join(' ');
          return <polygon key={s} points={pts} fill="none" stroke={col} strokeWidth={sw} strokeLinejoin="round" opacity={op} />;
        })}
      </svg>
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', marginTop: -120 }}>
        <div style={{ fontFamily: c.F.d, fontSize: fitD(c, word, 760, 220), color: c.P.ink, transform: `scale(${1 + 0.1 * c.kick})`, textAlign: 'center', lineHeight: 0.9 }}><Lines s={word} /></div>
      </AbsoluteFill>
      <Hud c={c} color={c.P.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ spectrum
const specAt = (c: Ctx, u: number) => {
  const x = clamp01(u) * 11;
  const i = Math.floor(x);
  return mix(c.spec(i), c.spec(Math.min(11, i + 1)), x - i);
};
export const Spectrum: SceneFC = ({ c }) => {
  const N = 96;
  const r0 = 280 + 26 * c.kick;
  const rot = morphNum(c.lt, c.steps, (s) => s * 30, BOUNCE);
  const style = c.bar % 3;
  const word = up(c, accent(pick(c, c.bar)).text);
  const gain = 0.6 + 0.4 * tf(c);
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <circle cx={540} cy={900} r={720} fill="none" stroke={c.P.ink} strokeOpacity={0.08 + 0.2 * c.e('onset')} strokeWidth={3} />
        <circle cx={540} cy={900} r={600} fill="none" stroke={c.P.ink} strokeOpacity={0.06} strokeWidth={2} />
        <g transform={`rotate(${rot} 540 900)`}>
          {Array.from({ length: N }, (_, j) => {
            const u = Math.abs((j / N) * 2 - 1);
            const v = specAt(c, u);
            const len = 20 + v * 300 * gain;
            const a = (j / N) * Math.PI * 2 - Math.PI / 2;
            const x1 = 540 + Math.cos(a) * r0, y1 = 900 + Math.sin(a) * r0;
            const x2 = 540 + Math.cos(a) * (r0 + len), y2 = 900 + Math.sin(a) * (r0 + len);
            const col = v > 0.78 ? c.P.acc : c.P.ink;
            if (style === 1) return <circle key={j} cx={x2} cy={y2} r={6 + v * 10} fill={col} />;
            return <line key={j} x1={x1} y1={y1} x2={x2} y2={y2} stroke={col} strokeWidth={style === 2 ? 16 : 9} strokeLinecap={style === 2 ? 'butt' : 'round'} />;
          })}
        </g>
        <circle cx={540} cy={900} r={r0 - 30} fill={c.P.acc} />
      </svg>
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', marginTop: -120 }}>
        <div style={{ fontFamily: c.F.d, fontSize: fitD(c, word, 430, 150), color: c.P.bg, textAlign: 'center', lineHeight: 0.9 }}><Lines s={word} /></div>
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1500, textAlign: 'center', fontFamily: c.F.m, fontSize: 30, letterSpacing: 8, color: c.P.ink, opacity: 0.7 }}>{up(c, c.title)}</div>
      <Hud c={c} color={c.P.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ eq
export const Eq: SceneFC = ({ c }) => {
  const cols = 12, leds = 20, cw = 70, gap = 14, lh = 30, lg = 8;
  const x0 = (W - (cols * (cw + gap) - gap)) / 2;
  const word = up(c, accent(pick(c, c.step)).text);
  const filled = c.step % 2 === 0;
  const p = sp(c.stepT, SLAM);
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <div style={{ position: 'absolute', left: 60, right: 60, top: 260, height: 520, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ fontFamily: c.F.d, fontSize: fitD(c, word, 960, 330), lineHeight: 0.88, textAlign: 'center', color: filled ? c.P.ink : 'transparent', WebkitTextStroke: filled ? undefined : `4px ${c.P.ink}`, transform: `scale(${mix(1.3, 1, p)})` }}><Lines s={word} /></div>
      </div>
      {Array.from({ length: cols }, (_, j) => {
        const v = c.spec(j);
        let peak = v;
        for (let k = 1; k <= 14; k++) peak = Math.max(peak, c.specF(j, c.f - k) - k * 0.012);
        const lit = Math.round(v * leds);
        const pk = Math.min(leds - 1, Math.round(peak * leds));
        return Array.from({ length: leds }, (_, k) => {
          const on = k < lit;
          const top = k >= leds - 4;
          return <div key={`${j}-${k}`} style={{ position: 'absolute', left: x0 + j * (cw + gap), top: 1640 - k * (lh + lg), width: cw, height: lh, borderRadius: 6, background: on || k === pk ? (top ? c.P.acc : c.P.ink) : c.P.ink, opacity: on ? 1 : k === pk ? 0.8 : 0.07 }} />;
        });
      })}
      <Hud c={c} color={c.P.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ tiles
const PATTERNS: ((x: number, y: number, s: number) => boolean)[] = [
  (x, y, s) => (x + y + s) % 2 === 0,
  (x, _y, s) => (x + s) % 2 === 0,
  (x, y, s) => (Math.round(Math.hypot(x - 2.5, y - 5)) + s) % 3 === 0,
  (x, y, s) => (x + y + s) % 3 === 0,
  (_x, y, s) => (y + s) % 2 === 0,
  (x, y, s) => rnd(x * 13 + y, s) > 0.5,
  (x, y, s) => Math.abs(x - 2.5) < 1 + (s % 3) || Math.abs(y - 5) < 1 + (s % 2),
];
export const Tiles: SceneFC = ({ c }) => {
  const cols = 6, rows = 11, sz = 180;
  const state = (x: number, y: number, s: number) => (s < 0 ? false : PATTERNS[(s + c.seed) % PATTERNS.length](x, y, s));
  const word = up(c, accent(pick(c, c.bar)).text);
  const tiles: React.ReactNode[] = [];
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
    const delay = Math.hypot(x - 2.5, y - 5) * 0.022;
    let flips = 0;
    for (let s = 0; s <= c.step; s++) if (state(x, y, s) !== state(x, y, s - 1)) flips += clamp01(sp(c.lt - c.steps[s] - delay, SNAPPY));
    const ang = flips * 180;
    const showOn = Math.floor(((ang % 360) + 90) / 180) % 2 === 1;
    tiles.push(
      <div key={`${x}-${y}`} style={{ position: 'absolute', left: x * sz, top: y * sz - 30, width: sz, height: sz, padding: 5, boxSizing: 'border-box', transform: `rotateY(${ang}deg)` }}>
        <div style={{ width: '100%', height: '100%', borderRadius: 18, background: showOn ? c.P.acc : c.P.sub }} />
      </div>,
    );
  }
  return (
    <AbsoluteFill style={{ background: c.P.bg, perspective: 1800 }}>
      {tiles}
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ fontFamily: c.F.d, fontSize: fitD(c, word, 900, 300), color: c.P.ink, WebkitTextStroke: `16px ${c.P.bg}`, paintOrder: 'stroke fill', textAlign: 'center', lineHeight: 0.88, transform: `scale(${1 + 0.05 * c.kick})` }}><Lines s={word} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ split
type Rect = { x: number; y: number; w: number; h: number };
const splitRects = (L: number): Rect[] => {
  let rects: Rect[] = [{ x: 0, y: 0, w: W, h: H }];
  for (let l = 0; l < L; l++) {
    rects = rects.flatMap((r) => (l % 2 === 0 ? [{ ...r, h: r.h / 2 }, { ...r, y: r.y + r.h / 2, h: r.h / 2 }] : [{ ...r, w: r.w / 2 }, { ...r, x: r.x + r.w / 2, w: r.w / 2 }]));
  }
  return rects;
};
export const Split: SceneFC = ({ c }) => {
  const L = c.step % 4;
  const rects = splitRects(L);
  const parents = L > 0 ? splitRects(L - 1) : rects;
  const p = c.step % 4 === 0 ? 1 : sp(c.stepT, BOUNCE);
  const gap = 14 * Math.min(1, L);
  const word = up(c, accent(pick(c, Math.floor(c.step / 4))).text);
  const size = fitD(c, word, 960, 420);
  return (
    <AbsoluteFill style={{ background: c.P.ink }}>
      {rects.map((r, i) => {
        const q = L > 0 ? parents[i >> 1] : r;
        const x = mix(q.x, r.x, p), y = mix(q.y, r.y, p), w = mix(q.w, r.w, p), h = mix(q.h, r.h, p);
        const inv = (i + c.step) % 2 === 1;
        const bg = inv ? c.P.acc : c.P.bg;
        const fg = inv ? c.P.bg : c.P.ink;
        // each panel carries its own copy of the word, fitted to the panel (a Warhol grid, always readable)
        const own = Math.min(size, fitD(c, word, Math.max(60, w - gap - 40), 420, 20), (h - gap) * 0.62);
        const pop = L > 0 ? mix(0.6, 1, Math.min(1, p)) : 1;
        return (
          <div key={i} style={{ position: 'absolute', left: x + gap / 2, top: y + gap / 2, width: Math.max(0, w - gap), height: Math.max(0, h - gap), overflow: 'hidden', background: bg, borderRadius: 10 * Math.min(1, L), display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div style={{ fontFamily: c.F.d, fontSize: own, color: fg, lineHeight: 0.88, textAlign: 'center', transform: `scale(${pop * (1 + 0.04 * c.kick)})`, whiteSpace: 'nowrap' }}><Lines s={word} /></div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ orbit
export const Orbit: SceneFC = ({ c }) => {
  const radii = [170, 270, 370, 470];
  const align = (s: number) => s % Math.max(1, Math.round(4 / c.rate)) === Math.max(1, Math.round(4 / c.rate)) - 1;
  const ang = radii.map((_, j) => morphNum(c.lt, c.steps, (s) => (align(s) ? s * 90 + 90 : s * (40 + j * 35) + j * 70), BOUNCE));
  const aligned = align(c.step) && c.stepT < 0.6;
  const word = up(c, accent(pick(c, c.bar)).text);
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {radii.map((r, j) => <circle key={j} cx={540} cy={860} r={r} fill="none" stroke={c.P.ink} strokeOpacity={0.18} strokeWidth={2} />)}
        {aligned ? <line x1={540} y1={860} x2={540 + Math.cos((ang[3] * Math.PI) / 180) * 560} y2={860 + Math.sin((ang[3] * Math.PI) / 180) * 560} stroke={c.P.acc} strokeWidth={4} opacity={1 - c.stepT / 0.6} /> : null}
        {radii.map((r, j) => {
          const a = (ang[j] * Math.PI) / 180;
          const trail = Array.from({ length: 8 }, (_, k) => {
            const b = a - (k + 1) * 0.06;
            return <circle key={k} cx={540 + Math.cos(b) * r} cy={860 + Math.sin(b) * r} r={(22 - j * 2) * (1 - k / 9)} fill={j % 2 ? c.P.acc : c.P.ink} opacity={0.18 * (1 - k / 8)} />;
          });
          return (
            <g key={j}>
              {trail}
              <circle cx={540 + Math.cos(a) * r} cy={860 + Math.sin(a) * r} r={26 - j * 2} fill={j % 2 ? c.P.acc : c.P.ink} />
            </g>
          );
        })}
        <circle cx={540} cy={860} r={80 * (1 + 0.1 * c.kick)} fill={c.P.acc} />
      </svg>
      <div style={{ position: 'absolute', left: 72, right: 72, top: 1440, textAlign: 'center', display: 'flex', justifyContent: 'center' }}>
        <Reveal key={c.bar} lt={c.lt} at={c.at(c.bar * 4)} text={word} style={{ fontFamily: c.F.d, fontSize: fitD(c, word, 936, 170), color: c.P.ink, justifyContent: 'center' }} />
      </div>
      <Hud c={c} color={c.P.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ strings
export const Strings: SceneFC = ({ c }) => {
  const n = 7, y0 = 300, y1 = 1600, len = y1 - y0;
  const xs = Array.from({ length: n }, (_, j) => 160 + j * 126.7);
  const order = (s: number) => (c.tier >= 2 ? [(s * 3) % n, (s * 3 + 3) % n] : [(s * 3) % n]);
  const pre = Math.min(0.22, c.spb * c.rate * 0.4);
  const word = up(c, accent(pick(c, c.bar)).text);
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {xs.map((x, j) => {
          const u0 = 0.3 + 0.4 * rnd(j, c.seed);
          let amp = 0;
          const pts: string[] = [];
          for (let k = 0; k <= 40; k++) {
            const u = k / 40;
            let d = 0;
            for (let s = 0; s < c.nSteps; s++) {
              if (!order(s).includes(j)) continue;
              const ts = c.steps[s];
              if (c.lt < ts - pre) continue;
              if (c.lt < ts) {
                const pull = (c.lt - (ts - pre)) / pre;
                d += 70 * pull * (u < u0 ? u / u0 : (1 - u) / (1 - u0));
                amp = Math.max(amp, pull);
                continue;
              }
              const tau = c.lt - ts;
              if (tau > 2.5) continue;
              let m = 0;
              for (let q = 1; q <= 4; q++) m += (Math.sin(q * Math.PI * u0) / (q * q)) * Math.sin(q * Math.PI * u) * Math.cos(2 * Math.PI * 2.6 * q * tau);
              const e = Math.exp(-2.2 * tau);
              d += 120 * m * e;
              amp = Math.max(amp, e);
            }
            pts.push(`${(x + d).toFixed(1)},${(y0 + u * len).toFixed(1)}`);
          }
          return <polyline key={j} points={pts.join(' ')} fill="none" stroke={amp > 0.25 ? c.P.acc : c.P.ink} strokeWidth={amp > 0.25 ? 7 : 4} opacity={0.5 + 0.5 * amp} strokeLinecap="round" />;
        })}
        <line x1={100} y1={y0} x2={980} y2={y0} stroke={c.P.ink} strokeWidth={10} opacity={0.5} />
        <line x1={100} y1={y1} x2={980} y2={y1} stroke={c.P.ink} strokeWidth={10} opacity={0.5} />
      </svg>
      <div style={{ position: 'absolute', left: 72, right: 72, top: 1660, textAlign: 'center', display: 'flex', justifyContent: 'center' }}>
        <Reveal key={c.bar} lt={c.lt} at={c.at(c.bar * 4)} text={word} style={{ fontFamily: c.F.d, fontSize: fitD(c, word, 936, 90), color: c.P.ink, justifyContent: 'center' }} />
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ comic
const PANELS: Rect[] = [
  { x: 40, y: 260, w: 1000, h: 420 }, { x: 40, y: 700, w: 490, h: 520 }, { x: 550, y: 700, w: 490, h: 520 },
  { x: 40, y: 1240, w: 640, h: 420 }, { x: 700, y: 1240, w: 340, h: 420 },
];
export const Comic: SceneFC = ({ c }) => {
  const per = PANELS.length;
  const page = Math.floor(c.step / per);
  const first = page * per;
  const bgs = [c.P.acc, c.P.sub, c.P.bg, c.P.acc, c.P.ink];
  return (
    <AbsoluteFill style={{ background: c.P.bg === '#000' ? '#111' : c.P.bg }}>
      {Array.from({ length: c.step - first + 1 }, (_, j) => {
        const s = first + j;
        const r = PANELS[j];
        const p = c.first && s === 0 ? 1 : sp(c.lt - c.steps[s], SLAM);
        const bg = bgs[(j + page) % bgs.length];
        const dot = bg === c.P.ink ? c.P.bg : c.P.ink;
        const word = up(c, accent(pick(c, s)).text).replace(/\|/g, ' ');
        const spikes = 14;
        const cx = r.w / 2, cy = r.h / 2;
        const R = Math.min(r.w, r.h) * 0.46;
        const burst = Array.from({ length: spikes * 2 }, (_, k) => {
          const a = (k / (spikes * 2)) * Math.PI * 2;
          const rr = k % 2 ? R * 0.62 : R * (0.95 + rnd(k, s) * 0.2);
          return `${cx + Math.cos(a) * rr},${cy + Math.sin(a) * rr}`;
        }).join(' ');
        return (
          <div key={s} style={{ position: 'absolute', left: r.x, top: r.y, width: r.w, height: r.h, border: `10px solid #111`, boxSizing: 'border-box', overflow: 'hidden', background: bg, transform: `scale(${mix(1.35, 1, p)}) rotate(${(1 - p) * (j % 2 ? 4 : -4)}deg)`, opacity: clamp01(p * 3) }}>
            <div style={{ position: 'absolute', inset: 0, backgroundImage: `radial-gradient(circle, ${dot} 28%, transparent 30%)`, backgroundSize: '26px 26px', opacity: 0.28 }} />
            <div style={{ position: 'absolute', inset: -200, background: `repeating-conic-gradient(from ${s * 13}deg at 50% 50%, ${dot}22 0deg 4deg, transparent 4deg 12deg)` }} />
            <svg width={r.w} height={r.h} style={{ position: 'absolute', left: 0, top: 0 }}>
              <polygon points={burst} fill={c.P.bg === bg ? c.P.acc : '#fff'} stroke="#111" strokeWidth={8} strokeLinejoin="round" transform={`rotate(${(rnd(s, 2) - 0.5) * 20} ${cx} ${cy})`} />
            </svg>
            <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div style={{ fontFamily: c.F.d, fontSize: fitD(c, word, R * 1.5, R * 0.62, 30), color: '#111', transform: `rotate(${(rnd(s, 5) - 0.5) * 14}deg)`, textShadow: `4px 4px 0 ${c.P.acc === bg ? '#fff' : c.P.acc}`, textAlign: 'center' }}>{word}</div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ tape
const TAPE_A = [-18, 12, -6, 24, -28, 8];
const TAPE_Y = [520, 860, 1160, 700, 1360, 980];
export const Tape: SceneFC = ({ c }) => {
  const per = 6;
  const first = Math.floor(c.step / per) * per;
  const tapeText = up(c, accent(pick(c, 0)).text).replace(/\|/g, ' ');
  const back = up(c, accent(pick(c, 1 + c.bar)).text);
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ fontFamily: c.F.d, fontSize: fitD(c, back, 980, 360), color: 'transparent', WebkitTextStroke: `4px ${c.P.ink}`, opacity: 0.5, textAlign: 'center', lineHeight: 0.9 }}><Lines s={back} /></div>
      </AbsoluteFill>
      {Array.from({ length: c.step - first + 1 }, (_, j) => {
        const s = first + j;
        const at = c.steps[s];
        const p = c.first && s === 0 ? 1 : prog(c.lt, at - 0.2, at, INX);
        const settle = 1 + 0.04 * ring(c.lt - at, 3, 6);
        const dir = s % 2 ? 1 : -1;
        return (
          <div key={s} style={{ position: 'absolute', left: -400, top: TAPE_Y[j] - 65, width: W + 800, height: 130, transform: `rotate(${TAPE_A[j]}deg) translateX(${(1 - p) * 1800 * dir}px) scaleY(${settle})`, background: c.P.acc, boxShadow: '0 14px 30px rgba(0,0,0,0.45)', overflow: 'hidden', display: 'flex', alignItems: 'center' }}>
            <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 16, background: `repeating-linear-gradient(45deg, ${c.P.ink} 0 18px, transparent 18px 36px)` }} />
            <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 16, background: `repeating-linear-gradient(45deg, ${c.P.ink} 0 18px, transparent 18px 36px)` }} />
            <div style={{ whiteSpace: 'nowrap', fontFamily: c.F.d, fontSize: 76, color: c.P.ink, letterSpacing: 4, transform: `translateX(${(c.lt * 60 * dir) % 600 - 300}px)` }}>{Array.from({ length: 10 }, () => tapeText).join('   ✕   ')}</div>
          </div>
        );
      })}
      <Hud c={c} color={c.P.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ montage
const IMGS = ['athlete', 'city-rain', 'coffee-pour', 'desert-road', 'desk', 'eye', 'fisherman', 'forest-fog', 'market', 'moon', 'piano', 'runner', 'skater', 'studio-orange', 'summit', 'tower', 'vinyl', 'wave'];
export const Montage: SceneFC = ({ c }) => {
  const img = IMGS[(c.step * 7 + c.seed) % IMGS.length];
  const punch = 1 + 0.18 * (1 - prog(c.stepT, 0, 0.16, EXPO));
  const kb = mix(1.08, 1.2, clamp01(c.stepT / (c.spb * c.rate * 2)));
  const x = (rnd(c.step, c.seed) - 0.5) * 60;
  const tint = c.step % 2 ? c.P.acc : c.P.bg;
  const word = up(c, accent(pick(c, c.step)).text);
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <AbsoluteFill style={{ transform: `scale(${punch * kb}) translateX(${x}px) rotate(${c.tier >= 3 ? (rnd(c.step, 9) - 0.5) * 3 : 0}deg)` }}>
        <Img src={staticFile(`img/${img}.jpg`)} style={{ width: W, height: H, objectFit: 'cover', filter: 'grayscale(1) contrast(1.25) brightness(0.92)' }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: tint, mixBlendMode: 'multiply', opacity: 0.85 }} />
      <AbsoluteFill style={{ background: `linear-gradient(180deg, transparent 50%, rgba(0,0,0,0.5))` }} />
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ fontFamily: c.F.d, fontSize: fitD(c, word, 940, 300), color: '#fff', lineHeight: 0.88, textAlign: 'center', textShadow: '0 10px 40px rgba(0,0,0,0.45)', transform: `scale(${mix(1.25, 1, prog(c.stepT, 0, 0.18, EXPO))})` }}><Lines s={word} /></div>
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: 72, top: 1580, fontFamily: c.F.m, fontSize: 28, letterSpacing: 5, color: '#fff', opacity: 0.75 }}>● {String(c.step + 1).padStart(3, '0')} · {up(c, c.brand)}</div>
    </AbsoluteFill>
  );
};

export { EIO, JELLY, SOFT };
