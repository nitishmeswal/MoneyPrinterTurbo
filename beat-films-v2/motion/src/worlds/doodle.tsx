/* 11 · DOODLE — Namastute. A notebook: ruled paper, blue ballpoint that "boils" (lines re-drawn every 3 frames like
 * hand animation), thoughts written word by word, words circled and highlighted, a stick figure, scribbles that
 * cross things out on the drops, sticky notes. Kalam (Latin + Devanagari) + Caveat. */
import React from 'react';
import { Ctx, EIO, EXPO, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, Txt, W, at, center, cp, fitW, flexC, range, rgba, rnd } from '../kit';
import type { World } from './types';

const bseed = (c: Ctx) => Math.floor(c.f / 3);
/** wobbly smooth path through points (boils every 3 frames) */
const wob = (pts: [number, number][], amp: number, seed: number) => {
  const p = pts.map(([x, y], i) => [x + (rnd(seed, i * 2) - 0.5) * amp, y + (rnd(seed, i * 2 + 1) - 0.5) * amp]);
  let d = `M${p[0][0].toFixed(1)},${p[0][1].toFixed(1)}`;
  for (let i = 1; i < p.length - 1; i++) {
    const mx = (p[i][0] + p[i + 1][0]) / 2, my = (p[i][1] + p[i + 1][1]) / 2;
    d += ` Q${p[i][0].toFixed(1)},${p[i][1].toFixed(1)} ${mx.toFixed(1)},${my.toFixed(1)}`;
  }
  const l = p[p.length - 1];
  return `${d} L${l[0].toFixed(1)},${l[1].toFixed(1)}`;
};
const loop = (cx: number, cy: number, rx: number, ry: number, turns = 1.15, n = 40): [number, number][] =>
  range(n + 1).map((i) => { const a = (i / n) * Math.PI * 2 * turns - 2; const k = 1 + 0.06 * Math.sin(i); return [cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k]; });

const Back: World['Back'] = ({ c }) => (
  <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
    <rect width={W} height={H} fill={c.P.bg} />
    {range(32).map((i) => <line key={i} x1={0} x2={W} y1={220 + i * 56} y2={220 + i * 56} stroke={rgba(c.P.sub, 0.7)} strokeWidth={2} />)}
    <line x1={150} x2={150} y1={0} y2={H} stroke={rgba('#e4572e', 0.55)} strokeWidth={3} />
    {[360, 960, 1560].map((y) => <circle key={y} cx={64} cy={y} r={26} fill="#e9e4d6" stroke={rgba('#000000', 0.08)} />)}
  </svg>
);
const Pen: React.FC<{ d: string; c: Ctx; w?: number; p?: number; col?: string }> = ({ d, c, w = 6, p = 1, col }) => (
  <path d={d} fill="none" stroke={col ?? c.P.ink} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
);

