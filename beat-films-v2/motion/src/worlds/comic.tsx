/* 15 · COMIC — Shell Shocked. A comic book being read: page layouts whose panels slam in one per state, giant
 * onomatopoeia in starbursts, speed-line splash pages with a hero silhouette, speech bubbles over a night city,
 * a cover with masthead, issue number and barcode. Bangers + Luckiest Guy, ben-day dots, ink outlines. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, Txt, W, at, center, cp, flexC, range, rgba, rnd } from '../kit';
import type { World } from './types';

const INK = '#111111';
const dots = (col: string, size = 18, a = 0.35) => ({ backgroundImage: `radial-gradient(${rgba(col, a)} 30%, transparent 32%)`, backgroundSize: `${size}px ${size}px` });
const Burst: React.FC<{ r: number; n?: number; fill: string; seed?: number }> = ({ r, n = 22, fill, seed = 0 }) => (
  <polygon points={range(n * 2).map((i) => { const a = (i / (n * 2)) * Math.PI * 2; const rr = i % 2 ? r * (0.55 + 0.15 * rnd(seed, i)) : r; return `${Math.cos(a) * rr},${Math.sin(a) * rr * 0.8}`; }).join(' ')} fill={fill} stroke={INK} strokeWidth={12} strokeLinejoin="round" />
);
const Skyline: React.FC<{ w: number; h: number; seed: number; col: string }> = ({ w, h, seed, col }) => (
  <svg width={w} height={h} style={{ position: 'absolute', left: 0, bottom: 0 }}>
    {range(12).map((i) => { const bw = w / 12, bh = h * (0.3 + 0.6 * rnd(seed, i)); return <g key={i}><rect x={i * bw} y={h - bh} width={bw + 1} height={bh} fill={col} />{range(6).map((k) => rnd(i, k + seed) > 0.6 ? <rect key={k} x={i * bw + 8 + (k % 2) * bw * 0.45} y={h - bh + 14 + Math.floor(k / 2) * 30} width={bw * 0.25} height={14} fill="#ffd23f" /> : null)}</g>; })}
  </svg>
);
/** panel rectangles (x,y,w,h) per layout, inside the page margins */
const LAYOUTS: number[][][] = [
  [[50, 50, 980, 560], [50, 640, 480, 620], [560, 640, 470, 620], [50, 1290, 980, 580]],
  [[50, 50, 600, 900], [680, 50, 350, 900], [50, 980, 980, 400], [50, 1410, 980, 460]],
  [[50, 50, 980, 400], [50, 480, 320, 900], [400, 480, 630, 900], [50, 1410, 980, 460]],
];
const PanelArt: React.FC<{ c: Ctx; k: number; w: number; h: number; s: string; acc: boolean }> = ({ c, k, w, h, s, acc }) => {
  const kind = k % 3;
  const bg = [c.P.acc, '#ffd23f', '#7cc6fe'][k % 3];
  return (
    <div style={{ position: 'absolute', inset: 0, background: bg, overflow: 'hidden' }}>
      <div style={{ position: 'absolute', inset: 0, ...dots(INK, 16, 0.25) }} />
      {kind === 0 ? <svg width={w} height={h} style={{ position: 'absolute' }}>{range(30).map((i) => { const a = (i / 30) * Math.PI * 2; return <line key={i} x1={w / 2} y1={h / 2} x2={w / 2 + Math.cos(a) * 2000} y2={h / 2 + Math.sin(a) * 2000} stroke={INK} strokeWidth={i % 2 ? 6 : 14} opacity={0.6} />; })}</svg> : null}
      {kind === 1 ? <Skyline w={w} h={h * 0.6} seed={k} col={INK} /> : null}
      {kind === 2 ? <svg width={w} height={h} style={{ position: 'absolute' }}><g transform={`translate(${w / 2},${h / 2})`}><Burst r={Math.min(w, h) * 0.55} fill="#fff" seed={k} /></g></svg> : null}
      <div style={{ ...center, padding: 24 }}><Txt s={s} fam={c.F.d} width={w * 0.82} max={h * 0.5} color={acc ? '#fff' : INK} style={{ WebkitTextStroke: acc ? '6px #111' : undefined, paintOrder: 'stroke fill', transform: 'rotate(-4deg)' }} /></div>
    </div>
  );
};

