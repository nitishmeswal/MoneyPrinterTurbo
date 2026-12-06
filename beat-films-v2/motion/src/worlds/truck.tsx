/* 09 · TRUCK — Maruti. Indian truck-art: hand-painted panels with scalloped borders, flowers that spin, pom-pom
 * tassels that swing on the beat, a road rushing at one lane-stripe per beat, a chrome speedometer, chasing marquee
 * bulbs, HORN OK PLEASE. Yatra One (Devanagari) + Shrikhand, teal / maroon / marigold. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, W, at, center, cp, fitW, isIndic, range, rgba } from '../kit';
import type { World } from './types';

const PAL = ['#ffb703', '#e63946', '#0f7c6e', '#3a86ff', '#ff70a6', '#8ac926'];
/** painted lettering with a deep drop-shadow, Devanagari in Yatra, Latin in Shrikhand */
const Paint: React.FC<{ c: Ctx; s: string; width: number; max: number; color?: string; shadow?: string }> = ({ c, s, width, max, color = '#fff4d6', shadow = '#1a1a1a' }) => {
  const fam = isIndic(s) ? c.F.d : c.F.x;
  const fs = fitW(s, fam, width, max);
  const sh = range(10).map((i) => `${i + 1}px ${i + 1}px 0 ${shadow}`).join(', ');
  return <div style={{ fontFamily: fam, fontSize: fs, lineHeight: 1.1, color, textShadow: sh, WebkitTextStroke: `${Math.max(2, fs / 40)}px ${shadow}`, paintOrder: 'stroke fill', whiteSpace: 'pre', textAlign: 'center' }}>{s.split('|').join('\n')}</div>;
};
const Flower: React.FC<{ x: number; y: number; r: number; rot: number; col: string }> = ({ x, y, r, rot, col }) => (
  <g transform={`translate(${x},${y}) rotate(${rot})`}>
    {range(8).map((i) => <ellipse key={i} cx={0} cy={-r * 0.6} rx={r * 0.28} ry={r * 0.5} fill={col} stroke="#1a1a1a" strokeWidth={3} transform={`rotate(${i * 45})`} />)}
    <circle r={r * 0.3} fill="#ffb703" stroke="#1a1a1a" strokeWidth={3} />
  </g>
);
const Scallop: React.FC<{ y: number; flip?: boolean; c: Ctx }> = ({ y, flip }) => (
  <g transform={`translate(0,${y}) scale(1,${flip ? -1 : 1})`}>
    {range(19).map((i) => <circle key={i} cx={i * 60} cy={0} r={34} fill={PAL[i % PAL.length]} stroke="#1a1a1a" strokeWidth={4} />)}
    <rect x={0} y={-6} width={W} height={12} fill="#1a1a1a" />
  </g>
);
const Tassels: React.FC<{ c: Ctx; y: number }> = ({ c, y }) => (
  <g>
    <line x1={0} x2={W} y1={y} y2={y} stroke="#1a1a1a" strokeWidth={6} />
    {range(12).map((i) => {
      const sw = Math.sin((c.k + i * 0.08) * Math.PI) * 22 * (0.6 + c.tier * 0.2);
      return (
        <g key={i} transform={`translate(${45 + i * 90},${y}) rotate(${sw})`}>
          <line x1={0} y1={0} x2={0} y2={70} stroke="#1a1a1a" strokeWidth={4} />
          <circle cx={0} cy={92} r={26} fill={PAL[(i * 2) % PAL.length]} stroke="#1a1a1a" strokeWidth={4} />
          <path d="M-14,112 L-18,150 M0,116 L0,156 M14,112 L18,150" stroke={PAL[(i * 2 + 1) % PAL.length]} strokeWidth={6} />
        </g>
      );
    })}
  </g>
);
const Frame: React.FC<{ c: Ctx }> = ({ c }) => (
  <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
    <Scallop y={40} c={c} />
    <Scallop y={H - 40} flip c={c} />
    <Flower x={110} y={170} r={70} rot={c.t * 60} col="#ff70a6" />
    <Flower x={W - 110} y={170} r={70} rot={-c.t * 60} col="#3a86ff" />
  </svg>
);

