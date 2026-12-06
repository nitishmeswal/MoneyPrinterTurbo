/* 02 · MINT — C.R.E.A.M POSSE. The film is printed money: engraved guilloche rosettes, bills that rain and stack on
 * the beat, a ledger tape of bank pings, rubber stamps that slam. Bodoni + Courier, deep note-green + gold. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, Txt, W, at, center, cp, flexC, range, rgba, rnd } from '../kit';
import type { World } from './types';

/** spirograph (hypotrochoid) path: the guilloche line of a banknote */
const guil = (R: number, r: number, d: number, turns: number, n = 900, rot = 0) => {
  let s = '';
  for (let i = 0; i <= n; i++) {
    const t = (i / n) * Math.PI * 2 * turns;
    const x = (R - r) * Math.cos(t) + d * Math.cos(((R - r) / r) * t + rot);
    const y = (R - r) * Math.sin(t) - d * Math.sin(((R - r) / r) * t + rot);
    s += `${i ? 'L' : 'M'}${x.toFixed(1)},${y.toFixed(1)}`;
  }
  return s;
};
const Rosette: React.FC<{ c: Ctx; size: number; k: number; color: string; draw?: number }> = ({ c, size, k, color, draw = 1 }) => {
  const R = 100, r = [37, 41, 29, 33, 23][k % 5], d = [62, 70, 48, 80, 55][k % 5];
  return (
    <svg width={size} height={size} viewBox="-170 -170 340 340" style={{ transform: `rotate(${c.t * 6}deg)` }}>
      {range(4).map((j) => (
        <path key={j} d={guil(R - j * 8, r, d - j * 6, r, 900, c.t * 0.2 + j)} fill="none" stroke={color} strokeWidth={0.6} opacity={1 - j * 0.18} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
      ))}
    </svg>
  );
};
const Micro: React.FC<{ c: Ctx; y: number; text: string; dir?: number }> = ({ c, y, text, dir = 1 }) => (
  <div style={{ position: 'absolute', left: 0, top: y, width: W, overflow: 'hidden', whiteSpace: 'nowrap', fontFamily: c.F.m, fontSize: 18, letterSpacing: '0.3em', color: rgba(c.P.acc, 0.6), transform: `translateX(${-((c.t * 40 * dir) % 600) - 300}px)` }}>
    {range(20).map(() => `${text} · `).join('')}
  </div>
);
const Border: React.FC<{ c: Ctx }> = ({ c }) => (
  <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
    <rect x={40} y={40} width={W - 80} height={H - 80} fill="none" stroke={rgba(c.P.acc, 0.8)} strokeWidth={3} />
    <rect x={58} y={58} width={W - 116} height={H - 116} fill="none" stroke={rgba(c.P.acc, 0.5)} strokeWidth={1} strokeDasharray="2 6" />
    {[[40, 40], [W - 40, 40], [40, H - 40], [W - 40, H - 40]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={26} fill={c.P.bg} stroke={c.P.acc} strokeWidth={3} />)}
  </svg>
);

// ---------------------------------------------------------------- guilloche: a rosette re-engraves itself per state
const guilloche: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  return (
    <AbsoluteFill>
      <Border c={c} />
      <Micro c={c} y={150} text={`${c.title} · SIDEWALK TO STARDOM`} />
      <Micro c={c} y={H - 170} text="CASH RULES EVERYTHING AROUND ME" dir={-1} />
      <AbsoluteFill style={center}>
        <div style={{ position: 'absolute', transform: `scale(${1 + 0.04 * c.kick})` }}><Rosette c={c} size={1000} k={c.step + c.uses} color={c.P.acc} draw={prog(c.stepT, 0, c.spb * c.rate * 0.9, EIO)} /></div>
        <div style={{ position: 'absolute', width: 560, height: 560, borderRadius: '50%', background: c.P.bg, border: `3px solid ${c.P.acc}`, ...flexC }}>
          <div style={{ transform: `scale(${mix(0.6, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} weight={900} width={460} max={200} color={w.acc ? c.P.acc : c.P.ink} /></div>
          <div style={{ fontFamily: c.F.m, fontSize: 22, color: c.P.acc, letterSpacing: '0.3em', marginTop: 16 }}>SERIES {String(2026 + c.step).slice(-2)} · №{String(1000 + ((c.step * 7919) % 9000)).padStart(6, '0')}</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** one banknote, flat; rotate/position it outside */
const Bill: React.FC<{ c: Ctx; w?: number; label?: string; k?: number }> = ({ c, w = 620, label, k = 0 }) => {
  const h = w * 0.43;
  return (
    <div style={{ width: w, height: h, background: `linear-gradient(135deg, #cfe3c4, #9fc79a 45%, #cfe3c4)`, border: '2px solid #2f5d3a', borderRadius: 6, position: 'relative', overflow: 'hidden', boxShadow: '0 10px 30px rgba(0,0,0,0.45)' }}>
      <div style={{ position: 'absolute', inset: 10, border: '2px solid #2f5d3a', borderRadius: 4 }} />
      <svg width={w} height={h} viewBox={`${-w / 2} ${-h / 2} ${w} ${h}`} style={{ position: 'absolute', inset: 0, opacity: 0.55 }}>
        <path d={guil(100, [37, 29, 41][k % 3], 60, 37, 500)} transform={`scale(${h / 260})`} fill="none" stroke="#2f5d3a" strokeWidth={0.8} />
      </svg>
      <div style={{ position: 'absolute', left: 24, top: 16, fontFamily: c.F.x, fontSize: h * 0.26, color: '#1f3d27' }}>100</div>
      <div style={{ position: 'absolute', right: 24, bottom: 12, fontFamily: c.F.x, fontSize: h * 0.26, color: '#1f3d27' }}>100</div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: h * 0.4, textAlign: 'center', fontFamily: c.F.d, fontWeight: 900, fontSize: h * 0.13, color: '#1f3d27', letterSpacing: '0.2em' }}>{label ?? 'ONE HUNDRED'}</div>
    </div>
  );
};