// ---------------------------------------------------------------- panels: the page fills one panel per state
const panels: World['modes'][string] = ({ c }) => {
  const L = LAYOUTS[(c.uses + Math.floor(c.step / 4)) % LAYOUTS.length];
  const onPage = (c.step % 4) + 1;
  return (
    <AbsoluteFill style={{ background: '#fff4d6' }}>
      {L.slice(onPage).map(([x, y, w, h], i) => (
        <div key={`e${i}`} style={{ position: 'absolute', left: x, top: y, width: w, height: h, border: `8px solid ${rgba(INK, 0.35)}`, ...dots(INK, 14, 0.12) }} />
      ))}
      {L.slice(0, onPage).map(([x, y, w, h], i) => {
        const k = Math.floor(c.step / 4) * 4 + i;
        const tau = i === onPage - 1 ? c.stepT : 9;
        const s = sp(tau, { z: 0.45, f: 3 });
        const wd = cp(at(c.copy, k));
        return (
          <div key={i} style={{ position: 'absolute', left: x, top: y, width: w, height: h, border: `12px solid ${INK}`, transform: `scale(${mix(1.25, 1, s)}) rotate(${(1 - s) * (i % 2 ? 5 : -5)}deg)`, opacity: Math.min(1, tau * 10), boxShadow: `14px 14px 0 ${INK}` }}>
            <PanelArt c={c} k={k} w={w - 24} h={h - 24} s={wd.s} acc={wd.acc} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- pow: splash page onomatopoeia
const pow: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const s = sp(c.stepT, { z: 0.3, f: 3.4 });
  return (
    <AbsoluteFill style={{ background: c.step % 2 ? '#ffd23f' : c.P.acc }}>
      <AbsoluteFill style={dots(INK, 22, 0.3)} />
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {range(40).map((i) => { const a = (i / 40) * Math.PI * 2 + c.step; return <polygon key={i} points={`${W / 2},${H / 2} ${W / 2 + Math.cos(a) * 2200},${H / 2 + Math.sin(a) * 2200} ${W / 2 + Math.cos(a + 0.05) * 2200},${H / 2 + Math.sin(a + 0.05) * 2200}`} fill={INK} opacity={0.5} />; })}
        <g transform={`translate(${W / 2},${H / 2}) scale(${s * (1 + 0.05 * c.kick)}) rotate(${(rnd(c.step) - 0.5) * 20})`}><Burst r={560} fill="#fff" seed={c.step} /><Burst r={420} fill={c.step % 2 ? c.P.acc : '#ffd23f'} n={18} seed={c.step + 3} /></g>
      </svg>
      <AbsoluteFill style={center}>
        <div style={{ transform: `scale(${mix(0.3, 1, s)}) rotate(${-8 + (rnd(c.step, 2) - 0.5) * 8}deg)` }}><Txt s={w.s} fam={c.F.d} width={760} max={330} color="#fff" style={{ WebkitTextStroke: '16px #111', paintOrder: 'stroke fill', textShadow: '14px 14px 0 #111' }} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- speed: hero silhouette rushing through speed lines
const speed: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const lean = Math.sin(c.t * 2) * 4;
  return (
    <AbsoluteFill style={{ background: '#7cc6fe' }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {range(36).map((i) => { const y = rnd(i, 1) * H, len = 300 + 600 * rnd(i, 2), x = W - (((c.t * 2600 + rnd(i, 3) * 3000) % 3000) - 600); return <rect key={i} x={x} y={y} width={len} height={6 + 16 * rnd(i, 4)} fill={i % 4 ? '#fff' : INK} opacity={0.85} />; })}
        {/* an original masked hero: helmet with a visor, bolt emblem, cape (no franchise character) */}
        <g transform={`translate(560,1020) rotate(${lean - 12})`}>
          <path d={`M-40,-170 Q-330,-40 -460,${200 + 20 * Math.sin(c.t * 9)} Q-280,90 -100,90 Z`} fill={c.P.acc} stroke={INK} strokeWidth={12} />
          <path d="M-120,-170 L120,-170 L150,150 L-150,150 Z" fill="#23305e" stroke={INK} strokeWidth={14} strokeLinejoin="round" />
          <path d="M-30,-120 L40,-120 L0,-30 L50,-30 L-40,90 L-10,-5 L-55,-5 Z" fill="#ffd23f" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
          <circle cx={40} cy={-270} r={100} fill="#23305e" stroke={INK} strokeWidth={14} />
          <path d="M-30,-290 L150,-300 L140,-240 L-20,-245 Z" fill="#9fe8ff" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
          <path d="M100,150 L170,330 M-90,150 L-180,300" stroke="#23305e" strokeWidth={56} strokeLinecap="round" />
          <path d="M100,150 L170,330 M-90,150 L-180,300" stroke={INK} strokeWidth={8} strokeLinecap="round" fill="none" opacity={0.6} />
          <path d="M110,-120 L330,-190" stroke="#23305e" strokeWidth={50} strokeLinecap="round" />
          <circle cx={340} cy={-194} r={34} fill="#ffd23f" stroke={INK} strokeWidth={10} />
        </g>
      </svg>
      <div style={{ position: 'absolute', left: 60, top: 160, background: '#ffd23f', border: `10px solid ${INK}`, padding: '10px 30px', transform: `rotate(-3deg) translateX(${(1 - sp(c.stepT, SNAPPY)) * -500}px)`, boxShadow: `10px 10px 0 ${INK}` }}>
        <Txt s={w.s} fam={c.F.d} width={760} max={190} color={INK} />
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- bubble: speech bubbles over the night city, one per state
const bubble: World['modes'][string] = ({ c }) => {
  const shown = Math.min(3, c.step + 1);
  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #1b2a5a, #3a2a6a)' }}>
      <AbsoluteFill style={dots('#ffffff', 26, 0.08)} />
      <div style={{ position: 'absolute', left: 760, top: 260, width: 200, height: 200, borderRadius: '50%', background: '#fff4d6', boxShadow: '0 0 80px #fff4d6' }} />
      <div style={{ position: 'absolute', left: 0, bottom: 0, width: W, height: 900 }}><Skyline w={W} h={900} seed={7} col={INK} /></div>
      {range(shown).map((j) => {
        const k = c.step - shown + 1 + j;
        const w = cp(at(c.copy, k));
        const tau = j === shown - 1 ? c.stepT : 9;
        const s = sp(tau, { z: 0.4, f: 3 });
        const x = 90 + ((k * 337) % 380), y = 260 + j * 420;
        return (
          <div key={k} style={{ position: 'absolute', left: x, top: y, width: 600, transform: `scale(${s})`, transformOrigin: '20% 100%' }}>
            <svg width={600} height={380} style={{ position: 'absolute' }}><ellipse cx={300} cy={170} rx={290} ry={160} fill="#fff" stroke={INK} strokeWidth={10} /><path d="M140,300 L90,375 L210,315" fill="#fff" stroke={INK} strokeWidth={10} strokeLinejoin="round" /><rect x={130} y={290} width={100} height={30} fill="#fff" /></svg>
            <div style={{ position: 'absolute', left: 60, top: 40, width: 480, height: 260, ...flexC }}><Txt s={w.s} fam={c.F.x} width={440} max={110} color={w.acc ? '#d62828' : INK} lh={1.05} /></div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- cover: the issue's cover
const cover: World['modes'][string] = ({ c }) => {
  const [title, issue, sub, tag] = c.copy.map((x) => cp(x).s);
  const s = sp(c.lt, { z: 0.45, f: 2 });
  return (
    <AbsoluteFill style={{ background: c.P.acc }}>
      <AbsoluteFill style={dots(INK, 20, 0.25)} />
      <svg width={W} height={H} style={{ position: 'absolute' }}><g transform={`translate(540,1100) scale(${s})`}><Burst r={620} fill="#ffd23f" n={26} seed={4} /></g></svg>
      <div style={{ position: 'absolute', left: 0, top: 0, width: W, height: 330, background: INK, ...flexC }}><Txt s={title ?? c.brand} fam={c.F.d} width={940} max={230} color="#ffd23f" /></div>
      <div style={{ position: 'absolute', left: 60, top: 360, width: 170, height: 170, background: '#fff', border: `10px solid ${INK}`, ...flexC }}><div style={{ fontFamily: c.F.d, fontSize: 90, color: INK }}>{issue ?? '#1'}</div></div>
      <AbsoluteFill style={{ ...center, top: 820, bottom: 'auto', height: 600 }}>
        <div style={{ transform: `rotate(-6deg) scale(${mix(0.4, 1, s)})` }}><Txt s={(sub ?? c.title).replace(' ', '|')} fam={c.F.d} width={760} max={300} color="#fff" style={{ WebkitTextStroke: '16px #111', paintOrder: 'stroke fill', textShadow: '14px 14px 0 #111' }} /></div>
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: 60, bottom: 90, background: '#fff', border: `8px solid ${INK}`, padding: '10px 24px', fontFamily: c.F.x, fontSize: 46, color: INK }}>{tag ?? ''}</div>
      <div style={{ position: 'absolute', right: 60, bottom: 80, width: 200, height: 130, background: '#fff', border: `6px solid ${INK}`, display: 'flex', gap: 4, padding: 12 }}>{range(22).map((i) => <div key={i} style={{ width: rnd(i) > 0.5 ? 6 : 3, height: '100%', background: INK }} />)}</div>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill style={{ background: INK }}>
      <AbsoluteFill style={dots('#ffffff', 24, 0.08)} />
      <div style={{ position: 'absolute', left: 0, bottom: 0, width: W, height: 700 }}><Skyline w={W} h={700} seed={11} col="#000" /></div>
      <AbsoluteFill style={{ ...center, top: 0, bottom: 600, gap: 30 }}>
        <div style={{ transform: `scale(${mix(0.5, 1, sp(c.lt, SLAM))}) rotate(-4deg)` }}><Txt s={c.brand} fam={c.F.d} width={900} max={230} color={c.P.acc === '#3fb93a' ? '#3fb93a' : '#ffd23f'} style={{ WebkitTextStroke: '10px #000', paintOrder: 'stroke fill' }} /></div>
        <div style={{ opacity: prog(c.lt, 0.6, 1) }}><Txt s={a} fam={c.F.x} width={860} max={90} color="#fff4d6" /></div>
        <div style={{ opacity: prog(c.lt, 1, 1.4), background: '#ffd23f', border: '8px solid #000', padding: '12px 36px' }}><Txt s={b} fam={c.F.d} width={640} max={70} color={INK} /></div>
        <div style={{ opacity: prog(c.lt, 1.4, 1.8) * 0.7 }}><Txt s={d} fam={c.F.t} weight={700} width={520} max={34} color="#fff4d6" /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const comic: World = { modes: { panels, pow, speed, bubble, cover, end }, punch: 1.1, shake: 1.3, flash: '#ffffff' };
void EIO; void EXPO; void H;
