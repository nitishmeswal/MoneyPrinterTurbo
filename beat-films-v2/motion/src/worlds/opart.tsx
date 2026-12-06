/* 19 · OPART — Vartmaan ("the present is a trick of the eyes"). Real optical illusions, driven by the beat: moiré
 * rings that interfere as one set orbits, a hypnotic spiral, Riley-style waves, a checkerboard that bulges on the
 * kick, a café-wall whose straight lines look bent. Rozha One + Khand (Devanagari), black / paper / magenta. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, Txt, W, at, center, cp, range } from '../kit';
import type { World } from './types';

const ink = (c: Ctx) => c.P.ink, paper = (c: Ctx) => c.P.bg;
const Label: React.FC<{ c: Ctx; s: string; acc?: boolean; y?: number; size?: number }> = ({ c, s, acc, y, size = 220 }) => (
  <AbsoluteFill style={{ ...center, ...(y !== undefined ? { top: y, bottom: 'auto', justifyContent: 'flex-start' } : {}) }}>
    <div style={{ background: acc ? c.P.acc : paper(c), padding: '14px 46px', transform: `scale(${mix(0.6, 1, sp(c.stepT, SNAPPY))})`, boxShadow: `0 0 0 10px ${ink(c)}` }}>
      <Txt s={s} fam={c.F.d} width={760} max={size} color={acc ? paper(c) : ink(c)} lh={1.15} />
    </div>
  </AbsoluteFill>
);

// ---------------------------------------------------------------- moire: two ring sets interfere as one orbits on the beat
const moire: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const a = c.t * 0.8 + c.step * 1.3;
  const off = 60 + 40 * c.kick;
  const rings = (cx: number, cy: number) => range(70).map((i) => <circle key={i} cx={cx} cy={cy} r={8 + i * 22} fill="none" stroke={ink(c)} strokeWidth={9} />);
  return (
    <AbsoluteFill style={{ background: paper(c) }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <g>{rings(W / 2, H / 2)}</g>
        <g>{rings(W / 2 + Math.cos(a) * off, H / 2 + Math.sin(a) * off)}</g>
      </svg>
      <Label c={c} s={w.s} acc={w.acc} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- spiral: a hypnotic spiral, speed and direction per state
const spiral: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const dir = c.step % 2 ? 1 : -1;
  const rot = c.t * 90 * dir * (1 + c.tier * 0.4) + c.kick * 10;
  const arms = 6;
  const path = (k: number) => {
    let d = '';
    for (let i = 0; i <= 160; i++) { const t = i / 160, r = t * 1500, an = t * Math.PI * 7 + (k / arms) * Math.PI * 2; d += `${i ? 'L' : 'M'}${(Math.cos(an) * r).toFixed(1)},${(Math.sin(an) * r).toFixed(1)}`; }
    for (let i = 160; i >= 0; i--) { const t = i / 160, r = t * 1500, an = t * Math.PI * 7 + (k / arms) * Math.PI * 2 + Math.PI / arms; d += `L${(Math.cos(an) * r).toFixed(1)},${(Math.sin(an) * r).toFixed(1)}`; }
    return d + 'Z';
  };
  return (
    <AbsoluteFill style={{ background: paper(c) }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <g transform={`translate(${W / 2},${H / 2}) rotate(${rot})`}>{range(arms).map((k) => <path key={k} d={path(k)} fill={k === 0 ? c.P.acc : ink(c)} />)}</g>
      </svg>
      <AbsoluteFill style={center}>
        <div style={{ width: 520, height: 520, borderRadius: '50%', background: paper(c), boxShadow: `0 0 0 14px ${ink(c)}`, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${mix(0.6, 1, sp(c.stepT, SNAPPY))})` }}>
          <Txt s={w.s} fam={c.F.d} width={420} max={170} color={w.acc ? c.P.acc : ink(c)} lh={1.15} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- waves: Riley-style waves, the caption in a band
const waves: World['modes'][string] = ({ c }) => {
  const line = at(c.copy, c.step);
  const n = 46, hh = H / n;
  const amp = 40 + 50 * c.e('mid') + 30 * c.kick;
  return (
    <AbsoluteFill style={{ background: paper(c) }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {range(n).map((i) => {
          const y = i * hh;
          const top = range(41).map((k) => { const x = (k / 40) * W; return `${x},${y + Math.sin(k * 0.45 + c.t * 2 + i * 0.22) * amp * Math.sin((i / n) * Math.PI)}`; });
          const bot = range(41).map((k) => { const x = ((40 - k) / 40) * W; return `${x},${y + hh * 0.5 + Math.sin((40 - k) * 0.45 + c.t * 2 + i * 0.22 + 0.3) * amp * Math.sin((i / n) * Math.PI)}`; });
          return <polygon key={i} points={[...top, ...bot].join(' ')} fill={ink(c)} />;
        })}
      </svg>
      <div style={{ position: 'absolute', left: 0, right: 0, top: H / 2 - 170, height: 340, background: c.P.acc, display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '0 60px' }}>
        <div style={{ opacity: prog(c.stepT, 0, 0.3), transform: `translateY(${(1 - sp(c.stepT, SNAPPY)) * 40}px)` }}>
          <Txt s={line.replace(/\*/g, '')} fam={c.F.t} weight={700} width={900} max={110} color={paper(c)} lh={1.1} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- checker: the board bulges toward you on every kick
