/* 14 · BAUHAUS — Red Lips. Geometric poster-art: a grid of shape tiles that rotate on every beat, a truchet maze
 * that re-wires itself, a poster whose circle/bar/arc rearrange per state, lips built from two arcs that kiss on
 * the kick, a WAIT FOR IT countdown pie. Rubik Mono + Bodoni (the beauty), cream / red / black / cobalt. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, morph, prog, sp } from '../core';
import { AbsoluteFill, H, Txt, W, at, center, cp, range, rnd } from '../kit';
import type { World } from './types';

const cols = (c: Ctx) => [c.P.acc, c.P.ink, c.P.sub, c.P.bg === '#efe6d2' ? '#f2b51d' : '#efe6d2'];
/** one tile shape in a 100x100 box */
const Shape: React.FC<{ k: number; fill: string; bg: string }> = ({ k, fill, bg }) => {
  switch (k % 6) {
    case 0: return <circle cx={50} cy={50} r={46} fill={fill} />;
    case 1: return <path d="M0,100 A100,100 0 0 1 100,0 L100,100 Z" fill={fill} />;
    case 2: return <path d="M0,50 A50,50 0 0 1 100,50 Z" fill={fill} />;
    case 3: return <polygon points="0,100 50,0 100,100" fill={fill} />;
    case 4: return <><rect width={100} height={100} fill={fill} /><circle cx={50} cy={50} r={26} fill={bg} /></>;
    default: return <>{range(4).map((i) => <rect key={i} x={0} y={i * 25} width={100} height={12} fill={fill} />)}</>;
  }
};

// ---------------------------------------------------------------- grid: shape tiles turn 90° on every beat in a wave
const grid: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const n = 4, sz = W / n, rows = Math.ceil(H / sz);
  const C = cols(c);
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {range(n * rows).map((i) => {
          const x = i % n, y = Math.floor(i / n);
          const beat = Math.floor(c.k - (x + y) * 0.12);
          const turn = beat + EIO(Math.min(1, ((c.k - (x + y) * 0.12) % 1) * 2.5));
          return (
            <g key={i} transform={`translate(${x * sz + sz / 2},${y * sz + sz / 2}) rotate(${turn * 90 * (rnd(i) > 0.5 ? 1 : -1)}) translate(${-sz / 2},${-sz / 2}) scale(${sz / 100})`}>
              <rect width={100} height={100} fill={C[(i + 1) % 4] === c.P.bg ? C[2] : c.P.bg} />
              <Shape k={Math.floor(rnd(i, c.uses) * 6)} fill={C[(i + c.step) % 4]} bg={c.P.bg} />
            </g>
          );
        })}
      </svg>
      <AbsoluteFill style={center}>
        <div style={{ background: c.P.bg, padding: '20px 40px', transform: `scale(${mix(0.6, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={820} max={170} color={w.acc ? c.P.acc : c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- truchet: quarter-arc tiles flip in waves, the maze re-wires
const truchet: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const n = 7, sz = W / n, rows = Math.ceil(H / sz);
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {range(n * rows).map((i) => {
          const x = i % n, y = Math.floor(i / n);
          const d = Math.hypot(x - n / 2, y - rows / 2);
          const flips = Math.floor(c.k * 0.5 - d * 0.08 + rnd(i) * 0.5);
          const o = (flips + Math.floor(rnd(i, 3) * 2)) % 2;
          const anim = EIO(Math.min(1, ((c.k * 0.5 - d * 0.08 + rnd(i) * 0.5) % 1) * 3));
          return (
            <g key={i} transform={`translate(${x * sz + sz / 2},${y * sz + sz / 2}) rotate(${(o + anim) * 90}) translate(${-sz / 2},${-sz / 2})`}>
              <path d={`M${sz / 2},0 A${sz / 2},${sz / 2} 0 0 1 0,${sz / 2} M${sz},${sz / 2} A${sz / 2},${sz / 2} 0 0 0 ${sz / 2},${sz}`} fill="none" stroke={(x + y) % 5 === 0 ? c.P.acc : c.P.ink} strokeWidth={sz * 0.18} />
            </g>
          );
        })}
      </svg>
      <AbsoluteFill style={center}>
        <div style={{ width: 760, height: 760, borderRadius: '50%', background: c.P.acc, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${0.95 + 0.08 * c.kick})` }}>
          <Txt s={w.s} fam={c.F.x} weight={900} width={600} max={220} color={c.P.bg} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- poster: circle / bar / arc rearrange per state (spring morph)
const LAYOUTS = [
  [540, 640, 560, 120, 1300, 0, 300, 1500],
  [300, 1100, 420, 700, 400, 90, 820, 500],
  [780, 520, 680, 540, 1500, 45, 260, 1250],
  [540, 1200, 820, 200, 700, -30, 760, 380],
];
const poster: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const [cx, cy, cr, bx, by, ba, ax, ay] = morph(c.lt, c.steps, (k) => LAYOUTS[(k + c.uses) % LAYOUTS.length], { z: 0.5, f: 2.2 });
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <circle cx={cx} cy={cy} r={cr / 2 + 20 * c.kick} fill={c.P.acc} />
        <rect x={bx - 700} y={by - 60} width={1400} height={120} fill={c.P.ink} transform={`rotate(${ba},${bx},${by})`} />
        <path d={`M${ax - 220},${ay} A220,220 0 0 1 ${ax + 220},${ay} Z`} fill={c.P.sub} />
        {range(6).map((i) => <circle key={i} cx={120 + i * 40} cy={1780} r={12} fill={c.P.ink} />)}
      </svg>
      <div style={{ position: 'absolute', left: 70, top: 90, writingMode: 'vertical-rl', fontFamily: c.F.d, fontSize: 60, color: c.P.ink, letterSpacing: '0.2em' }}>{c.title.toUpperCase()}</div>
      <AbsoluteFill style={{ ...center, top: 'auto', bottom: 160, alignItems: 'flex-end', paddingRight: 70 }}>
        <div style={{ transform: `translateX(${(1 - sp(c.stepT, SNAPPY)) * 300}px)` }}><Txt s={w.s} fam={c.F.x} weight={900} width={760} max={230} color={w.acc ? c.P.acc : c.P.ink} align="right" /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- lips (drop): two arcs make a mouth that kisses on the kick