// ---------------------------------------------------------------- bills: a 3D rain of notes, a number that climbs per state
const bills: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const n = 26;
  return (
    <AbsoluteFill style={{ perspective: 1400 }}>
      {range(n).map((i) => {
        const speed = 500 + 500 * rnd(i, 1);
        const y = ((c.t * speed + rnd(i, 2) * (H + 600)) % (H + 600)) - 400;
        const x = rnd(i, 3) * W - 300 + Math.sin(c.t * 1.5 + i) * 80;
        return (
          <div key={i} style={{ position: 'absolute', left: x, top: y, transform: `rotateX(${c.t * 220 * (0.5 + rnd(i, 4)) + i * 40}deg) rotateZ(${rnd(i, 5) * 80 - 40}deg) rotateY(${Math.sin(c.t * 2 + i) * 40}deg) scale(${0.5 + 0.5 * rnd(i, 6)})`, opacity: 0.95 }}>
            <Bill c={c} w={520} k={i} />
          </div>
        );
      })}
      <AbsoluteFill style={center}>
        <div style={{ background: rgba(c.P.bg, 0.86), padding: '40px 60px', border: `4px solid ${c.P.acc}`, transform: `scale(${mix(1.3, 1, sp(c.stepT, SLAM))}) rotate(-3deg)` }}>
          <Txt s={w.s} fam={c.F.x} width={820} max={240} color={c.P.acc} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- ticker: a ledger tape prints a bank ping per state, chart climbs
const ticker: World['modes'][string] = ({ c }) => {
  const rows = c.copy.map((r) => r.split('|'));
  const shown = Math.min(rows.length, c.step + 1);
  const pts = range(40).map((i) => {
    const v = (i / 39) * (shown / rows.length);
    return [80 + i * 23, 1700 - v * 600 - Math.sin(i * 1.7) * 40 - rnd(i) * 50];
  });
  const draw = prog(c.lt, 0, c.dur * 0.9, (x) => x);
  return (
    <AbsoluteFill>
      <Border c={c} />
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <path d={pts.map(([x, y], i) => `${i ? 'L' : 'M'}${x},${y}`).join(' ')} fill="none" stroke={c.P.acc} strokeWidth={6} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        {range(6).map((i) => <line key={i} x1={80} x2={W - 80} y1={1100 + i * 120} y2={1100 + i * 120} stroke={rgba(c.P.acc, 0.15)} />)}
      </svg>
      <div style={{ position: 'absolute', left: 110, right: 110, top: 160, display: 'flex', flexDirection: 'column', gap: 22 }}>
        {rows.slice(0, shown).map((r, i) => {
          const tau = i === shown - 1 ? c.stepT : 9;
          const money = /\+?\$[\d,.]+/.test(r[2] ?? '');
          return (
            <div key={i} style={{ transform: `translateY(${(1 - sp(tau, SNAPPY)) * -60}px)`, opacity: prog(tau, 0, 0.2), borderBottom: `2px dashed ${rgba(c.P.acc, 0.5)}`, paddingBottom: 14, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', fontFamily: c.F.m }}>
              <div>
                <div style={{ fontSize: 24, color: rgba(c.P.ink, 0.6), letterSpacing: '0.25em' }}>{(r[0] ?? '').toUpperCase()}</div>
                <div style={{ fontSize: 40, color: c.P.ink, fontWeight: 700 }}>{r[1]}</div>
              </div>
              <div style={{ fontSize: money ? 66 : 38, fontWeight: 700, color: money ? c.P.acc : c.P.ink }}>{r[2]}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- stack: bills land one per beat on a growing stack
const stack: World['modes'][string] = ({ c }) => {
  const n = Math.min(60, Math.floor(Math.max(0, c.k) * 2) + 1);
  const w = cp(at(c.copy, c.step));
  return (
    <AbsoluteFill style={{ perspective: 1600 }}>
      <div style={{ position: 'absolute', left: W / 2 - 330, top: 1380, transformStyle: 'preserve-3d', transform: 'rotateX(62deg) rotateZ(-18deg)' }}>
        {range(n).map((i) => {
          const fresh = i === n - 1 ? sp((Math.max(0, c.k) * 2 - (n - 1)) * c.spb * 0.5, SLAM) : 1;
          return (
            <div key={i} style={{ position: 'absolute', transform: `translateZ(${i * 9 + (1 - fresh) * 500}px) rotateZ(${(rnd(i) - 0.5) * 10}deg)` }}>
              <Bill c={c} w={660} k={i} />
            </div>
          );
        })}
      </div>
      <div style={{ ...center, top: 230, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ fontFamily: c.F.m, fontSize: 30, color: c.P.acc, letterSpacing: '0.4em' }}>BALANCE</div>
        <div style={{ fontFamily: c.F.x, fontSize: 170, color: c.P.ink, lineHeight: 1 }}>${(n * 100 * (1 + c.uses)).toLocaleString('en-US')}</div>
        <div style={{ marginTop: 20 }}><Txt s={w.s} fam={c.F.d} weight={900} width={800} max={90} color={c.P.acc} ls={0.1} /></div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- stamp: words are rubber-stamped onto a note
const stamp: World['modes'][string] = ({ c }) => {
  const k = c.step;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={center}><div style={{ transform: 'rotate(90deg) scale(2.05)' }}><Bill c={c} w={900} label="IN GRIND WE TRUST" /></div></AbsoluteFill>
      {range(Math.min(k + 1, 6)).map((j) => {
        const idx = k - j;
        const w = cp(at(c.copy, idx));
        const tau = j === 0 ? c.stepT : 9;
        const s = sp(tau, { z: 0.38, f: 4 });
        return (
          <div key={idx} style={{ position: 'absolute', left: W / 2, top: 380 + ((idx * 263) % 1100), transform: `translate(-50%,-50%) rotate(${(rnd(idx) - 0.5) * 30}deg) scale(${mix(2.4, 1, s)})`, opacity: (j === 0 ? Math.min(1, tau * 12) : 1) * (1 - j * 0.12) }}>
            <div style={{ border: `10px solid ${w.acc ? '#b3121b' : c.P.bg}`, borderRadius: 18, padding: '6px 34px', color: w.acc ? '#b3121b' : c.P.bg, mixBlendMode: 'multiply', maskImage: 'radial-gradient(circle at 30% 40%, black 60%, transparent 100%)' }}>
              <Txt s={w.s} fam={c.F.x} width={640} max={180} color={w.acc ? '#b3121b' : c.P.bg} />
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill>
      <Border c={c} />
      <AbsoluteFill style={{ ...center, gap: 34 }}>
        <div style={{ position: 'absolute' }}><Rosette c={c} size={980} k={3} color={rgba(c.P.acc, 0.45)} draw={prog(c.lt, 0, 2, EIO)} /></div>
        <div style={{ transform: `scale(${mix(0.7, 1, sp(c.lt, SNAPPY))})` }}><Txt s={c.brand} fam={c.F.d} weight={900} width={860} max={130} color={c.P.ink} /></div>
        <div style={{ opacity: prog(c.lt, 0.5, 0.9) }}><Txt s={a} fam={c.F.x} width={820} max={110} color={c.P.acc} /></div>
        <div style={{ opacity: prog(c.lt, 0.9, 1.3), border: `3px solid ${c.P.acc}`, padding: '14px 40px' }}><Txt s={b} fam={c.F.m} width={420} max={44} color={c.P.ink} ls={0.2} /></div>
        <div style={{ opacity: prog(c.lt, 1.2, 1.6) * 0.7 }}><Txt s={d} fam={c.F.m} width={460} max={28} color={c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const mint: World = { modes: { guilloche, bills, ticker, stack, stamp, end }, punch: 1 };
void EXPO;