const checker: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const n = 12, sz = W / n, rows = Math.ceil(H / sz) + 1;
  const cx = W / 2, cy = H / 2;
  const k = 0.35 + 0.45 * c.kick + 0.15 * c.e('low');
  const warp = (x: number, y: number): [number, number] => {
    const dx = x - cx, dy = y - cy, r = Math.hypot(dx, dy), R = 700;
    if (r > R) return [x, y];
    const f = 1 + k * (1 - (r / R) ** 2);
    return [cx + dx * f, cy + dy * f];
  };
  const shift = c.step % 2;
  return (
    <AbsoluteFill style={{ background: paper(c) }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {range(n * rows).map((i) => {
          const x = i % n, y = Math.floor(i / n);
          if ((x + y + shift) % 2) return null;
          const pts = [[x, y], [x + 1, y], [x + 1, y + 1], [x, y + 1]].map(([a, b]) => warp(a * sz, b * sz - sz / 2));
          return <polygon key={i} points={pts.map((p) => p.join(',')).join(' ')} fill={(x * 7 + y * 3) % 11 === 0 ? c.P.acc : ink(c)} />;
        })}
      </svg>
      <AbsoluteFill style={center}>
        <div style={{ transform: `scale(${mix(1.5, 1, sp(c.stepT, SLAM)) * (1 + 0.08 * c.kick)})`, background: c.P.acc, padding: '10px 50px' }}><Txt s={w.s} fam={c.F.d} width={800} max={260} color={paper(c)} lh={1.15} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- cafe: café-wall rows shift on the beat, parallel lines look bent
const cafe: World['modes'][string] = ({ c }) => {
  const rows = 22, hh = H / rows, tw = 120;
  const shown = Math.min(c.copy.length, c.step + 1);
  return (
    <AbsoluteFill style={{ background: '#7a7a7a' }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {range(rows).map((r) => {
          const phase = [0, 0.25, 0.5, 0.25][r % 4] * 2 * tw;
          const beatShift = EIO(Math.min(1, c.ph * 3)) * (r % 2 ? 1 : -1) * tw * 0.25 + Math.floor(c.k) * (r % 2 ? 1 : -1) * tw * 0.25;
          return range(Math.ceil(W / tw) + 3).map((i) => {
            const x = -tw * 2 + i * tw + ((phase + beatShift) % (2 * tw));
            return (i % 2) ? <rect key={`${r}-${i}`} x={x} y={r * hh + 2} width={tw} height={hh - 4} fill={ink(c)} /> : <rect key={`${r}-${i}`} x={x} y={r * hh + 2} width={tw} height={hh - 4} fill={paper(c)} />;
          });
        })}
      </svg>
      <AbsoluteFill style={{ ...center, gap: 26 }}>
        {c.copy.slice(0, shown).map((x, i) => {
          const w = cp(x);
          const tau = i === shown - 1 ? c.stepT : 9;
          return <div key={i} style={{ background: w.acc ? c.P.acc : paper(c), padding: '6px 40px', boxShadow: `0 0 0 8px ${ink(c)}`, opacity: prog(tau, 0, 0.15), transform: `translateX(${(1 - sp(tau, SNAPPY)) * (i % 2 ? 300 : -300)}px)` }}><Txt s={w.s} fam={i % 2 ? c.F.t : c.F.d} weight={700} width={i % 2 ? 640 : 780} max={i % 2 ? 90 : 170} color={w.acc ? paper(c) : ink(c)} lh={1.15} /></div>;
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  const r = prog(c.lt, 0, 2, EXPO);
  return (
    <AbsoluteFill style={{ background: paper(c) }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>{range(40).map((i) => <circle key={i} cx={W / 2} cy={H / 2} r={(20 + i * 30) * r + ((c.t * 30) % 30)} fill="none" stroke={ink(c)} strokeWidth={10} opacity={0.9 - i * 0.02} />)}</svg>
      <AbsoluteFill style={{ ...center, gap: 30 }}>
        <div style={{ background: paper(c), padding: '20px 50px', boxShadow: `0 0 0 12px ${ink(c)}` }}><Txt s={a} fam={c.F.t} weight={700} width={760} max={110} color={ink(c)} /></div>
        <div style={{ opacity: prog(c.lt, 0.8, 1.2), background: c.P.acc, padding: '14px 40px' }}><Txt s={b} fam={c.F.t} weight={700} width={560} max={64} color={paper(c)} /></div>
        <div style={{ opacity: prog(c.lt, 1.2, 1.6), background: paper(c), padding: '6px 20px' }}><Txt s={`${c.brand} · ${d}`} fam={c.F.t} weight={600} width={640} max={40} color={ink(c)} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const opart: World = { modes: { moire, spiral, waves, checker, cafe, end }, punch: 0.8 };
void H;
