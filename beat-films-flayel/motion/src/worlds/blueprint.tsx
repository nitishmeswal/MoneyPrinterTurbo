/* 04 · BLUEPRINT — Frankenstein. The product is built like the monster: an engineering drawing of over-ear
 * headphones that explodes into parts and reassembles on the beat, gets struck by lightning on the drops, spins as
 * a 3D wireframe, and is stitched together. Dela Gothic + Space Grotesk + mono, lab black + acid. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, Cv, H, Txt, W, at, center, cp, range, rgba, rnd } from '../kit';
import type { World } from './types';

const Back: World['Back'] = ({ c }) => (
  <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
    <defs>
      <pattern id="bpg" width={60} height={60} patternUnits="userSpaceOnUse"><path d="M60 0H0V60" fill="none" stroke={rgba(c.P.ink, 0.07)} strokeWidth={1} /></pattern>
      <pattern id="bpG" width={300} height={300} patternUnits="userSpaceOnUse"><path d="M300 0H0V300" fill="none" stroke={rgba(c.P.ink, 0.14)} strokeWidth={1.5} /></pattern>
    </defs>
    <rect width={W} height={H} fill="url(#bpg)" />
    <rect width={W} height={H} fill="url(#bpG)" />
    <g fontFamily={c.F.m} fontSize={20} fill={rgba(c.P.ink, 0.5)}>
      <text x={60} y={H - 60}>DWG {c.brand}-01 · SCALE 1:1 · REV {String.fromCharCode(65 + (c.bi % 26))}</text>
      <text x={W - 60} y={H - 60} textAnchor="end">SHEET {c.bi + 1}</text>
    </g>
  </svg>
);

/** front elevation of the headphone, parts pushed out by `ex` (0 assembled .. 1 exploded) */
const Phones: React.FC<{ c: Ctx; ex: number; cx: number; cy: number; s?: number; hi?: number; live?: number }> = ({ c, ex, cx, cy, s = 1, hi = -1, live = 0 }) => {
  const st = (i: number) => ({ stroke: i === hi ? c.P.acc : c.P.ink, strokeWidth: i === hi ? 5 : 3, fill: 'none', filter: i === hi || live > 0 ? `drop-shadow(0 0 ${8 + live * 20}px ${c.P.acc})` : undefined });
  const dx = 120 * ex, dy = -160 * ex;
  return (
    <g transform={`translate(${cx},${cy}) scale(${s})`}>
      <g transform={`translate(0,${dy})`}>
        <path d="M-300,40 C-300,-330 300,-330 300,40" {...st(0)} />
        <path d="M-270,40 C-270,-290 270,-290 270,40" {...st(0)} strokeDasharray="10 8" />
      </g>
      {[-1, 1].map((sd) => (
        <g key={sd}>
          <rect x={sd * (300 + dx * 0.4) - 18} y={20 + dy * 0.5} width={36} height={130} rx={10} {...st(1)} />
          <rect x={sd * (300 + dx) - 95} y={130} width={190} height={270} rx={90} {...st(2)} />
          <rect x={sd * (300 + dx * 1.9) - 80} y={150} width={160} height={230} rx={78} {...st(3)} strokeDasharray="4 6" />
          <circle cx={sd * (300 + dx * 2.8)} cy={265} r={62} {...st(4)} />
          <circle cx={sd * (300 + dx * 2.8)} cy={265} r={22} {...st(4)} />
          {ex > 0.05 ? <line x1={sd * 300} y1={265} x2={sd * (300 + dx * 2.8)} y2={265} stroke={rgba(c.P.ink, 0.35)} strokeDasharray="6 8" strokeWidth={2} /> : null}
        </g>
      ))}
    </g>
  );
};

// ---------------------------------------------------------------- exploded: parts fly apart / home on alternate states, callouts
const exploded: World['modes'][string] = ({ c }) => {
  const ex = c.step % 2 ? 1 - sp(c.stepT, { z: 0.55, f: 2 }) : sp(c.stepT, { z: 0.55, f: 2 });
  const spec = cp(at(c.copy, c.step)).s;
  const hi = c.step % 5;
  const anchor = [[0, -330], [330, 80], [420, 265], [470, 300], [560, 265]][hi];
  const lab = [540 + 260, 1250];
  return (
    <AbsoluteFill>
      <svg width={W} height={H}>
        <Phones c={c} ex={ex * 0.8} cx={540} cy={760} s={1.05} hi={hi} />
        <path d={`M${540 + anchor[0] * 1.05 + (anchor[0] > 0 ? ex * 160 : 0)},${760 + anchor[1] * 1.05} L${lab[0] - 120},${lab[1] - 140} L${lab[0]},${lab[1] - 140}`} fill="none" stroke={c.P.acc} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - prog(c.stepT, 0, 0.35, EXPO)} />
        <circle cx={540 + anchor[0] * 1.05 + (anchor[0] > 0 ? ex * 160 : 0)} cy={760 + anchor[1] * 1.05} r={12} fill={c.P.acc} />
      </svg>
      <div style={{ position: 'absolute', left: 80, right: 80, top: 1180, opacity: prog(c.stepT, 0.1, 0.3) }}>
        <div style={{ fontFamily: c.F.m, fontSize: 26, color: c.P.acc, letterSpacing: '0.2em' }}>PART {String(hi + 1).padStart(2, '0')} / 05</div>
        <Txt s={spec} fam={c.F.d} width={920} max={110} color={c.P.ink} align="left" />
      </div>
    </AbsoluteFill>
  );
};

