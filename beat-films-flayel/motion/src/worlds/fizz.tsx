/* 13 · FIZZ — Raw. An energy-drink product world in liquid: a can that spins (its label scrolls round a shaded
 * cylinder) with ice and bubbles, carbonation rising faster as the mix gets louder, the screen filling with drink,
 * crown splashes on the drops, a nutrition label that prints itself. Bungee + Inter, black + electric lime. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, Cv, H, Txt, W, at, center, cp, flexC, range, rgba, rnd } from '../kit';
import type { World } from './types';

const LIME = '#b6ff2e';
const Can: React.FC<{ c: Ctx; x: number; y: number; w: number; spin: number; tilt?: number }> = ({ c, x, y, w, spin, tilt = 0 }) => {
  const h = w * 1.9;
  return (
    <div style={{ position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: h, transform: `rotate(${tilt}deg)` }}>
      <div style={{ position: 'absolute', left: 0, top: w * 0.08, width: w, height: h - w * 0.16, borderRadius: w * 0.08, overflow: 'hidden', background: '#0d0d0d' }}>
        <div style={{ position: 'absolute', inset: 0, backgroundImage: `repeating-linear-gradient(90deg, ${LIME} 0 ${w * 0.5}px, #0d0d0d ${w * 0.5}px ${w * 0.62}px, ${LIME} ${w * 0.62}px ${w * 0.7}px, #0d0d0d ${w * 0.7}px ${w * 1.5}px)`, backgroundPosition: `${-spin * w * 1.5}px 0` }} />
        <div style={{ position: 'absolute', left: 0, right: 0, top: '30%', textAlign: 'center', fontFamily: c.F.d, fontSize: w * 0.34, color: '#0d0d0d', transform: `translateX(${(((spin % 1) + 1) % 1 - 0.5) * -w * 1.2}px) scaleX(${0.6 + 0.4 * Math.cos((((spin % 1) + 1) % 1 - 0.5) * Math.PI)})`, opacity: Math.cos((((spin % 1) + 1) % 1 - 0.5) * Math.PI) }}>{c.brand}</div>
        <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(90deg, rgba(0,0,0,0.65), rgba(255,255,255,0.35) 28%, rgba(255,255,255,0.05) 45%, rgba(0,0,0,0.2) 70%, rgba(0,0,0,0.75))' }} />
      </div>
      <div style={{ position: 'absolute', left: w * 0.06, top: 0, width: w * 0.88, height: w * 0.2, borderRadius: '50%', background: 'linear-gradient(180deg, #e8e8e8, #8a8a8a)', border: '3px solid #555' }} />
      <div style={{ position: 'absolute', left: w * 0.06, bottom: 0, width: w * 0.88, height: w * 0.2, borderRadius: '50%', background: '#6a6a6a' }} />
      {range(14).map((i) => <div key={i} style={{ position: 'absolute', left: w * (0.1 + rnd(i) * 0.8), top: h * (0.15 + rnd(i, 2) * 0.75), width: 10, height: 14, borderRadius: '50%', background: 'rgba(255,255,255,0.7)' }} />)}
    </div>
  );
};
const Bubbles: React.FC<{ c: Ctx; n: number; top?: number; speed?: number }> = ({ c, n, top = 0, speed = 1 }) => (
  <Cv draw={(g) => {
    const v = (180 + 500 * c.e('rms')) * speed;
    for (let i = 0; i < n; i++) {
      const r = 4 + 18 * rnd(i, 1) ** 2;
      const y = H - ((c.t * v * (0.5 + rnd(i, 2)) + rnd(i, 3) * H) % (H - top)) ;
      const x = rnd(i, 4) * W + Math.sin(c.t * 3 + i) * 10;
      g.strokeStyle = 'rgba(255,255,255,0.55)'; g.lineWidth = 2;
      g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke();
      g.fillStyle = 'rgba(255,255,255,0.7)'; g.beginPath(); g.arc(x - r * 0.35, y - r * 0.35, r * 0.25, 0, 7); g.fill();
    }
  }} />
);
const Ice: React.FC<{ c: Ctx; n: number }> = ({ c, n }) => (
  <>{range(n).map((i) => {
    const x = 120 + rnd(i, 7) * 840, y = 300 + rnd(i, 8) * 1300 + Math.sin(c.t + i) * 30;
    return <div key={i} style={{ position: 'absolute', left: x, top: y, width: 150, height: 150, borderRadius: 26, background: 'linear-gradient(135deg, rgba(255,255,255,0.55), rgba(180,255,240,0.12))', border: '2px solid rgba(255,255,255,0.6)', transform: `rotate(${c.t * 20 * (i % 2 ? 1 : -1) + i * 40}deg) scale(${0.6 + 0.6 * rnd(i, 9)})` }} />;
  })}</>
);

// ---------------------------------------------------------------- can: the hero can spins a quarter per beat, specs below
const can: World['modes'][string] = ({ c }) => {
  const spec = cp(at(c.copy, c.step)).s;
  const spin = Math.floor(c.k) * 0.25 + EIO(Math.min(1, c.ph * 2)) * 0.25 + c.t * 0.05;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 40%, ${rgba(LIME, 0.25)}, ${c.P.bg} 65%)` }}>
      <Ice c={c} n={5} />
      <Bubbles c={c} n={60} />
      <Can c={c} x={W / 2} y={820} w={380} spin={spin} tilt={Math.sin(c.t * 0.8) * 6} />
      <AbsoluteFill style={{ ...center, top: 1400, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ opacity: prog(c.stepT, 0, 0.12), transform: `translateY(${(1 - sp(c.stepT, SNAPPY)) * 50}px)` }}><Txt s={spec} fam={c.F.d} width={940} max={110} color={c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- bubbles: carbonation, a giant bubble carries the word and pops
const bubbles: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const life = c.stepT / (c.spb * c.rate);
  const pop = life > 0.88;
  const r = 380 * sp(c.stepT, { z: 0.4, f: 2 });
  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${c.P.bg}, ${rgba(LIME, 0.3)})` }}>
      <Bubbles c={c} n={140} speed={1.4} />
      {!pop ? (
        <div style={{ position: 'absolute', left: W / 2 - r, top: 900 - r - life * 200, width: r * 2, height: r * 2, borderRadius: '50%', border: '6px solid rgba(255,255,255,0.75)', background: 'radial-gradient(circle at 35% 30%, rgba(255,255,255,0.4), rgba(182,255,46,0.1) 40%, rgba(0,0,0,0) 70%)', ...flexC }}>
          <Txt s={w.s} fam={c.F.d} width={r * 1.4} max={200} color={c.P.ink} />
        </div>
      ) : (
        <svg width={W} height={H} style={{ position: 'absolute' }}>{range(16).map((i) => { const a = (i / 16) * 7, d = 380 + (life - 0.88) * 2000; return <circle key={i} cx={W / 2 + Math.cos(a) * d} cy={700 + Math.sin(a) * d} r={10} fill="#fff" />; })}</svg>
      )}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- pour: the screen fills with drink, one level per state
const pour: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const lvl = (c.step + sp(c.stepT, { z: 0.5, f: 1.4 })) / c.nSteps;
  const y = H - lvl * (H - 300);
  const amp = 30 + 50 * c.kick;
  const wave = range(41).map((i) => `${(i / 40) * W},${y + Math.sin(i * 0.5 + c.t * 5) * amp * 0.5 + Math.sin(i * 0.23 - c.t * 3) * amp * 0.5}`).join(' L');
  return (
    <AbsoluteFill style={{ background: '#0b0b0b' }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <defs><linearGradient id="drk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={LIME} /><stop offset="1" stopColor="#3a8a00" /></linearGradient></defs>
        <rect x={W / 2 - 40} y={0} width={80} height={y} fill={rgba(LIME, 0.85)} />
        <path d={`M0,${H} L${wave} L${W},${H} Z`} fill="url(#drk)" />
      </svg>
      <div style={{ position: 'absolute', left: 0, top: y, width: W, height: H - y, overflow: 'hidden' }}><Bubbles c={c} n={70} top={0} /></div>
      <AbsoluteFill style={{ ...center, top: Math.max(220, y - 380), bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.7, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={900} max={260} color="#f4fff0" /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- splash (drop): a crown splash per state, droplets fly
const splash: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const tt = c.stepT;
  const crown = sp(tt, { z: 0.35, f: 2.2 });
  // a crown splash: a ring of fat spikes leaning outwards, a droplet on each tip, a jet in the middle
  const spikes = range(9).map((i) => {
    const a = Math.PI + ((i + 0.5) / 9) * Math.PI;
    const r = 260 + 160 * crown;
    const hgt = (220 + 260 * rnd(i, c.step)) * crown * Math.max(0, 1 - tt * 0.5);
    return { x: W / 2 + Math.cos(a) * r, y: 1420 + Math.sin(a) * 70, h: hgt, lean: Math.cos(a) * 90 };
  });
  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 70%, ${rgba(LIME, 0.45)}, ${c.P.bg} 60%)` }}>
      <Cv draw={(g) => {
        for (let i = 0; i < 70; i++) {
          const a = -Math.PI * (0.1 + 0.8 * rnd(i, c.step)), v = 900 + 1300 * rnd(i, 3);
          const x = W / 2 + Math.cos(a) * v * tt, y = 1380 + Math.sin(a) * v * tt + 1600 * tt * tt;
          if (y > H + 40) continue;
          g.fillStyle = i % 4 ? LIME : '#fff';
          g.beginPath(); g.ellipse(x, y, 10 + 12 * rnd(i, 4), 14 + 18 * rnd(i, 5), a, 0, 7); g.fill();
        }
      }} />
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <ellipse cx={W / 2} cy={1420} rx={520} ry={110} fill="#3a8a00" />
        <ellipse cx={W / 2} cy={1420} rx={300 + 160 * crown} ry={80} fill="none" stroke={LIME} strokeWidth={50} />
        {spikes.map((s, i) => <path key={i} d={`M${s.x - 45},${s.y} Q${s.x - 30 + s.lean * 0.3},${s.y - s.h * 0.6} ${s.x + s.lean},${s.y - s.h} Q${s.x + 30 + s.lean * 0.3},${s.y - s.h * 0.6} ${s.x + 45},${s.y} Z`} fill={LIME} stroke="#2a6400" strokeWidth={4} />)}
        {spikes.map((s, i) => <circle key={`d${i}`} cx={s.x + s.lean * 1.2} cy={s.y - s.h - 40 - 200 * tt} r={22 * crown} fill={LIME} />)}
        <path d={`M${W / 2 - 50},1420 Q${W / 2 - 30},${1420 - 300 * crown} ${W / 2},${1420 - 520 * crown * Math.max(0, 1 - tt * 0.4)} Q${W / 2 + 30},${1420 - 300 * crown} ${W / 2 + 50},1420 Z`} fill="#e8ffd0" />
        <circle cx={W / 2} cy={1420 - 560 * crown * Math.max(0, 1 - tt * 0.4)} r={34 * crown} fill="#e8ffd0" />
        <rect x={0} y={1440} width={W} height={H - 1440} fill="#2a6400" />
      </svg>
      <AbsoluteFill style={{ ...center, top: 260, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(1.6, 1, sp(c.stepT, SLAM))}) rotate(-4deg)` }}><Txt s={w.s} fam={c.F.d} width={960} max={300} color={w.acc ? LIME : c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- label: the nutrition panel prints one row per state
const label: World['modes'][string] = ({ c }) => {
  const rows = c.copy.map((x) => cp(x).s);
  const shown = Math.min(rows.length, c.step + 1);
  return (
    <AbsoluteFill style={{ background: LIME }}>
      <Bubbles c={c} n={50} />
      <div style={{ position: 'absolute', left: 120, right: 120, top: 260, background: '#fff', border: '10px solid #0b0b0b', padding: 40, fontFamily: c.F.t, color: '#0b0b0b', transform: `rotate(${-2 + Math.sin(c.t) * 0.6}deg)` }}>
        <div style={{ fontFamily: c.F.d, fontSize: 96, lineHeight: 1 }}>{c.brand}</div>
        <div style={{ fontSize: 34, fontWeight: 700, borderBottom: '14px solid #0b0b0b', paddingBottom: 12 }}>Energy Facts · per can</div>
        {rows.map((r, i) => {
          const tau = i === shown - 1 ? c.stepT : i < shown ? 9 : -1;
          const [k, ...v] = r.split(' ');
          return (
            <div key={i} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', borderBottom: '3px solid #0b0b0b', padding: '18px 0', opacity: tau < 0 ? 0.12 : 1, transform: `translateX(${tau >= 0 ? (1 - sp(tau, SNAPPY)) * 60 : 0}px)` }}>
              <span style={{ fontSize: 50, fontWeight: 800 }}>{v.join(' ') || k}</span>
              <span style={{ fontFamily: c.F.d, fontSize: 60, background: i === shown - 1 ? LIME : 'transparent', padding: '0 12px' }}>{v.length ? k : '✓'}</span>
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
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 40%, ${rgba(LIME, 0.3)}, ${c.P.bg} 65%)` }}>
      <Bubbles c={c} n={80} />
      <Can c={c} x={W / 2} y={720} w={320} spin={c.t * 0.3} />
      <AbsoluteFill style={{ ...center, top: 1150, bottom: 'auto', justifyContent: 'flex-start', gap: 26 }}>
        <Txt s={a} fam={c.F.d} width={900} max={90} color={c.P.ink} />
        <div style={{ opacity: prog(c.lt, 0.6, 1), background: LIME, padding: '18px 44px', borderRadius: 50 }}><Txt s={b} fam={c.F.d} width={560} max={54} color="#0b0b0b" /></div>
        <div style={{ opacity: prog(c.lt, 1, 1.4) * 0.7 }}><Txt s={d} fam={c.F.t} weight={700} width={420} max={36} color={c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const fizz: World = { modes: { can, bubbles, pour, splash, label, end }, punch: 1.1, flash: LIME };
void EXPO;