const lips: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const k = c.kick, open = 0.2 + 0.8 * c.e('low');
  const sc = mix(1.4, 1, sp(c.stepT, SLAM)) * (1 + 0.08 * k);
  return (
    <AbsoluteFill>
      {range(8).map((i) => <div key={i} style={{ position: 'absolute', left: W / 2 - 900 + i * 0, top: 860 - 900, width: 1800, height: 1800, borderRadius: '50%', border: `40px solid ${i % 2 ? c.P.acc : c.P.ink}`, transform: `scale(${((i + 1) / 8 + (c.k * 0.25) % (1 / 8))})`, opacity: 0.18 }} />)}
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <g transform={`translate(540,860) scale(${sc})`}>
          <path d={`M-330,0 Q-200,${-150 - 30 * k} -90,${-130} Q0,${-80} 0,-90 Q0,-80 90,-130 Q200,${-150 - 30 * k} 330,0 Q160,${-20 + 40 * open} 0,${-10 + 30 * open} Q-160,${-20 + 40 * open} -330,0 Z`} fill={c.P.acc} stroke={c.P.ink} strokeWidth={10} />
          <path d={`M-330,0 Q-160,${40 + 60 * open} 0,${40 + 60 * open} Q160,${40 + 60 * open} 330,0 Q200,${210 + 30 * k} 0,${220 + 30 * k} Q-200,${210 + 30 * k} -330,0 Z`} fill={c.P.acc} stroke={c.P.ink} strokeWidth={10} />
          <path d="M-200,120 Q-80,150 -20,140" stroke="rgba(255,255,255,0.6)" strokeWidth={16} fill="none" strokeLinecap="round" />
        </g>
      </svg>
      <AbsoluteFill style={{ ...center, top: 1250, bottom: 'auto', justifyContent: 'flex-start' }}>
        <Txt s={w.s} fam={c.F.x} weight={900} width={940} max={260} color={w.acc ? c.P.acc : c.P.ink} style={{ fontStyle: 'italic' }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- wait: the pie counts the beats down to the next state
const wait: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const left = Math.max(0, Math.ceil(c.dur / c.spb - c.k - 1e-6));
  const p = 1 - prog(c.lt, 0, c.dur, (x) => x);
  const r = 330;
  const a = p * Math.PI * 2;
  return (
    <AbsoluteFill>
      {range(5).map((i) => <div key={i} style={{ position: 'absolute', left: W / 2 + Math.cos(c.t + i * 1.25) * 430 - 40, top: 860 + Math.sin(c.t + i * 1.25) * 430 - 40, width: 80, height: 80, background: [c.P.acc, c.P.sub, c.P.ink][i % 3], borderRadius: i % 2 ? '50%' : 0, transform: `rotate(${c.t * 90}deg)` }} />)}
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <circle cx={540} cy={860} r={r} fill={c.P.sub} />
        <path d={`M540,860 L540,${860 - r} A${r},${r} 0 ${a > Math.PI ? 1 : 0} 1 ${540 + Math.sin(a) * r},${860 - Math.cos(a) * r} Z`} fill={c.P.acc} />
      </svg>
      <AbsoluteFill style={{ ...center, top: 860 - 200, bottom: 'auto', height: 400 }}><div style={{ fontFamily: c.F.d, fontSize: 260, color: c.P.bg, transform: `scale(${1 + 0.15 * c.kick})` }}>{left}</div></AbsoluteFill>
      <AbsoluteFill style={{ ...center, top: 1300, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.7, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={900} max={170} color={w.acc ? c.P.acc : c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <circle cx={540} cy={620} r={300 * sp(c.lt, SNAPPY)} fill={c.P.acc} />
        <rect x={0} y={900} width={W * prog(c.lt, 0.2, 0.8, EXPO)} height={40} fill={c.P.ink} />
      </svg>
      <AbsoluteFill style={{ ...center, top: 1000, bottom: 'auto', justifyContent: 'flex-start', gap: 30 }}>
        <Txt s={a} fam={c.F.x} weight={900} width={900} max={90} color={c.P.ink} style={{ fontStyle: 'italic' }} />
        <div style={{ opacity: prog(c.lt, 0.7, 1.1), background: c.P.ink, padding: '18px 44px' }}><Txt s={b} fam={c.F.d} width={680} max={46} color={c.P.bg} /></div>
        <div style={{ opacity: prog(c.lt, 1.1, 1.5) * 0.7 }}><Txt s={`${c.brand} · ${d}`} fam={c.F.t} weight={700} width={760} max={34} color={c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const bauhaus: World = { modes: { grid, truchet, poster, lips, wait, end }, punch: 1.2, shake: 1.3 };
void H;
