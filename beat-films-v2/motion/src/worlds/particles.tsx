/* 16 · PARTICLES — SPITFIRE. Everything is made of ~2,400 fire particles on canvas: they flow from one word into
 * the next (the glyphs are sampled into points), swirl in a vortex, rise as flame, detonate on the drops and
 * re-form, and ripple as a spectrum field. Black Ops One + Rajdhani, black + fire. */
import React from 'react';
import { Ctx, EIO, EXPO, mix, prog, sp } from '../core';
import { AbsoluteFill, Cv, H, N3, Txt, W, at, center, cp, fitW, rgba, rnd } from '../kit';
import type { World } from './types';

const N = 2400;
const cache = new Map<string, Float32Array>();
/** sample the glyphs of `s` into N target points (cached once the face is loaded) */
const pointsOf = (s: string, fam: string, cy = H / 2, maxW = 960, maxS = 300): Float32Array => {
  const key = `${fam}|${s}|${cy}|${maxW}|${maxS}`;
  const hit = cache.get(key);
  if (hit) return hit;
  const cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  const g = cv.getContext('2d')!;
  const lines = s.split('|');
  const fs = fitW(s, fam, maxW, maxS, 40, 400);
  g.font = `400 ${fs}px '${fam}'`;
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff';
  lines.forEach((l, i) => g.fillText(l, W / 2, cy + (i - (lines.length - 1) / 2) * fs * 0.95));
  const data = g.getImageData(0, 0, W, H).data;
  const pts: number[] = [];
  for (let y = 0; y < H; y += 6) for (let x = 0; x < W; x += 6) if (data[(y * W + x) * 4 + 3] > 128) pts.push(x, y);
  const out = new Float32Array(N * 2);
  const m = Math.max(1, pts.length / 2);
  for (let i = 0; i < N; i++) {
    const j = Math.floor(rnd(i, 17) * m) * 2;
    out[i * 2] = pts[j] ?? W / 2; out[i * 2 + 1] = pts[j + 1] ?? cy;
  }
  // cache only once the real face is loaded (fonts.check() is true for faces it does not know, so ask the set)
  let loaded = false;
  document.fonts.forEach((ff) => { if (ff.family.replace(/["']/g, '') === fam && ff.status === 'loaded') loaded = true; });
  if (loaded && pts.length > 0) cache.set(key, out);
  return out;
};
const fire = (i: number, heat: number) => {
  const r = rnd(i, 5);
  return r < 0.15 ? `rgba(255,245,220,${heat})` : r < 0.55 ? `rgba(255,${140 + Math.floor(80 * rnd(i, 6))},0,${heat})` : `rgba(255,${50 + Math.floor(60 * rnd(i, 7))},10,${heat})`;
};
const scatter = (i: number, t: number): [number, number] => [W * rnd(i, 1) + N3(i * 0.01, t * 0.3, 1) * 80, H * rnd(i, 2) + N3(i * 0.01, t * 0.3, 7) * 80];

// ---------------------------------------------------------------- form: the swarm flows from word to word
const form: World['modes'][string] = ({ c }) => {
  const cur = cp(at(c.copy, c.step)).s, prev = c.step > 0 ? cp(at(c.copy, c.step - 1)).s : '';
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        const A = prev ? pointsOf(prev, c.F.d) : null, B = pointsOf(cur, c.F.d);
        const p = EIO(prog(c.stepT, 0, Math.min(0.6, c.spb * c.rate * 0.7)));
        g.globalCompositeOperation = 'lighter';
        for (let i = 0; i < N; i++) {
          const [sx, sy] = A ? [A[i * 2], A[i * 2 + 1]] : scatter(i, c.t);
          const d = Math.sin(Math.PI * p) * 160 * rnd(i, 9);
          const x = mix(sx, B[i * 2], p) + N3(i, c.t, 3) * (3 + d * 0.3) + (rnd(i, 3) - 0.5) * d;
          const y = mix(sy, B[i * 2 + 1], p) + N3(i, c.t, 5) * (3 + d * 0.3) - d * 0.5 - c.kick * 20 * rnd(i, 4);
          g.fillStyle = fire(i, 0.95);
          g.fillRect(x - 1, y - 1, 6, 6);
          if (i % 4 === 0) { g.fillStyle = fire(i, 0.12); g.fillRect(x - 6, y - 6, 16, 16); }
        }
      }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- vortex: a fire vortex swirls, radius breathes with the bass
const vortex: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        g.globalCompositeOperation = 'lighter';
        const low = c.e('low');
        for (let i = 0; i < N; i++) {
          const r0 = 120 + 760 * Math.sqrt(rnd(i, 1));
          const a = rnd(i, 2) * Math.PI * 2 + c.t * (2.4 - r0 / 600) * (1 + c.tier * 0.3);
          const r = r0 * (0.85 + 0.25 * low) + 30 * c.kick;
          const x = W / 2 + Math.cos(a) * r, y = H / 2 + Math.sin(a) * r * 0.55 + (rnd(i, 3) - 0.5) * 60;
          g.fillStyle = fire(i, 0.55 + 0.4 * (1 - r0 / 900));
          g.fillRect(x, y, 3, 3);
        }
      }} />
      <AbsoluteFill style={center}><div style={{ transform: `scale(${mix(0.7, 1, sp(c.stepT, { z: 0.5, f: 3 }))})`, textShadow: '0 0 40px #ff4d00' }}><Txt s={w.s} fam={c.F.d} width={760} max={200} color="#fff3e0" /></div></AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- fire: flame columns rise, the word stands in them
const fireM: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        g.globalCompositeOperation = 'lighter';
        const hgt = 900 + 700 * c.e('rms') + 300 * c.kick;
        for (let i = 0; i < N; i++) {
          const life = (c.t * (0.6 + rnd(i, 1)) + rnd(i, 2)) % 1;
          const col = Math.floor(rnd(i, 3) * 9);
          const bx = 60 + col * 120 + (rnd(i, 4) - 0.5) * 120;
          const x = bx + N3(i * 0.02, c.t * 1.5, life * 2) * 90 * life;
          const y = H + 40 - life * hgt * (0.7 + 0.5 * c.spec(col));
          g.fillStyle = fire(i, (1 - life) * 0.8);
          const s = 3 + 6 * (1 - life);
          g.fillRect(x, y, s, s);
        }
      }} />
      <AbsoluteFill style={center}>
        <div style={{ transform: `scale(${mix(1.4, 1, sp(c.stepT, { z: 0.5, f: 5 }))})` }}><Txt s={w.s} fam={c.F.d} width={940} max={320} color="#060403" style={{ WebkitTextStroke: '6px #ffb000', paintOrder: 'stroke fill', filter: 'drop-shadow(0 0 30px #ff4d00)' }} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- burst (drop): detonate from the centre, re-form as the word
const burst: World['modes'][string] = ({ c }) => {
  const cur = cp(at(c.copy, c.step)).s;
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        const B = pointsOf(cur, c.F.d);
        const out = 1 - Math.exp(-c.stepT * 9);
        const back = sp(c.stepT - 0.14, { z: 0.65, f: 3 });
        g.globalCompositeOperation = 'lighter';
        for (let i = 0; i < N; i++) {
          const a = rnd(i, c.step + 1) * Math.PI * 2, v = 300 + 900 * rnd(i, c.step + 2);
          const ex = W / 2 + Math.cos(a) * v * out, ey = H / 2 + Math.sin(a) * v * out;
          const x = mix(ex, B[i * 2], back), y = mix(ey, B[i * 2 + 1], back);
          g.fillStyle = fire(i, 0.95);
          g.fillRect(x - 1, y - 1, 6, 6);
          if (i % 4 === 0) { g.fillStyle = fire(i, 0.12); g.fillRect(x - 6, y - 6, 16, 16); }
        }
        const ring = prog(c.stepT, 0, 0.5, EXPO);
        g.strokeStyle = rgba('#ffb000', 1 - ring); g.lineWidth = 24;
        g.beginPath(); g.arc(W / 2, H / 2, ring * 1100, 0, 7); g.stroke();
      }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- grid: a field of embers ripples with the spectrum, the word glows in it
const grid: World['modes'][string] = ({ c }) => {
  const cur = cp(at(c.copy, c.step)).s;
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        const B = pointsOf(cur, c.F.d, H / 2, 900, 260);
        const mask = new Set<number>();
        for (let i = 0; i < N; i++) mask.add(Math.floor(B[i * 2 + 1] / 30) * 100 + Math.floor(B[i * 2] / 30));
        g.globalCompositeOperation = 'lighter';
        for (let y = 0; y < H; y += 30) for (let x = 0; x < W; x += 30) {
          const band = Math.min(11, Math.floor((x / W) * 12));
          const d = Math.hypot(x - W / 2, y - H / 2);
          const wv = Math.sin(d / 60 - c.t * 6) * 0.5 + 0.5;
          const on = mask.has(Math.floor(y / 30) * 100 + Math.floor(x / 30));
          const h = on ? 1 : 0.12 + 0.5 * wv * c.spec(band);
          const s = on ? 9 + 4 * c.kick : 3 + 6 * wv * c.spec(band);
          g.fillStyle = on ? `rgba(255,${180 + Math.floor(60 * wv)},60,${h})` : `rgba(255,80,0,${h})`;
          g.fillRect(x - s / 2, y - s / 2 - (on ? 0 : wv * 14 * c.e('low')), s, s);
        }
      }} />
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        const B = pointsOf(c.brand, c.F.d, 760, 900, 220);
        const p = sp(c.lt, { z: 0.7, f: 0.9 });
        g.globalCompositeOperation = 'lighter';
        for (let i = 0; i < N; i++) {
          const [sx, sy] = scatter(i, c.t);
          g.fillStyle = fire(i, 0.85);
          g.fillRect(mix(sx, B[i * 2], p) + N3(i, c.t, 2) * 3, mix(sy, B[i * 2 + 1], p) + N3(i, c.t, 4) * 3, 4, 4);
        }
      }} />
      <AbsoluteFill style={{ ...center, top: 1000, bottom: 'auto', justifyContent: 'flex-start', gap: 26 }}>
        <div style={{ opacity: prog(c.lt, 1, 1.4) }}><Txt s={a} fam={c.F.t} weight={700} width={900} max={80} color="#fff3e0" /></div>
        <div style={{ opacity: prog(c.lt, 1.4, 1.8), border: '4px solid #ff4d00', padding: '14px 40px' }}><Txt s={b} fam={c.F.d} width={420} max={70} color="#ffb000" /></div>
        <div style={{ opacity: prog(c.lt, 1.8, 2.2) * 0.7 }}><Txt s={d} fam={c.F.t} weight={600} width={520} max={40} color="#fff3e0" /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const particles: World = { modes: { form, vortex, fire: fireM, burst, grid, end }, punch: 1, shake: 1.2, flash: '#ffb000' };
void React;
