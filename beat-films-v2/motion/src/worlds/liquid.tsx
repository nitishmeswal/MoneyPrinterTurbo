/* 10 · LIQUID — Mirage. Heat and chrome: metaball blobs that merge to the spectrum (SVG goo), a striped desert sun
 * with a rippling mirage reflection, the world seen through two lenses, words melting in heat haze, chrome type
 * that drips. Unbounded + Italiana, sand / tomato / sunset. */
import React from 'react';
import { Ctx, EIO, EXPO, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, N2, Txt, W, at, center, cp, range, rgba, rnd } from '../kit';
import type { World } from './types';

const SKY = (c: Ctx) => `linear-gradient(180deg, ${c.P.bg} 0%, ${c.P.sub} 55%, ${c.P.acc} 100%)`;
const Haze: React.FC<{ id: string; amt: number; t: number; children: React.ReactNode }> = ({ id, amt, t, children }) => (
  <>
    <svg width={0} height={0} style={{ position: 'absolute' }}>
      <filter id={id}><feTurbulence type="fractalNoise" baseFrequency={`${0.004 + 0.001 * Math.sin(t)} ${0.03 + 0.008 * Math.sin(t * 1.7)}`} numOctaves={2} seed={Math.floor(t * 6) % 40} /><feDisplacementMap in="SourceGraphic" scale={amt} /></filter>
    </svg>
    <div style={{ filter: `url(#${id})` }}>{children}</div>
  </>
);
const Dunes: React.FC<{ c: Ctx; y: number; flip?: boolean }> = ({ c, y }) => (
  <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
    {range(3).map((i) => {
      const yy = y + i * 70, off = c.t * (12 + i * 18);
      const pts = range(25).map((k) => `${k * 50 - 50},${yy - 60 * Math.sin((k * 50 + off) / (220 - i * 40)) - 40 * N2(k * 0.1 + off * 0.002, i)}`).join(' L');
      return <path key={i} d={`M-50,${H} L${pts} L${W + 50},${H} Z`} fill={[c.P.sub, c.P.acc, c.P.ink][i]} opacity={[0.8, 0.9, 1][i]} />;
    })}
  </svg>
);