/** midpoint-displacement lightning */
const bolt = (x0: number, y0: number, x1: number, y1: number, seed: number, depth = 7): [number, number][] => {
  let pts: [number, number][] = [[x0, y0], [x1, y1]];
  let amp = Math.hypot(x1 - x0, y1 - y0) * 0.25;
  for (let d = 0; d < depth; d++) {
    const nxt: [number, number][] = [];
    for (let i = 0; i < pts.length - 1; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1];
      nxt.push([ax, ay], [(ax + bx) / 2 + (rnd(seed, d * 97 + i) - 0.5) * amp, (ay + by) / 2 + (rnd(seed + 1, d * 89 + i) - 0.5) * amp * 0.3]);
    }
    nxt.push(pts[pts.length - 1]);
    pts = nxt;
    amp *= 0.55;
  }
  return pts;
};
// ---------------------------------------------------------------- bolt (drop): lightning strikes the build on every beat, ALIVE
const boltM: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const strike = c.kick;
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}><Phones c={c} ex={0} cx={540} cy={900} s={0.9} live={strike} /></svg>
      <Cv draw={(g) => {
        if (strike <= 0.02) return;
        g.globalCompositeOperation = 'lighter';
        for (let b = 0; b < 3; b++) {
          const pts = bolt(W * (0.2 + 0.3 * b) + (rnd(c.i, b) - 0.5) * 200, -20, 540 + (b - 1) * 260, 1020, c.i * 13 + b);
          for (const [lw, al] of [[22, 0.15], [9, 0.4], [3, 1]] as const) {
            g.strokeStyle = rgba(lw === 3 ? '#ffffff' : c.P.acc, al * strike); g.lineWidth = lw;
            g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.stroke();
          }
        }
      }} />
      <AbsoluteFill style={{ background: rgba(c.P.acc, 0.18 * strike) }} />
      <AbsoluteFill style={{ ...center, top: 1250, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(1.6, 1, sp(c.stepT, SLAM))}) skewX(${-8 * strike}deg)` }}><Txt s={w.s} fam={c.F.d} width={960} max={250} color={w.acc ? c.P.acc : c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- xray: the driver in section, waves leave it on the low end
const xray: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const low = c.e('low');
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        const cx = W / 2, cy = 720;
        for (let i = 0; i < 9; i++) {
          const ph = ((c.k * 0.5 + i / 9) % 1);
          g.strokeStyle = rgba(c.P.acc, (1 - ph) * 0.8); g.lineWidth = 3;
          g.beginPath(); g.arc(cx, cy, 240 + ph * 700, 0, 7); g.stroke();
        }
        g.strokeStyle = c.P.ink; g.lineWidth = 4;
        for (const r of [230, 200, 120, 60]) { g.beginPath(); g.arc(cx, cy, r * (r === 120 ? 1 + low * 0.15 : 1), 0, 7); g.stroke(); }
        g.setLineDash([6, 8]);
        for (let a = 0; a < 16; a++) { const an = (a / 16) * 7; g.beginPath(); g.moveTo(cx + Math.cos(an) * 60, cy + Math.sin(an) * 60); g.lineTo(cx + Math.cos(an) * 200, cy + Math.sin(an) * 200); g.stroke(); }
        g.setLineDash([]);
        g.fillStyle = rgba(c.P.acc, 0.25 + 0.5 * low); g.beginPath(); g.arc(cx, cy, 60 * (1 + low * 0.3), 0, 7); g.fill();
      }} />
      <AbsoluteFill style={{ ...center, top: 1150, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.8, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={900} max={260} color={c.P.acc} /></div>
        <div style={{ fontFamily: c.F.m, fontSize: 28, color: rgba(c.P.ink, 0.7), letterSpacing: '0.25em', marginTop: 10 }}>SECTION A-A · 40MM DRIVER</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- stitch: lines get sewn on with cross stitches
const stitch: World['modes'][string] = ({ c }) => {
  const shown = Math.min(c.copy.length, c.step + 1);
  return (
    <AbsoluteFill style={{ ...center, gap: 70 }}>
      {c.copy.slice(0, shown).map((x, i) => {
        const w = cp(x);
        const tau = i === shown - 1 ? c.stepT : 9;
        const p = prog(tau, 0, 0.6, EIO);
        const big = i % 2 === 0;
        return (
          <div key={i} style={{ position: 'relative' }}>
            <div style={{ opacity: prog(tau, 0, 0.2) }}><Txt s={w.s} fam={big ? c.F.d : c.F.t} weight={700} width={big ? 900 : 760} max={big ? 160 : 70} color={w.acc ? c.P.acc : c.P.ink} /></div>
            <svg width={940} height={60} style={{ position: 'absolute', left: '50%', bottom: -40, transform: 'translateX(-50%)' }}>
              <line x1={10} x2={930 * p} y1={30} y2={30} stroke={c.P.acc} strokeWidth={4} />
              {range(Math.floor(28 * p)).map((k) => <path key={k} d={`M${20 + k * 33},14 l18,32 M${38 + k * 33},14 l-18,32`} stroke={c.P.ink} strokeWidth={4} />)}
            </svg>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- spin: a 3D wireframe of the build, turning on the beat
type V3 = [number, number, number];
const spin: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const turn = (c.step + EIO(Math.min(1, c.stepT / (c.spb * 0.9)))) * (Math.PI / 2) + c.t * 0.15;
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        const P = (v: V3): [number, number] => {
          const x = v[0] * Math.cos(turn) + v[2] * Math.sin(turn), z = -v[0] * Math.sin(turn) + v[2] * Math.cos(turn);
          const y = v[1] * Math.cos(0.3) - z * Math.sin(0.3), zz = v[1] * Math.sin(0.3) + z * Math.cos(0.3);
          const s = 1300 / (1300 + zz);
          return [W / 2 + x * s, 760 + y * s];
        };
        const line = (pts: V3[], col: string, lw: number) => { g.strokeStyle = col; g.lineWidth = lw; g.beginPath(); pts.forEach((p, i) => { const [x, y] = P(p); i ? g.lineTo(x, y) : g.moveTo(x, y); }); g.stroke(); };
        for (let k = -2; k <= 2; k++) line(range(41).map((i) => { const a = Math.PI + (i / 40) * Math.PI; return [Math.cos(a) * 320, Math.sin(a) * 380 - 40, k * 14] as V3; }), rgba(c.P.ink, 0.8), 2);
        for (const sd of [-1, 1]) for (let r = 0; r < 4; r++) {
          const rad = 130 - r * 22;
          line(range(33).map((i) => { const a = (i / 32) * Math.PI * 2; return [sd * (320 + r * 14), 200 + Math.sin(a) * rad * 1.3, Math.cos(a) * rad] as V3; }), r === 0 ? c.P.acc : rgba(c.P.ink, 0.6), r === 0 ? 4 : 2);
        }
      }} />
      <AbsoluteFill style={{ ...center, top: 1250, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `translateY(${(1 - sp(c.stepT, SNAPPY)) * 60}px)`, opacity: prog(c.stepT, 0, 0.15) }}><Txt s={w.s} fam={c.F.d} width={940} max={200} color={w.acc ? c.P.acc : c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}><Phones c={c} ex={1 - prog(c.lt, 0, 1.2, EXPO)} cx={540} cy={640} s={0.85} live={0.3 + 0.7 * c.kick} /></svg>
      <AbsoluteFill style={{ ...center, top: 1140, bottom: 'auto', justifyContent: 'flex-start', gap: 26 }}>
        <Txt s={c.brand} fam={c.F.d} width={820} max={150} color={c.P.ink} />
        <div style={{ opacity: prog(c.lt, 0.8, 1.2) }}><Txt s={a} fam={c.F.t} weight={700} width={760} max={60} color={c.P.ink} /></div>
        <div style={{ opacity: prog(c.lt, 1.2, 1.6), background: c.P.acc, padding: '18px 48px' }}><Txt s={b} fam={c.F.d} width={420} max={44} color={c.P.bg} /></div>
        <div style={{ opacity: prog(c.lt, 1.6, 2) * 0.6 }}><Txt s={d} fam={c.F.m} width={420} max={30} color={c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const blueprint: World = { Back, modes: { exploded, bolt: boltM, xray, stitch, spin, end }, punch: 1, flash: '#c6ff3d' };