// ---------------------------------------------------------------- road: a lane stripe rushes past on every beat
const road: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const hz = 760;
  const z = (d: number) => hz + (H - hz) * Math.pow(d, 2.2);
  return (
    <AbsoluteFill>
      <svg width={W} height={H}>
        <defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3a1450" /><stop offset="0.6" stopColor="#e63946" /><stop offset="1" stopColor="#ffb703" /></linearGradient></defs>
        <rect width={W} height={hz} fill="url(#sky)" />
        <circle cx={W / 2} cy={hz - 40} r={190} fill="#ffd166" />
        <path d={`M0,${hz} L120,${hz - 70} L260,${hz - 30} L420,${hz - 110} L600,${hz - 40} L760,${hz - 90} L920,${hz - 30} L${W},${hz - 60} L${W},${hz} Z`} fill="#1a1a1a" />
        <rect y={hz} width={W} height={H - hz} fill="#3b2f2a" />
        <polygon points={`${W / 2 - 30},${hz} ${W / 2 + 30},${hz} ${W + 300},${H} ${-300},${H}`} fill="#2a2a2a" />
        {range(14).map((i) => {
          const d0 = ((i + (c.k % 1)) / 14), d1 = d0 + 0.035;
          const y0 = z(d0), y1 = z(Math.min(1, d1));
          const hw0 = 4 + 60 * Math.pow(d0, 2.2), hw1 = 4 + 60 * Math.pow(d1, 2.2);
          return <polygon key={i} points={`${W / 2 - hw0},${y0} ${W / 2 + hw0},${y0} ${W / 2 + hw1},${y1} ${W / 2 - hw1},${y1}`} fill="#fff4d6" />;
        })}
        {range(6).map((i) => {
          const d = ((i / 6 + (c.k / 4) % 1) % 1);
          const y = z(d), xo = 60 + 700 * Math.pow(d, 2.2);
          const h = 30 + 600 * Math.pow(d, 2.2);
          return <g key={i}>{[-1, 1].map((sd) => <g key={sd}><rect x={W / 2 + sd * xo - 6 * (1 + d * 3)} y={y - h} width={12 * (1 + d * 3)} height={h} fill="#1a1a1a" /><circle cx={W / 2 + sd * xo} cy={y - h} r={14 * (1 + d * 3)} fill="#ffd166" /></g>)}</g>;
        })}
      </svg>
      <Frame c={c} />
      <AbsoluteFill style={{ ...center, top: 230, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(1.5, 1, sp(c.stepT, SLAM))}) rotate(-3deg)` }}><Paint c={c} s={w.s} width={920} max={220} color={w.acc ? '#ffb703' : '#fff4d6'} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- panel: a hand-painted panel, tassels swing on the beat
const panel: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const s = sp(c.stepT, { z: 0.35, f: 3 });
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', inset: 0, background: `repeating-linear-gradient(90deg, ${c.P.bg} 0 90px, ${rgba(c.P.acc, 0.22)} 90px 180px)` }} />
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <rect x={90} y={420} width={W - 180} height={860} rx={60} fill={c.P.sub} stroke="#1a1a1a" strokeWidth={12} />
        <rect x={125} y={455} width={W - 250} height={790} rx={40} fill="none" stroke="#ffb703" strokeWidth={8} strokeDasharray="30 14" />
        {[[160, 490], [W - 160, 490], [160, 1210], [W - 160, 1210]].map(([x, y], i) => <Flower key={i} x={x} y={y} r={56} rot={c.t * 90 * (i % 2 ? -1 : 1) + c.kick * 30} col={PAL[(i + 1) % PAL.length]} />)}
        <Tassels c={c} y={1320} />
      </svg>
      <Frame c={c} />
      <AbsoluteFill style={{ ...center, top: 420, bottom: 'auto', height: 860, justifyContent: 'center' }}>
        <div style={{ transform: `scale(${mix(0.5, 1, s)}) rotate(${(1 - s) * -12}deg)` }}><Paint c={c} s={w.s} width={780} max={300} color={w.acc ? '#ffb703' : '#fff4d6'} /></div>
      </AbsoluteFill>
      <div style={{ ...center, top: 'auto', bottom: 170 }}><Paint c={c} s="HORN OK PLEASE" width={760} max={90} color="#ffb703" /></div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- speedo: a chrome dashboard dial, the needle jumps per beat
const speedo: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const v = Math.min(1, 0.25 + 0.6 * c.e('rms') + 0.2 * c.kick + 0.05 * c.tier);
  const ang = -225 + 270 * v;
  return (
    <AbsoluteFill>
      <Frame c={c} />
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <defs><radialGradient id="chrome"><stop offset="0.8" stopColor="#ddd" /><stop offset="0.9" stopColor="#777" /><stop offset="1" stopColor="#fff" /></radialGradient></defs>
        <g transform="translate(540,920)">
          <circle r={430} fill="url(#chrome)" stroke="#1a1a1a" strokeWidth={10} />
          <circle r={380} fill="#101418" />
          {range(19).map((i) => {
            const a = ((-225 + i * 15) * Math.PI) / 180;
            const big = i % 2 === 0;
            return <g key={i}><line x1={Math.cos(a) * (big ? 300 : 330)} y1={Math.sin(a) * (big ? 300 : 330)} x2={Math.cos(a) * 365} y2={Math.sin(a) * 365} stroke={i > 14 ? '#e63946' : '#fff4d6'} strokeWidth={big ? 10 : 5} />{big ? <text x={Math.cos(a) * 250} y={Math.sin(a) * 250 + 18} textAnchor="middle" fontFamily={c.F.x} fontSize={46} fill="#fff4d6">{i * 10}</text> : null}</g>;
          })}
          <g transform={`rotate(${ang + 90})`}><polygon points="-14,0 14,0 0,-340" fill="#ffb703" stroke="#1a1a1a" strokeWidth={3} /></g>
          <circle r={46} fill="#e63946" stroke="#1a1a1a" strokeWidth={6} />
          <text y={190} textAnchor="middle" fontFamily={c.F.x} fontSize={60} fill="#ffb703">KM/H</text>
        </g>
      </svg>
      <AbsoluteFill style={{ ...center, top: 1420, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.6, 1, sp(c.stepT, SNAPPY))})` }}><Paint c={c} s={w.s} width={900} max={200} color={w.acc ? '#ffb703' : '#fff4d6'} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- lights: marquee bulbs chase around the sign on the beat