// ---------------------------------------------------------------- blobs: chrome metaballs swell with the spectrum
const blobs: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const balls = range(11).map((i) => {
    const x = W / 2 + N2(i * 3.1, c.t * 0.25) * 420, y = H / 2 + N2(i * 1.7 + 40, c.t * 0.25) * 640;
    return { x, y, r: 90 + 170 * c.specF(i, c.f - 2) + 40 * c.kick };
  });
  return (
    <AbsoluteFill style={{ background: c.P.ink === '#f6d9b8' ? '#2a1410' : '#1b0e0b' }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <defs>
          <filter id="goo"><feGaussianBlur stdDeviation={38} /><feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 42 -18" /></filter>
          <linearGradient id="chr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#fff6ea" /><stop offset="0.45" stopColor={c.P.acc} /><stop offset="0.55" stopColor="#5a1d12" /><stop offset="1" stopColor="#ffb36b" /></linearGradient>
        </defs>
        <g filter="url(#goo)">{balls.map((b, i) => <circle key={i} cx={b.x} cy={b.y} r={b.r} fill="url(#chr)" />)}</g>
        <g filter="url(#goo)" opacity={0.5} transform="translate(-14,-18)">{balls.map((b, i) => <circle key={i} cx={b.x} cy={b.y} r={b.r * 0.35} fill="#fff" />)}</g>
      </svg>
      <AbsoluteFill style={center}>
        <div style={{ transform: `scale(${mix(1.3, 1, sp(c.stepT, SNAPPY))})`, mixBlendMode: 'difference' }}><Txt s={w.s} fam={c.F.d} weight={900} width={940} max={260} color="#fff6ea" /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- sun: a striped sun sinks, its mirage ripples underneath
const sun: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const hz = 1180;
  const cuts = 3 + (c.step % 6);
  const Sun = () => (
    <svg width={W} height={hz} style={{ position: 'absolute', left: 0, top: 0 }}>
      <defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#fff1dc" /><stop offset="1" stopColor={c.P.acc} /></linearGradient></defs>
      <circle cx={W / 2} cy={hz - 80} r={360 + 20 * c.kick} fill="url(#sg)" />
      {range(cuts).map((i) => <rect key={i} x={0} y={hz - 80 + i * 44 - 60 + ((c.k * 12) % 44)} width={W} height={6 + i * 3} fill={c.P.sub} />)}
    </svg>
  );
  return (
    <AbsoluteFill style={{ background: SKY(c) }}>
      <Sun />
      <div style={{ position: 'absolute', left: 0, top: hz, width: W, height: H - hz, overflow: 'hidden', background: c.P.sub }}>
        <div style={{ transform: 'scaleY(-0.7)', transformOrigin: 'top', opacity: 0.55 }}><Haze id="mir" amt={40 + 40 * c.kick} t={c.t}><div style={{ position: 'relative', width: W, height: hz }}><Sun /></div></Haze></div>
      </div>
      {range(4).map((i) => <div key={i} style={{ position: 'absolute', left: 0, top: hz + 30 + i * 90, width: W, height: 3, background: rgba('#fff1dc', 0.4) }} />)}
      <AbsoluteFill style={{ ...center, top: 260, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ opacity: prog(c.stepT, 0, 0.2), transform: `translateY(${(1 - sp(c.stepT, SNAPPY)) * 60}px)` }}><Txt s={w.s} fam={c.F.d} weight={900} width={920} max={220} color={c.P.ink} /></div>
        <div style={{ fontFamily: c.F.t, fontSize: 64, color: c.P.ink, marginTop: 14, letterSpacing: '0.2em' }}>{c.brand}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- lens: the world seen through two lenses, a spec per state
const LENS = 'M0,40 C0,-10 40,-30 150,-30 C260,-30 300,-10 300,40 C300,150 240,200 150,200 C60,200 0,150 0,40 Z';
const lens: World['modes'][string] = ({ c }) => {
  const spec = cp(at(c.copy, c.step)).s;
  const pan = Math.sin(c.t * 0.6) * 60;
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <defs>
          <clipPath id="ln"><path d={LENS} transform="translate(130,640) scale(1.3)" /><path d={LENS} transform="translate(560,640) scale(1.3)" /></clipPath>
          <linearGradient id="ls" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#2a1410" /><stop offset="0.55" stopColor={c.P.acc} /><stop offset="1" stopColor="#ffb36b" /></linearGradient>
        </defs>
        <g clipPath="url(#ln)">
          <rect x={0} y={500} width={W} height={500} fill="url(#ls)" />
          <circle cx={W / 2 + pan} cy={840} r={150 + 12 * c.kick} fill="#fff1dc" />
          {range(5).map((i) => <rect key={i} x={0} y={850 + i * 20} width={W} height={4 + i * 2} fill="#2a1410" opacity={0.7} />)}
          <path d={`M0,960 Q270,${880 - pan} 540,930 T1080,900 L1080,1000 L0,1000 Z`} fill="#2a1410" />
          <rect x={-200 + ((c.t * 300) % 1500)} y={500} width={60} height={500} fill="rgba(255,255,255,0.35)" transform="skewX(-20)" />
        </g>
        {[130, 560].map((x) => <path key={x} d={LENS} transform={`translate(${x},640) scale(1.3)`} fill="none" stroke="#1b0e0b" strokeWidth={14} />)}
        <path d="M520,690 Q540,660 560,690" stroke="#1b0e0b" strokeWidth={14} fill="none" />
        <path d="M130,690 L40,660 M950,690 L1040,660" stroke="#1b0e0b" strokeWidth={14} />
      </svg>
      <AbsoluteFill style={{ ...center, top: 1160, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ fontFamily: c.F.m, fontSize: 28, color: c.P.acc, letterSpacing: '0.3em' }}>{c.brand} · {String(c.step + 1).padStart(2, '0')}</div>
        <div style={{ marginTop: 18, opacity: prog(c.stepT, 0, 0.15), transform: `translateY(${(1 - sp(c.stepT, SNAPPY)) * 50}px)` }}><Txt s={spec} fam={c.F.d} weight={900} width={920} max={110} color={c.P.ink} /></div>
      </AbsoluteFill>
      <AbsoluteFill style={{ ...center, top: 260, bottom: 'auto', justifyContent: 'flex-start' }}><Txt s="SEE THROUGH|THE HEAT" fam={c.F.t} width={760} max={90} color={c.P.ink} /></AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- haze: the word wobbles in heat, harder on the kicks
const haze: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  return (
    <AbsoluteFill style={{ background: SKY(c) }}>
      <Dunes c={c} y={1300} />
      <AbsoluteFill style={{ ...center, top: 0, bottom: 500 }}>
        <Haze id={`hz${c.bi}`} amt={30 + 120 * c.kick + 60 * (1 - prog(c.stepT, 0, 0.5))} t={c.t}>
          <div style={{ padding: 60 }}><Txt s={w.s} fam={c.F.d} weight={900} width={940} max={300} color={w.acc ? '#fff1dc' : c.P.ink} /></div>
        </Haze>
        <div style={{ fontFamily: c.F.t, fontSize: 70, color: c.P.ink, letterSpacing: '0.25em' }}>mirage</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- drip: chrome type that melts, a drop falls on each beat
const drip: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  return (
    <AbsoluteFill style={{ background: '#1b0e0b' }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <defs><linearGradient id="dc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#fff6ea" /><stop offset="0.5" stopColor={c.P.acc} /><stop offset="1" stopColor="#5a1d12" /></linearGradient>
          <filter id="dgoo"><feGaussianBlur stdDeviation={10} /><feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 30 -12" /></filter></defs>
        <g filter="url(#dgoo)">
          {range(22).map((i) => {
            const x = 110 + i * 40 + rnd(i, c.step) * 20;
            const len = 60 + 900 * prog(c.stepT + c.step * 0.4, rnd(i, 3) * 0.4, 1.6 + rnd(i, 4), EIO) * (0.3 + 0.7 * rnd(i, 5));
            const fall = ((c.k + rnd(i, 7)) % 1);
            return <g key={i}><rect x={x - 16} y={700} width={32} height={len} rx={16} fill="url(#dc)" /><circle cx={x} cy={700 + len + fall * 500} r={20 * (1 - fall)} fill={c.P.acc} /></g>;
          })}
          <rect x={90} y={640} width={900} height={90} rx={40} fill="url(#dc)" />
        </g>
      </svg>
      <AbsoluteFill style={{ ...center, top: 380, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.8, 1, sp(c.stepT, SNAPPY))})` }}>
          <Txt s={w.s} fam={c.F.d} weight={900} width={940} max={300} color="transparent" style={{ backgroundImage: `linear-gradient(180deg, #fff6ea 10%, ${c.P.acc} 48%, #5a1d12 52%, #ffb36b 90%)`, WebkitBackgroundClip: 'text', backgroundClip: 'text' }} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill style={{ background: SKY(c) }}>
      <Dunes c={c} y={1400} />
      <AbsoluteFill style={{ ...center, gap: 30, bottom: 400 }}>
        <Haze id="hzend" amt={60 * (1 - prog(c.lt, 0, 1.5, EXPO))} t={c.t}><div style={{ padding: 40 }}><Txt s={c.brand} fam={c.F.d} weight={900} width={800} max={220} color={c.P.ink} /></div></Haze>
        <div style={{ opacity: prog(c.lt, 0.8, 1.2) }}><Txt s={a} fam={c.F.t} width={860} max={80} color={c.P.ink} /></div>
        <div style={{ opacity: prog(c.lt, 1.2, 1.6), background: c.P.ink, padding: '18px 48px', borderRadius: 60 }}><Txt s={b} fam={c.F.d} weight={900} width={460} max={44} color={c.P.bg} /></div>
        <div style={{ opacity: prog(c.lt, 1.6, 2) * 0.7 }}><Txt s={d} fam={c.F.m} width={380} max={30} color={c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const liquid: World = { modes: { blobs, sun, lens, haze, drip, end }, punch: 0.8, flash: '#fff1dc' };