// ---------------------------------------------------------------- note: a thought written on the lines, word by word
const note: World['modes'][string] = ({ c }) => {
  const shown = Math.min(c.copy.length, c.step + 1);
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 200, right: 80, top: 330, display: 'flex', flexDirection: 'column', gap: 34 }}>
        {c.copy.slice(0, shown).map((line, li) => {
          const words = line.split(' ');
          const tau = li === shown - 1 ? c.stepT : 99;
          const n = Math.floor(Math.max(0, tau) / Math.max(0.12, (c.spb * c.rate * 0.7) / words.length)) + 1;
          const fs = fitW(line.replace(/\*/g, ''), c.F.d, 790, 92, 40, 700);
          return (
            <div key={li} style={{ fontFamily: c.F.d, fontWeight: 700, fontSize: fs, color: c.P.ink, lineHeight: 1.15, opacity: li < shown - 1 ? 0.45 : 1, transform: `rotate(${(rnd(li) - 0.5) * 2}deg)` }}>
              {words.slice(0, n).map((w, i) => {
                const acc = w.startsWith('*');
                return (
                  <span key={i} style={{ position: 'relative', marginRight: '0.28em', color: acc ? '#c2410c' : undefined }}>
                    {acc ? <span style={{ position: 'absolute', left: -6, right: -6, top: '45%', height: '45%', background: rgba('#ffd84d', 0.75), zIndex: -1, transform: `scaleX(${prog(tau - i * 0.1, 0, 0.3, EXPO)})`, transformOrigin: 'left' }} /> : null}
                    {w.replace('*', '')}
                  </span>
                );
              })}
            </div>
          );
        })}
      </div>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <Pen c={c} d={wob([[820, 1500], [880, 1420], [920, 1320], [930, 1240]], 8, bseed(c))} p={prog(c.lt, 0.3, 1.2)} w={7} />
        <Pen c={c} d={wob([[890, 1290], [930, 1240], [970, 1290]], 6, bseed(c) + 9)} p={prog(c.lt, 1, 1.3)} w={7} />
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- circle: the word gets circled, starred and highlighted
const circle: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const p = prog(c.stepT, 0.05, 0.6, EIO);
  const s = bseed(c);
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 140, right: 140, top: 830, height: 150, background: rgba(c.P.acc, 0.35), transform: `scaleX(${prog(c.stepT, 0, 0.3, EXPO)}) rotate(-2deg)`, transformOrigin: 'left', borderRadius: 20 }} />
      <AbsoluteFill style={center}>
        <div style={{ transform: `rotate(${-3 + (rnd(c.step) - 0.5) * 6}deg) scale(${mix(0.9, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} weight={700} width={760} max={260} color={c.P.ink} /></div>
      </AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <Pen c={c} d={wob(loop(W / 2, H / 2, 470, 250), 14, s)} p={p} w={9} col="#c2410c" />
        {range(3).map((i) => { const x = 180 + i * 360, y = 520 + (i % 2) * 60; return <Pen key={i} c={c} d={wob([[x, y - 40], [x + 12, y - 6], [x + 46, y], [x + 12, y + 8], [x, y + 44], [x - 12, y + 8], [x - 46, y], [x - 12, y - 6], [x, y - 40]], 5, s + i)} p={prog(c.stepT, 0.3 + i * 0.08, 0.6 + i * 0.08)} w={6} />; })}
        <Pen c={c} d={wob([[250, 1400], [400, 1330], [560, 1400], [720, 1330], [870, 1400]], 10, s + 5)} p={prog(c.stepT, 0.4, 0.8)} w={7} />
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- stick: a stick figure strikes a pose per state, thinks the word
type SP = { a: number[]; l: number[]; body: number; sit: number };
const POSES: SP[] = [
  { a: [2.4, -2.4], l: [0.3, -0.3], body: 0, sit: 0 },
  { a: [0.4, -0.4], l: [1.4, -1.4], body: 0, sit: 1 },
  { a: [2.9, -0.5], l: [0.5, -0.1], body: 0.1, sit: 0 },
  { a: [1.2, -1.9], l: [0.2, -0.6], body: -0.1, sit: 0 },
];
const stick: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const P = POSES[(c.step + c.uses) % POSES.length];
  const s = bseed(c), cx = W / 2, hip = 1450 + P.sit * 120 - Math.abs(Math.sin(c.k * Math.PI)) * 14;
  const sh = hip - 260;
  const limb = (x0: number, y0: number, a: number, len: number, k: number) => wob([[x0, y0], [x0 + Math.sin(a) * len * 0.5, y0 + Math.cos(a) * len * 0.5], [x0 + Math.sin(a) * len, y0 + Math.cos(a) * len]], 6, s + k);
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <Pen c={c} d={wob(loop(cx, sh - 90, 70, 80, 1.05, 18), 6, s)} w={8} />
        <Pen c={c} d={wob([[cx, sh - 10], [cx + P.body * 60, (sh + hip) / 2], [cx, hip]], 6, s + 2)} w={8} />
        {P.a.map((a, i) => <Pen key={i} c={c} d={limb(cx, sh + 30, a, 200, 10 + i)} w={8} />)}
        {P.l.map((a, i) => <Pen key={i} c={c} d={limb(cx, hip, P.sit ? (i ? -1.6 : 1.6) : a, 230, 20 + i)} w={8} />)}
        <Pen c={c} d={wob(loop(560, 650, 400, 230, 1.02, 30), 10, s + 30)} w={7} p={prog(c.stepT, 0, 0.4, EIO)} />
        {[[330, 920, 34], [280, 1010, 22]].map(([x, y, r], i) => <Pen key={i} c={c} d={wob(loop(x, y, r, r, 1.05, 12), 4, s + 40 + i)} w={6} p={prog(c.stepT, 0.2, 0.5)} />)}
      </svg>
      <AbsoluteFill style={{ ...center, top: 500, bottom: 'auto', height: 300 }}><div style={{ opacity: prog(c.stepT, 0.15, 0.35) }}><Txt s={w.s} fam={c.F.d} weight={700} width={640} max={170} color={w.acc ? '#c2410c' : c.P.ink} /></div></AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- scribble (drop): scribbles slam across the page on the beat
const scribble: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const s = bseed(c);
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {range(Math.min(8, Math.floor(Math.max(0, c.k)) + 1)).map((b) => {
          const y0 = 260 + ((b * 211) % 1300);
          const pts = range(14).map((i) => [120 + i * 64 + (rnd(b, i) - 0.5) * 30, y0 + (i % 2 ? 80 : -10) + (rnd(i, b) - 0.5) * 30] as [number, number]);
          return <Pen key={b} c={c} d={wob(pts, 10, s + b)} p={b === Math.floor(Math.max(0, c.k)) ? prog(c.ph, 0, 0.4) : 1} w={14} col={rgba(b % 2 ? c.P.ink : '#c2410c', 0.35)} />;
        })}
      </svg>
      <AbsoluteFill style={center}>
        <div style={{ transform: `rotate(${(rnd(c.step) - 0.5) * 10}deg) scale(${mix(1.5, 1, sp(c.stepT, { z: 0.4, f: 4 }))})`, background: c.P.bg, padding: '10px 40px', border: `8px solid ${c.P.ink}`, borderRadius: '30px 50px 26px 60px' }}>
          <Txt s={w.s} fam={c.F.d} weight={700} width={820} max={280} color={w.acc ? '#c2410c' : c.P.ink} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- sticky: notes slapped onto the page one per state
const NOTE = ['#ffe680', '#ffb3c7', '#a8e6cf', '#9fd3ff'];
const sticky: World['modes'][string] = ({ c }) => {
  const shown = Math.min(c.copy.length, c.step + 1);
  return (
    <AbsoluteFill>
      {c.copy.slice(0, shown).map((x, i) => {
        const w = cp(x);
        const tau = i === shown - 1 ? c.stepT : 9;
        const s = sp(tau, { z: 0.45, f: 3.2 });
        const big = i % 2 === 0;
        return (
          <div key={i} style={{ position: 'absolute', left: 120 + (i % 2) * 330 + (rnd(i) - 0.5) * 60, top: 260 + i * 360, width: big ? 620 : 520, minHeight: 300, padding: 36, background: NOTE[i % 4], boxShadow: '0 18px 30px rgba(0,0,0,0.18)', transform: `rotate(${(rnd(i, 2) - 0.5) * 12}deg) scale(${mix(1.6, 1, s)})`, opacity: Math.min(1, tau * 8), ...flexC }}>
            <div style={{ position: 'absolute', top: -24, left: '35%', width: 160, height: 50, background: rgba('#ffffff', 0.6), transform: 'rotate(-4deg)' }} />
            <Txt s={w.s} fam={big ? c.F.d : c.F.t} weight={700} width={big ? 540 : 440} max={big ? 150 : 110} color={w.acc ? '#c2410c' : c.P.ink} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  const s = bseed(c);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ ...center, gap: 40 }}>
        <Txt s={a} fam={c.F.d} weight={700} width={820} max={130} color={c.P.ink} />
        <div style={{ opacity: prog(c.lt, 0.6, 1) }}><Txt s={b} fam={c.F.t} weight={700} width={600} max={110} color="#c2410c" /></div>
        <div style={{ opacity: prog(c.lt, 1, 1.4) }}><Txt s={`${c.brand} · ${d}`} fam={c.F.t} weight={700} width={700} max={60} color={c.P.ink} /></div>
      </AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}><Pen c={c} d={wob(loop(W / 2, H / 2 - 60, 480, 330), 14, s)} p={prog(c.lt, 0.2, 1.4, EIO)} w={9} col="#c2410c" /></svg>
    </AbsoluteFill>
  );
};

export const doodle: World = { Back, modes: { note, circle, stick, scribble, sticky, end }, punch: 0.6, shake: 0.5, flash: '#ffffff' };