const lights: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const bulbs: [number, number][] = [];
  const x0 = 110, y0 = 400, x1 = W - 110, y1 = 1360, n = 12, m = 20;
  for (let i = 0; i < n; i++) bulbs.push([x0 + ((x1 - x0) * i) / n, y0]);
  for (let i = 0; i < m; i++) bulbs.push([x1, y0 + ((y1 - y0) * i) / m]);
  for (let i = 0; i < n; i++) bulbs.push([x1 - ((x1 - x0) * i) / n, y1]);
  for (let i = 0; i < m; i++) bulbs.push([x0, y1 - ((y1 - y0) * i) / m]);
  const chase = Math.floor(c.k * 2);
  return (
    <AbsoluteFill>
      <Frame c={c} />
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <rect x={x0} y={y0} width={x1 - x0} height={y1 - y0} rx={30} fill="#1a1a1a" stroke="#ffb703" strokeWidth={10} />
        {bulbs.map(([x, y], i) => { const on = (i + chase) % 3 === 0; return <circle key={i} cx={x} cy={y} r={20} fill={on ? '#fff1a8' : '#7a5a1a'} style={{ filter: on ? 'drop-shadow(0 0 14px #ffd166)' : undefined }} />; })}
      </svg>
      <AbsoluteFill style={{ ...center, top: y0, bottom: 'auto', height: y1 - y0 }}>
        <div style={{ transform: `translateY(${(1 - sp(c.stepT, SNAPPY)) * -80}px)`, opacity: prog(c.stepT, 0, 0.1) }}><Paint c={c} s={w.s} width={760} max={260} color={w.acc ? '#ffb703' : '#fff4d6'} shadow="#e63946" /></div>
      </AbsoluteFill>
      <div style={{ ...center, top: 'auto', bottom: 230 }}><Paint c={c} s="जय हो · HORN OK PLEASE" width={860} max={80} color="#fff4d6" /></div>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill>
      <Frame c={c} />
      <svg width={W} height={H} style={{ position: 'absolute' }}><Tassels c={c} y={300} /></svg>
      <AbsoluteFill style={{ ...center, gap: 40 }}>
        <div style={{ transform: `scale(${mix(0.6, 1, sp(c.lt, SNAPPY))})` }}><Paint c={c} s={a} width={880} max={140} color="#ffb703" /></div>
        <div style={{ opacity: prog(c.lt, 0.6, 1) }}><Paint c={c} s={b} width={800} max={80} /></div>
        <div style={{ opacity: prog(c.lt, 1, 1.4) }}><Paint c={c} s={`${c.brand} · ${d}`} width={760} max={54} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const truck: World = { modes: { road, panel, speedo, lights, end }, punch: 1.1, flash: '#ffd166' };
void EIO; void EXPO;
