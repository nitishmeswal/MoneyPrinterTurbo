/* 08 · DANCE — Jamaican (Bam Bam). Character animation: rubber-hose dancers whose every limb moves on the beat,
 * six dance moves rotating per state, solo / crowd wave / mirror battle / speaker stack / "try not to dance".
 * Luckiest Guy + Fredoka on a turning sunburst. */
import React from 'react';
import { Ctx, EIO, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, Txt, W, at, center, cp, lerpC, range, rgba } from '../kit';
import type { World } from './types';

type Pose = { aL: number; aR: number; lL: number; lR: number; sq: number; lean: number; jump: number; head: number };
const ease = (x: number) => 0.5 - 0.5 * Math.cos(Math.PI * Math.max(0, Math.min(1, x)));
/** dance moves as continuous functions of beat position k */
const MOVES: ((k: number) => Pose)[] = [
  (k) => { const ph = k % 1, b = Math.floor(k); const s = ph < 0.25 ? 1 - ph / 0.25 : 0; return { aL: 0.6 + 0.3 * Math.sin(k * Math.PI), aR: -0.6 - 0.3 * Math.sin(k * Math.PI), lL: 0.15, lR: -0.15, sq: s, lean: 0.06 * (b % 2 ? 1 : -1), jump: 0, head: 0.1 * Math.sin(k * Math.PI) }; },
  (k) => { const u = ease(k % 1), b = Math.floor(k) % 2; const up = b ? u : 1 - u; return { aL: mix(0.4, 2.9, up), aR: -mix(0.4, 2.9, 1 - up), lL: 0.2, lR: -0.2, sq: 0.3 * (1 - (k % 1)), lean: 0.12 * (up - 0.5), jump: 0, head: 0.2 * (up - 0.5) }; },
  (k) => { const s = Math.sin(k * Math.PI); return { aL: 1.2 + 0.4 * s, aR: -1.2 + 0.4 * s, lL: 0.35 * Math.max(0, s), lR: -0.35 * Math.max(0, -s), sq: 0.2 * Math.abs(Math.cos(k * Math.PI)), lean: 0.2 * s, jump: 0, head: -0.15 * s }; },
  (k) => { const ph = k % 1; const j = Math.sin(Math.min(1, ph / 0.7) * Math.PI); return { aL: 2.7, aR: -2.7, lL: 0.6 * j, lR: -0.6 * j, sq: ph < 0.12 ? 1 - ph / 0.12 : 0, lean: 0, jump: j * 120, head: 0 }; },
  (k) => { const b = Math.floor(k) % 2, u = ease((k % 1) * 2); const p = b ? u : 1 - u; return { aL: mix(0.3, 0.5, p), aR: -mix(0.6, 2.6, p), lL: 0.25, lR: -0.05, sq: 0.2 * (1 - (k % 1)), lean: mix(-0.15, 0.15, p), jump: 0, head: mix(0.2, -0.2, p) }; },
  (k) => { const s = Math.sin(k * Math.PI * 2); return { aL: 1.5 + 0.6 * s, aR: -1.5 + 0.6 * s, lL: 0.3 + 0.25 * s, lR: -0.3 + 0.25 * s, sq: 0.15, lean: 0.1 * s, jump: 0, head: 0.25 * s }; },
];
const MOVE_NAMES = ['BOUNCE', 'WAVE', 'SIDE STEP', 'JUMP', 'POINT', 'TWIST'];

