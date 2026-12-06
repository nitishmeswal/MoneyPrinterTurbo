/* 20 · TRACK — Victory Lap Five. The race itself: a stadium oval seen from above with runners lapping it (one lap
 * per 4 bars) and the route checkpoints, a stopwatch whose hand jumps on every beat, photo-finish slit-scan
 * streaks, a low lane-level speed rush, an LED splits board. Teko + Big Shoulders, tartan red / cobalt. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, Txt, W, at, center, cp, range, rgba, rnd } from '../kit';
import type { World } from './types';

const TARTAN = '#c8432b';
/** point on a stadium oval of straight length L and radius R, u in [0,1) */
const oval = (u: number, L: number, R: number): [number, number] => {
  const per = 2 * L + 2 * Math.PI * R;
  let d = (((u % 1) + 1) % 1) * per;
  if (d < L) return [R, -L / 2 + d];
  d -= L;
  if (d < Math.PI * R) { const a = d / R; return [R * Math.cos(a), L / 2 + R * Math.sin(a)]; }
  d -= Math.PI * R;
  if (d < L) return [-R, L / 2 - d];
  d -= L;
  const a = Math.PI + d / R;
  return [R * Math.cos(a), -L / 2 + R * Math.sin(a)];
};

// ---------------------------------------------------------------- lanes: top-down oval, runners lap, a checkpoint per state
const lanes: World['modes'][string] = ({ c }) => {
  const cps = c.copy.map((x) => cp(x).s);
  const at0 = c.step % cps.length;
  const cur = cps[at0];
  const L = 760, R0 = 230;
  const lap = c.k / 16;
  return (
    <AbsoluteFill style={{ background: '#2f7a3a' }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <g transform={`translate(540,880)`}>
          <path d={range(201).map((i) => { const [x, y] = oval(i / 200, L, R0 + 8 * 34); return `${i ? 'L' : 'M'}${x},${y}`; }).join(' ') + 'Z'} fill={TARTAN} />
          <path d={range(201).map((i) => { const [x, y] = oval(i / 200, L, R0 - 10); return `${i ? 'L' : 'M'}${x},${y}`; }).join(' ') + 'Z'} fill="#3d8f48" />
          {range(9).map((ln) => <path key={ln} d={range(201).map((i) => { const [x, y] = oval(i / 200, L, R0 + ln * 34); return `${i ? 'L' : 'M'}${x},${y}`; }).join(' ') + 'Z'} fill="none" stroke="#fff" strokeWidth={3} />)}
          <line x1={R0} x2={R0 + 8 * 34} y1={0} y2={0} stroke="#fff" strokeWidth={10} />
          {range(8).map((ln) => {
            const u = lap * (1 + ln * 0.015) + rnd(ln) * 0.02 + 0.25 * c.kick * 0.01;
            const [x, y] = oval(u, L, R0 + 17 + ln * 34);
            return <circle key={ln} cx={x} cy={y} r={14} fill={ln === 3 ? '#ffdd00' : ['#1238ff', '#fff', '#0b0b0b'][ln % 3]} stroke="#000" strokeWidth={3} />;
          })}
          {cps.map((_, k) => { const [x, y] = oval(k / cps.length, L, R0 + 8 * 34 + 40); return <circle key={k} cx={x} cy={y} r={k === at0 ? 20 + 8 * c.kick : k < at0 ? 14 : 8} fill={k <= at0 ? '#ffdd00' : 'rgba(255,255,255,0.4)'} />; })}
        </g>
      </svg>
      <div style={{ position: 'absolute', left: 60, top: 140, fontFamily: c.F.t, fontWeight: 900, fontSize: 60, color: '#fff' }}>LAP {Math.floor(lap) + 1}</div>
      <AbsoluteFill style={center}><div style={{ transform: `scale(${mix(0.6, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={cur} fam={c.F.d} weight={700} width={360} max={160} color="#fff" /></div></AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- stopwatch: the hand jumps a notch on every beat
const stopwatch: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const beat = Math.floor(Math.max(0, c.k)) + EIO(Math.min(1, c.ph * 5));
  const ang = beat * 6;
  const tms = c.t;
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <g transform="translate(540,820)">
          <rect x={-60} y={-560} width={120} height={90} rx={20} fill="#cfcfcf" stroke="#111" strokeWidth={8} />
          <rect x={-120} y={-500} width={240} height={50} rx={20} fill="#9a9a9a" stroke="#111" strokeWidth={8} transform={`translate(0,${c.kick * 14})`} />
          <circle r={430} fill="#e8e8e8" stroke="#111" strokeWidth={14} />
          <circle r={380} fill="#fff" />
          {range(60).map((i) => <line key={i} x1={0} y1={-370} x2={0} y2={i % 5 ? -345 : -310} stroke={i % 5 ? '#555' : '#111'} strokeWidth={i % 5 ? 4 : 10} transform={`rotate(${i * 6})`} />)}
          {range(12).map((i) => { const a = ((i * 30 - 90) * Math.PI) / 180; return <text key={i} x={Math.cos(a) * 260} y={Math.sin(a) * 260 + 22} textAnchor="middle" fontFamily={c.F.d} fontWeight={900} fontSize={64} fill="#111">{i * 5 || 60}</text>; })}
          <path d={`M0,0 L0,-360`} stroke={c.P.acc === '#0b0b0b' ? '#c8432b' : c.P.acc} strokeWidth={10} strokeLinecap="round" transform={`rotate(${ang})`} />
          <circle r={26} fill="#111" />
        </g>
      </svg>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1320, textAlign: 'center', fontFamily: c.F.m, fontSize: 64, color: c.P.ink }}>{String(Math.floor(tms / 60)).padStart(2, '0')}:{(tms % 60).toFixed(2).padStart(5, '0')}</div>
      <AbsoluteFill style={{ ...center, top: 1430, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.8, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={900} max={200} color={c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- finish (drop): photo-finish slit-scan, the word crosses the line
const finish: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const s = sp(c.stepT, SLAM);
  return (
    <AbsoluteFill style={{ background: '#0b0b0b' }}>
      {range(60).map((i) => {
        const y = (i / 60) * H;
        const col = ['#c8432b', '#1238ff', '#ffdd00', '#ffffff', '#0b0b0b', '#3d8f48'][Math.floor(rnd(i, c.step) * 6)];
        return <div key={i} style={{ position: 'absolute', left: 0, top: y, width: W, height: H / 60 + 1, background: `linear-gradient(90deg, transparent ${rnd(i, 2) * 30}%, ${col} ${30 + rnd(i, 3) * 30}%, ${rgba(col.length === 7 ? col : '#ffffff', 0.2)} 100%)`, transform: `translateX(${(rnd(i, 4) - 0.5) * 200 + c.kick * 60 * (i % 2 ? 1 : -1)}px)` }} />;
      })}
      <div style={{ position: 'absolute', left: W * 0.72, top: 0, width: 14, height: H, background: '#fff', boxShadow: '0 0 30px #fff' }} />
      <div style={{ position: 'absolute', left: 0, bottom: 60, width: W, height: 70, background: '#fff', display: 'flex' }}>{range(40).map((i) => <div key={i} style={{ flex: 1, borderRight: '3px solid #000', height: i % 5 ? 30 : 70 }} />)}</div>
      <AbsoluteFill style={center}>
        <div style={{ transform: `translateX(${(1 - s) * -900}px) skewX(-14deg)` }}><Txt s={w.s} fam={c.F.d} weight={700} width={960} max={400} color="#fff" style={{ fontStyle: 'italic', textShadow: '-40px 0 0 rgba(255,255,255,0.25), -80px 0 0 rgba(255,255,255,0.1)' }} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- streak: lane-level speed, white lines rush past
const streak: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const hz = 700;
  const speed = c.t * (6 + 4 * c.tier);
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, #0e1a3a, #1238ff 60%, #0b0b0b ${(hz / H) * 100}%, ${TARTAN} ${(hz / H) * 100 + 0.1}%)` }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {range(9).map((ln) => { const xb = -900 + ln * 360; return <line key={ln} x1={W / 2 + (ln - 4) * 20} y1={hz} x2={xb} y2={H} stroke="#fff" strokeWidth={8} />; })}
        {range(12).map((i) => { const z = ((i / 12 + speed * 0.1) % 1); const y = hz + (H - hz) * z * z; return <rect key={i} x={0} y={y} width={W} height={4 + 20 * z * z} fill="rgba(255,255,255,0.25)" />; })}
        {range(30).map((i) => { const y = rnd(i) * hz, x = W - ((c.t * 3000 + rnd(i, 2) * 4000) % 4000); return <rect key={i} x={x} y={y} width={500 + 400 * rnd(i, 3)} height={4} fill="rgba(255,255,255,0.6)" />; })}
      </svg>
      <AbsoluteFill style={{ ...center, top: 200, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `translateX(${(1 - sp(c.stepT, SNAPPY)) * 600}px) skewX(-12deg) scale(${1 + 0.05 * c.kick})` }}><Txt s={w.s} fam={c.F.d} weight={700} width={940} max={330} color={w.acc ? '#ffdd00' : '#fff'} style={{ fontStyle: 'italic' }} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- splits: the LED board rolls in a split per state
const splits: World['modes'][string] = ({ c }) => {
  const rows = c.copy.map((r) => r.split('|'));
  const shown = Math.min(rows.length, c.step + 1);
  return (
    <AbsoluteFill style={{ background: '#050505' }}>
      <div style={{ position: 'absolute', left: 60, right: 60, top: 220, padding: 40, background: '#0d0d0d', border: '8px solid #222', borderRadius: 20 }}>
        <div style={{ fontFamily: c.F.d, fontWeight: 900, fontSize: 90, color: '#ffdd00', letterSpacing: '0.1em', textAlign: 'center', textShadow: '0 0 20px rgba(255,221,0,0.6)' }}>{c.brand} · SPLITS</div>
        {rows.slice(0, shown).map((r, i) => {
          const tau = i === shown - 1 ? c.stepT : 9;
          const roll = prog(tau, 0, 0.35, EXPO);
          return (
            <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', borderTop: '3px dashed #333', padding: '30px 0', fontFamily: c.F.m, color: '#ff7a1a', textShadow: '0 0 14px rgba(255,122,26,0.7)', opacity: roll, transform: `rotateX(${(1 - roll) * 90}deg)` }}>
              <div style={{ fontSize: 40 }}>{(r[1] ?? '').toUpperCase()}</div>
              <div style={{ fontFamily: c.F.d, fontWeight: 900, fontSize: 84, color: '#fff' }}>{r[2]}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <div style={{ position: 'absolute', left: 0, top: 700, width: W * prog(c.lt, 0, 1, EXPO), height: 30, background: '#fff' }} />
      <AbsoluteFill style={{ ...center, gap: 30 }}>
        <Txt s={c.brand} fam={c.F.d} weight={700} width={900} max={240} color={c.P.ink} style={{ fontStyle: 'italic' }} />
        <div style={{ opacity: prog(c.lt, 0.6, 1) }}><Txt s={a} fam={c.F.t} weight={900} width={880} max={74} color={c.P.ink} /></div>
        <div style={{ opacity: prog(c.lt, 1, 1.4), background: c.P.ink, padding: '14px 44px' }}><Txt s={b} fam={c.F.d} weight={700} width={520} max={70} color={c.P.bg} /></div>
        <div style={{ opacity: prog(c.lt, 1.4, 1.8) * 0.7 }}><Txt s={d} fam={c.F.m} width={380} max={34} color={c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const track: World = { modes: { lanes, stopwatch, finish, streak, splits, end }, punch: 1, flash: '#ffffff' };
void H; void ({} as Ctx);