const Dancer: React.FC<{ x: number; y: number; s: number; pose: Pose; body: string; flip?: boolean; ink?: string }> = ({ x, y, s, pose, body, flip, ink = '#141414' }) => {
  const sq = pose.sq * 0.18;
  const by = -180 + sq * 40;
  const limb = (x0: number, y0: number, a: number, len: number, bend: number) => {
    const x1 = x0 + Math.sin(a) * len, y1 = y0 + Math.cos(a) * len;
    const mx = (x0 + x1) / 2 + Math.cos(a) * bend, my = (y0 + y1) / 2 - Math.sin(a) * bend;
    return { d: `M${x0},${y0} Q${mx},${my} ${x1},${y1}`, x1, y1 };
  };
  const aL = limb(-62, by - 50, pose.aL, 140, 30), aR = limb(62, by - 50, pose.aR, 140, -30);
  const lL = limb(-32, by + 85, pose.lL, 120, -20), lR = limb(32, by + 85, pose.lR, 120, 20);
  return (
    <g transform={`translate(${x},${y - pose.jump * s}) scale(${flip ? -s : s},${s}) rotate(${pose.lean * 57})`}>
      <ellipse cx={0} cy={6} rx={90} ry={16} fill="rgba(0,0,0,0.25)" transform={`translate(0,${pose.jump}) scale(${1 - pose.jump / 400},1)`} />
      {[lL, lR].map((l, i) => <g key={i}><path d={l.d} stroke={ink} strokeWidth={22} fill="none" strokeLinecap="round" /><ellipse cx={l.x1 + (i ? 22 : -22)} cy={l.y1 + 4} rx={42} ry={22} fill={ink} /></g>)}
      <ellipse cx={0} cy={by} rx={78 * (1 + sq)} ry={112 * (1 - sq)} fill={body} stroke={ink} strokeWidth={8} />
      <ellipse cx={0} cy={by + 40} rx={52 * (1 + sq)} ry={50 * (1 - sq)} fill="rgba(255,255,255,0.25)" />
      {[aL, aR].map((a, i) => <g key={i}><path d={a.d} stroke={ink} strokeWidth={18} fill="none" strokeLinecap="round" /><circle cx={a.x1} cy={a.y1} r={30} fill="#fff" stroke={ink} strokeWidth={7} /></g>)}
      <g transform={`translate(0,${by - 165}) rotate(${pose.head * 57})`}>
        <circle r={74} fill={body} stroke={ink} strokeWidth={8} />
        {[-26, 26].map((ex) => <g key={ex}><ellipse cx={ex} cy={-10} rx={16} ry={26} fill="#fff" stroke={ink} strokeWidth={5} /><ellipse cx={ex + 4} cy={-4} rx={8} ry={14} fill={ink} /></g>)}
        <path d="M-30,28 Q0,56 30,28" stroke={ink} strokeWidth={7} fill="none" strokeLinecap="round" />
      </g>
    </g>
  );
};

const Back: World['Back'] = ({ c }) => {
  const n = 18, rot = c.t * 8;
  const alt = lerpC(c.P.bg, '#ffffff', 0.18);
  return (
    <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
      <rect width={W} height={H} fill={c.P.bg} />
      <g transform={`translate(${W / 2},${H * 0.55}) rotate(${rot})`}>
        {range(n).map((i) => { const a0 = (i / n) * Math.PI * 2, a1 = ((i + 0.5) / n) * Math.PI * 2; return <path key={i} d={`M0,0 L${Math.cos(a0) * 2400},${Math.sin(a0) * 2400} L${Math.cos(a1) * 2400},${Math.sin(a1) * 2400} Z`} fill={alt} />; })}
      </g>
    </svg>
  );
};

const Burst: React.FC<{ c: Ctx; s: string; acc: boolean; y: number; size?: number }> = ({ c, s, acc, y, size = 900 }) => {
  const p = sp(c.stepT, { z: 0.3, f: 3 });
  const pts = range(28).map((i) => { const r = i % 2 ? 0.62 : 1; const a = (i / 28) * Math.PI * 2; return `${Math.cos(a) * r * size * 0.5},${Math.sin(a) * r * size * 0.36}`; }).join(' ');
  return (
    <div style={{ position: 'absolute', left: W / 2 - size / 2, top: y - size * 0.36, width: size, height: size * 0.72, transform: `scale(${p * (1 + 0.06 * c.kick)}) rotate(${-6 + 3 * Math.sin(c.t * 4)}deg)` }}>
      <svg width={size} height={size * 0.72} viewBox={`${-size / 2} ${-size * 0.36} ${size} ${size * 0.72}`} style={{ position: 'absolute' }}><polygon points={pts} fill={acc ? c.P.acc : '#fff'} stroke="#141414" strokeWidth={10} /></svg>
      <div style={{ ...center }}><Txt s={s} fam={c.F.d} width={size * 0.62} max={size * 0.24} color="#141414" style={{ WebkitTextStroke: '0px' }} /></div>
    </div>
  );
};

// ---------------------------------------------------------------- solo: one big dancer, a new move per state, BAM bursts
const solo: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const mv = (c.step + c.uses * 2) % MOVES.length;
  return (
    <AbsoluteFill>
      <Burst c={c} s={w.s} acc={w.acc} y={430} />
      <svg width={W} height={H} style={{ position: 'absolute' }}><Dancer x={W / 2} y={1700} s={1.75} pose={MOVES[mv](c.k)} body={c.P.acc === '#141414' ? '#ff8c42' : c.P.acc} /></svg>
      <div style={{ position: 'absolute', right: 60, bottom: 90, fontFamily: c.F.t, fontWeight: 700, fontSize: 40, color: '#141414', background: '#fff', border: '6px solid #141414', borderRadius: 40, padding: '8px 26px' }}>MOVE: {MOVE_NAMES[mv]}</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- crowd: rows of dancers, a wave runs through them
const crowd: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const mv = (c.step + 1) % MOVES.length;
  const bodies = [c.P.acc, c.P.sub, '#ff8c42', '#7cc6fe', '#f5efe1'];
  const rows = [{ y: 1080, s: 0.55, n: 6 }, { y: 1380, s: 0.72, n: 5 }, { y: 1760, s: 0.95, n: 4 }];
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {rows.map((r, ri) => range(r.n).map((i) => {
          const x = ((i + 0.5) / r.n) * W;
          return <Dancer key={`${ri}-${i}`} x={x} y={r.y} s={r.s} pose={MOVES[(mv + ri) % MOVES.length](c.k - i * 0.12 - ri * 0.25)} body={bodies[(i + ri * 2) % bodies.length]} flip={i % 2 === 1} />;
        }))}
      </svg>
      <AbsoluteFill style={{ ...center, top: 150, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ display: 'flex' }}>
          {w.s.split('').map((ch, i) => <span key={i} style={{ fontFamily: c.F.d, fontSize: Math.min(260, 1500 / Math.max(3, w.s.length)), color: i % 2 ? c.P.acc : '#141414', WebkitTextStroke: '8px #141414', paintOrder: 'stroke fill', display: 'inline-block', transform: `translateY(${Math.sin((c.k - i * 0.15) * Math.PI) * -40}px) rotate(${Math.sin((c.k + i) * Math.PI) * 8}deg)` }}>{ch === ' ' ? ' ' : ch}</span>)}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- mirror: a dance battle, the two halves trade moves
const mirror: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const lead = c.step % 2;
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 0, top: 0, width: W / 2, height: H, background: rgba(c.P.acc, lead ? 0.15 : 0.6) }} />
      <div style={{ position: 'absolute', left: W / 2, top: 0, width: W / 2, height: H, background: rgba(c.P.sub, lead ? 0.6 : 0.15) }} />
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <Dancer x={280} y={1500} s={lead ? 0.9 : 1.15} pose={MOVES[(c.step * 2) % 6](lead ? c.k * 0.5 : c.k)} body={c.P.acc} />
        <Dancer x={800} y={1500} s={lead ? 1.15 : 0.9} pose={MOVES[(c.step * 2 + 3) % 6](lead ? c.k : c.k * 0.5)} body={c.P.sub} flip />
      </svg>
      <AbsoluteFill style={{ ...center, top: 260, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(1.6, 1, sp(c.stepT, SNAPPY))}) rotate(-4deg)` }}><Txt s={w.s} fam={c.F.d} width={880} max={300} color="#fff" style={{ WebkitTextStroke: '12px #141414', paintOrder: 'stroke fill' }} /></div>
        <div style={{ fontFamily: c.F.d, fontSize: 90, color: '#141414', marginTop: 30 }}>VS</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- speaker: a sound-system stack pumps, the dancer on top
const speaker: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step)).s;
  const low = c.e('low');
  const Spk: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
    <g transform={`translate(${x},${y})`}>
      <rect x={-170 * s} y={-190 * s} width={340 * s} height={380 * s} rx={20} fill="#1d1d1d" stroke="#141414" strokeWidth={8} />
      {[-90, 80].map((cy, i) => <g key={i}><circle cx={0} cy={cy * s} r={(i ? 120 : 60) * s} fill="#333" /><circle cx={0} cy={cy * s} r={(i ? 120 : 60) * s * (0.55 + 0.18 * low + 0.1 * c.kick)} fill="#555" /><circle cx={0} cy={cy * s} r={(i ? 30 : 16) * s} fill={c.P.acc} /></g>)}
    </g>
  );
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <Spk x={190} y={1640} s={1} /><Spk x={190} y={1250} s={1} /><Spk x={890} y={1640} s={1} /><Spk x={890} y={1250} s={1} />
        <rect x={360} y={1440} width={360} height={400} fill="#262626" stroke="#141414" strokeWidth={8} />
        <Dancer x={W / 2} y={1440} s={0.95} pose={MOVES[(c.step + 2) % 6](c.k)} body={c.P.acc === '#141414' ? '#ff8c42' : c.P.acc} />
      </svg>
      <div style={{ position: 'absolute', left: -100, top: 330, width: W + 200, transform: 'rotate(-6deg)', background: '#141414', padding: '20px 0', overflow: 'hidden', whiteSpace: 'nowrap' }}>
        <div style={{ transform: `translateX(${-((c.t * 400) % 1200)}px)`, fontFamily: c.F.d, fontSize: 130, color: c.P.acc === '#141414' ? '#ffd23f' : c.P.acc }}>{range(8).map(() => `${w} ★ `).join('')}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- timer: TRY NOT TO DANCE — the dancer can't hold still
const timer: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const left = Math.max(0, c.dur - c.lt);
  const amt = prog(c.lt, 0, c.dur, (x) => x);
  const p = MOVES[3](c.k);
  const calm: Pose = { aL: 0.2, aR: -0.2, lL: 0.08, lR: -0.08, sq: 0, lean: 0, jump: 0, head: 0 };
  const pose: Pose = Object.fromEntries(Object.keys(calm).map((k) => [k, mix(calm[k as keyof Pose], p[k as keyof Pose], 0.15 + 0.85 * amt)])) as Pose;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ ...center, top: 160, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.6, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={900} max={250} color={w.acc ? c.P.acc : '#141414'} style={{ WebkitTextStroke: w.acc ? '10px #141414' : undefined, paintOrder: 'stroke fill' }} /></div>
        <div style={{ marginTop: 30, fontFamily: c.F.t, fontWeight: 700, fontSize: 120, color: '#fff', background: '#141414', borderRadius: 30, padding: '6px 40px' }}>0:{String(Math.ceil(left)).padStart(2, '0')}</div>
      </AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}><Dancer x={W / 2} y={1760} s={1.35} pose={pose} body={c.P.acc === '#141414' ? '#ff8c42' : c.P.acc} /></svg>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}><Dancer x={W / 2} y={1780} s={1.1} pose={MOVES[1](c.k)} body={c.P.acc === '#141414' ? '#ff8c42' : c.P.acc} /></svg>
      <AbsoluteFill style={{ ...center, top: 220, bottom: 'auto', justifyContent: 'flex-start', gap: 30 }}>
        <Txt s={a} fam={c.F.d} width={900} max={130} color="#141414" />
        <div style={{ opacity: prog(c.lt, 0.6, 1), background: '#141414', borderRadius: 50, padding: '18px 50px' }}><Txt s={b} fam={c.F.d} width={560} max={70} color="#fff" /></div>
        <div style={{ opacity: prog(c.lt, 1, 1.4) }}><Txt s={`${c.brand} · ${d}`} fam={c.F.t} weight={700} width={700} max={40} color="#141414" /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const dance: World = { Back, modes: { solo, crowd, mirror, speaker, timer, end }, punch: 1, flash: '#ffffff' };
void EIO;
