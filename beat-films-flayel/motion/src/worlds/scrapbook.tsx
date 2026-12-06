/* 17 · SCRAPBOOK — Tour Shit!. The tour as a scrapbook on kraft paper: a passport page that gets stamped city by
 * city, a map whose dotted route reaches the next city on the beat, ticket stubs punched, photos taped down with
 * marker captions, a tour-date poster where SOLD OUT stamps land. Special Elite + Courier + Rye. */
import React from 'react';
import { Ctx, EIO, EXPO, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, Img, Txt, W, at, center, cp, fimg, flexC, img, prop, range, rgba, rnd } from '../kit';
import type { World } from './types';

const INKS = ['#1f5fa8', '#b5312a', '#6a3d9a', '#1d7a4a'];
const Back: World['Back'] = ({ c }) => (
  <AbsoluteFill style={{ background: `radial-gradient(circle at 40% 30%, ${c.P.bg}, ${rgba('#000000', 0.0)} 80%), ${c.P.bg}` }}>
    <Img src={prop('kraft.jpg')} style={{ position: 'absolute', inset: 0, width: W, height: H, objectFit: 'cover' }} />
    <svg width={W} height={H} style={{ position: 'absolute', opacity: 0.25 }}>
      {range(120).map((i) => <line key={i} x1={rnd(i) * W} y1={rnd(i, 1) * H} x2={rnd(i) * W + 30 * (rnd(i, 2) - 0.5)} y2={rnd(i, 1) * H + 6} stroke="#5a4028" strokeWidth={1.5} />)}
    </svg>
  </AbsoluteFill>
);
const Tape: React.FC<{ x: number; y: number; r: number; w?: number }> = ({ x, y, r, w = 200 }) => <Img src={prop('tape.png')} style={{ position: 'absolute', left: x, top: y - 10, width: w, height: 70, objectFit: 'fill', transform: `rotate(${r}deg)`, filter: 'drop-shadow(0 2px 3px rgba(0,0,0,0.25))' }} />;
/** a rubber stamp: worn ink via a noisy mask */
const Stamp: React.FC<{ c: Ctx; city: string; date: string; k: number; size?: number }> = ({ c, city, date, k, size = 380 }) => {
  const shape = k % 3, ink = INKS[k % INKS.length];
  const mask = 'radial-gradient(circle at 30% 30%, #000 55%, rgba(0,0,0,0.55) 75%, #000 90%)';
  return (
    <div style={{ width: size, height: shape === 1 ? size : size * 0.66, border: `10px solid ${ink}`, borderRadius: shape === 1 ? '50%' : shape === 2 ? 60 : 10, outline: shape === 0 ? `4px solid ${ink}` : undefined, outlineOffset: -24, color: ink, ...flexC, WebkitMaskImage: mask, maskImage: mask, mixBlendMode: 'multiply' }}>
      <div style={{ fontFamily: c.F.x, fontSize: size * 0.07, letterSpacing: '0.2em' }}>{c.x.head ?? '★ TOUR ★'}</div>
      <Txt s={city} fam={c.F.x} width={size * 0.8} max={size * 0.2} color={ink} />
      <div style={{ fontFamily: c.F.m, fontWeight: 700, fontSize: size * 0.08 }}>{c.x.date ?? date}</div>
    </div>
  );
};
const dateOf = (k: number) => `${String(3 + ((k * 3) % 26)).padStart(2, '0')} ${['NOV', 'DEC', 'JAN'][Math.floor(k / 5) % 3]} 2026`;

// ---------------------------------------------------------------- stamps: a passport page stamped city by city
const stamps: World['modes'][string] = ({ c }) => {
  const big: number | undefined = c.x.size;
  const n = Math.min(big ? 2 : 6, c.step + 1);
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 90, top: 170, width: 900, height: 1560, background: '#f3ecdc', borderRadius: 18, boxShadow: '0 30px 60px rgba(0,0,0,0.35)', backgroundImage: 'repeating-linear-gradient(45deg, rgba(31,95,168,0.05) 0 2px, transparent 2px 14px)' }}>
        <div style={{ position: 'absolute', left: 40, top: 30, fontFamily: c.F.m, fontSize: 26, color: '#8a7a5c', letterSpacing: '0.3em' }}>VISAS · {c.brand}</div>
        <div style={{ position: 'absolute', right: 40, bottom: 30, fontFamily: c.F.m, fontSize: 26, color: '#8a7a5c' }}>{String(12 + c.bi).padStart(2, '0')}</div>
      </div>
      {range(n).map((j) => {
        const k = c.step - n + 1 + j;
        const tau = j === n - 1 ? c.stepT : 9;
        const s = sp(tau, { z: 0.5, f: 4.5 });
        const w = cp(at(c.copy, k));
        return (
          <div key={k} style={{ position: 'absolute', left: big ? 540 - big / 2 + (rnd(k, 5) - 0.5) * 60 : 150 + ((k * 293) % 420), top: big ? 330 + (j % 2) * 640 : 260 + ((k * 457) % 1100), transform: `rotate(${(rnd(k) - 0.5) * (big ? 16 : 40)}deg) scale(${mix(1.8, 1, s)})`, opacity: Math.min(1, tau * 14) * (big && j < n - 1 ? 0.45 : 1) }}>
            <Stamp c={c} city={w.s} date={dateOf(k)} k={k} size={big ?? 380} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- map: the dotted route reaches the next city on the beat
/** cities zig-zag down the map so the route never crosses itself */
const CITY_XY = (k: number, n = 9): [number, number] => [k % 2 ? 560 + rnd(k, 3) * 300 : 180 + rnd(k, 3) * 300, 330 + (k / Math.max(1, n - 1)) * 1250];
const map: World['modes'][string] = ({ c }) => {
  const cities = c.copy.map((x) => cp(x).s);
  const reached = Math.min(cities.length - 1, c.step);
  const pts = cities.map((_, k) => CITY_XY(k, cities.length));
  const p = prog(c.stepT, 0, Math.min(1.2, c.spb * c.rate * 0.8), EIO);
  const seg = (a: [number, number], b: [number, number]) => `M${a[0]},${a[1]} Q${(a[0] + b[0]) / 2 + 120},${(a[1] + b[1]) / 2 - 80} ${b[0]},${b[1]}`;
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 70, top: 150, width: 940, height: 1620, background: '#efe3c4', boxShadow: '0 30px 60px rgba(0,0,0,0.35)', transform: 'rotate(-1.5deg)', overflow: 'hidden' }}>
        <Img src={fimg('cut/oldmap.png')} style={{ position: 'absolute', left: -300, top: 0, width: 1540, height: 1620, objectFit: 'cover', opacity: 0.55, filter: 'sepia(0.4)' }} />
        <svg width={940} height={1620} style={{ position: 'absolute', opacity: 0 }}>
          {range(8).map((i) => <path key={i} d={`M0,${200 + i * 190} C300,${150 + i * 190} 600,${260 + i * 190} 940,${190 + i * 190}`} stroke="#b8a67a" strokeWidth={2} fill="none" />)}
          <path d="M120,300 C300,120 700,160 820,420 C900,700 760,1100 600,1400 C480,1560 260,1500 200,1200 C140,900 60,600 120,300 Z" fill="none" stroke="#8a7a5c" strokeWidth={4} strokeDasharray="2 10" />
        </svg>
      </div>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {pts.slice(0, reached + 1).map((pt, k) => k === 0 ? null : <path key={k} d={seg(pts[k - 1], pt)} fill="none" stroke="#b5312a" strokeWidth={8} strokeDasharray="4 18" strokeLinecap="round" pathLength={1000} style={{ strokeDashoffset: 0 }} opacity={k === reached ? p : 1} />)}
        {pts.map(([x, y], k) => <g key={k} opacity={k <= reached ? 1 : 0.35}><circle cx={x} cy={y} r={k === reached ? 22 + 10 * c.kick : 14} fill={k <= reached ? '#b5312a' : '#8a7a5c'} /></g>)}
        {reached > 0 ? (() => { const a = pts[reached - 1], b = pts[reached]; const t = p; const qx = (a[0] + b[0]) / 2 + 120, qy = (a[1] + b[1]) / 2 - 80; const x = (1 - t) ** 2 * a[0] + 2 * (1 - t) * t * qx + t * t * b[0], y = (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * qy + t * t * b[1]; return <g transform={`translate(${x},${y - 40})`}><rect x={-46} y={-28} width={92} height={50} rx={12} fill="#1f5fa8" stroke="#1e1a16" strokeWidth={4} /><rect x={-34} y={-20} width={68} height={16} fill="#cfe8f6" /><circle cx={-24} cy={24} r={10} fill="#1e1a16" /><circle cx={24} cy={24} r={10} fill="#1e1a16" /></g>; })() : null}
      </svg>
      {pts.map(([x, y], k) => k <= reached ? <div key={k} style={{ position: 'absolute', left: x + 26, top: y - 30, fontFamily: c.F.d, fontSize: k === reached ? 64 : 36, color: '#1e1a16', transform: `scale(${k === reached ? mix(0.5, 1, sp(c.stepT, SNAPPY)) : 1})`, transformOrigin: 'left center', background: k === reached ? 'rgba(255,255,255,0.6)' : undefined, padding: '0 10px' }}>{cities[k]}</div> : null)}
      <div style={{ position: 'absolute', left: 110, bottom: 110, fontFamily: c.F.x, fontSize: 64, color: '#b5312a' }}>STOP {reached + 1} / {cities.length}</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- tickets: stubs slide in and get punched on the beat
const tickets: World['modes'][string] = ({ c }) => {
  const rows = c.copy.map((r) => r.split('|'));
  const n = Math.min(4, c.step + 1);
  return (
    <AbsoluteFill>
      {range(n).map((j) => {
        const k = c.step - n + 1 + j;
        const r = rows[k % rows.length];
        const tau = j === n - 1 ? c.stepT : 9;
        const s = sp(tau, SNAPPY);
        const punched = tau > c.spb * 0.5;
        return (
          <div key={k} style={{ position: 'absolute', left: 100, top: 260 + j * 360, width: 880, height: 300, background: `url(${prop('ticket.png')}) center / 100% 100% no-repeat`, filter: `hue-rotate(${[0, 160, 300, 70][k % 4]}deg)`, borderRadius: 16, transform: `translateX(${(1 - s) * 1100}px) rotate(${(rnd(k) - 0.5) * 6}deg)`, boxShadow: '0 16px 30px rgba(0,0,0,0.3)', display: 'flex', overflow: 'hidden' }}>
            <div style={{ flex: 1, padding: '30px 40px', borderRight: '6px dashed rgba(0,0,0,0.35)' }}>
              <div style={{ fontFamily: c.F.m, fontSize: 28, letterSpacing: '0.3em', color: '#5a4028' }}>{(r[0] ?? '').toUpperCase()} · ADMIT ONE</div>
              <div style={{ fontFamily: c.F.x, fontSize: 84, color: '#1e1a16', lineHeight: 1.1 }}>{r[1]}</div>
              <div style={{ fontFamily: c.F.d, fontSize: 40, color: '#1e1a16' }}>{r[2]}</div>
            </div>
            <div style={{ width: 200, ...flexC, fontFamily: c.F.m, fontSize: 30, color: '#5a4028', position: 'relative' }}>
              <div style={{ transform: 'rotate(-90deg)', whiteSpace: 'nowrap' }}>No. {String(4000 + k * 37).padStart(6, '0')}</div>
              {punched ? <div style={{ position: 'absolute', top: 40, left: 70, width: 60, height: 60, borderRadius: '50%', background: '#cfae84', boxShadow: 'inset 0 4px 6px rgba(0,0,0,0.4)' }} /> : null}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- photos: tour photos taped down, marker captions
const PICS = ['tower', 'city-rain', 'market', 'desert-road', 'summit', 'skater', 'studio-orange', 'vinyl'];
const photos: World['modes'][string] = ({ c }) => {
  const n = Math.min(4, c.step + 1);
  return (
    <AbsoluteFill>
      {range(n).map((j) => {
        const k = c.step - n + 1 + j;
        const tau = j === n - 1 ? c.stepT : 9;
        const s = sp(tau, { z: 0.55, f: 3 });
        const w = cp(at(c.copy, k));
        // Flayel: real screenshots are WIDE, so the print is wide (image 632x424 = the crop's 1.49:1): nothing is sliced
        // off the sides (user 2026-12-02), and the prints sit in the middle of the frame, not in a corner
        const wide = !!c.x.imgs;
        const x = wide ? 150 + (k % 2) * 60 : 90 + ((k * 211) % 300), y = wide ? 380 + (k % 2) * 560 : 160 + ((k * 389) % 700);
        return (
          <div key={k} style={{ position: 'absolute', left: x, top: y, width: wide ? 680 : 640, padding: 24, paddingBottom: 120, background: '#fbf8f0', boxShadow: '0 20px 40px rgba(0,0,0,0.35)', transform: `rotate(${(rnd(k) - 0.5) * (wide ? 8 : 16)}deg) scale(${mix(1.4, 1, s)})`, opacity: Math.min(1, tau * 10) }}>
            <div style={{ width: wide ? 632 : 592, height: wide ? 424 : 700, overflow: 'hidden' }}><Img src={c.x.imgs ? fimg(at(c.x.imgs as string[], k)) : img(at(PICS, k + c.uses * 3))} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'saturate(0.9) contrast(1.05)' }} /></div>
            <div style={{ position: 'absolute', left: 0, right: 0, bottom: 20, textAlign: 'center' }}><Txt s={w.s} fam={c.F.x} width={560} max={86} color={w.acc ? '#b5312a' : '#1e1a16'} /></div>
            <Tape x={220} y={-28} r={(rnd(k, 3) - 0.5) * 14} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- dates: the tour poster, SOLD OUT lands on each date
const dates: World['modes'][string] = ({ c }) => {
  const cities = c.copy.map((x) => cp(x).s);
  const sold = Math.min(cities.length, c.step + 1);
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 90, top: 120, width: 900, height: 1680, background: '#1e1a16', boxShadow: '0 30px 60px rgba(0,0,0,0.4)', padding: '60px 60px' }}>
        <Txt s={c.title.toUpperCase()} fam={c.F.x} width={780} max={150} color="#f2c14e" />
        <div style={{ fontFamily: c.F.m, fontSize: 30, color: '#efe3c4', textAlign: 'center', letterSpacing: '0.4em', margin: '10px 0 40px' }}>INDIA TOUR 2026</div>
        {cities.map((ct, i) => (
          <div key={i} style={{ position: 'relative', display: 'flex', justifyContent: 'space-between', fontFamily: c.F.d, fontSize: 52, color: '#efe3c4', padding: '10px 0', borderBottom: '2px solid rgba(239,227,196,0.2)' }}>
            <span>{dateOf(i).slice(0, 6)}</span><span>{ct}</span>
            {i < sold ? <div style={{ position: 'absolute', left: '30%', top: 0, border: '6px solid #b5312a', color: '#ff5a4e', fontFamily: c.F.x, fontSize: 40, padding: '0 14px', transform: `rotate(-8deg) scale(${i === sold - 1 ? mix(2, 1, sp(c.stepT, { z: 0.45, f: 4 })) : 1})`, opacity: i === sold - 1 ? Math.min(1, c.stepT * 12) : 1, background: 'rgba(30,26,22,0.8)' }}>SOLD OUT</div> : null}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: 140, top: 300, transform: `rotate(-6deg) scale(${mix(1.6, 1, sp(c.lt, { z: 0.5, f: 4 }))})` }}><Stamp c={c} city="SEE YOU" date="IN YOUR CITY" k={1} size={800} /></div>
      <AbsoluteFill style={{ ...center, top: 1100, bottom: 'auto', justifyContent: 'flex-start', gap: 28 }}>
        <div style={{ opacity: prog(c.lt, 0.6, 1) }}><Txt s={a} fam={c.F.x} width={880} max={80} color="#1e1a16" /></div>
        <div style={{ opacity: prog(c.lt, 1, 1.4), background: '#1e1a16', padding: '14px 40px' }}><Txt s={b} fam={c.F.d} width={620} max={56} color="#efe3c4" /></div>
        <div style={{ opacity: prog(c.lt, 1.4, 1.8) }}><Txt s={`${c.brand} · ${d}`} fam={c.F.m} width={700} max={36} color="#1e1a16" /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const scrapbook: World = { Back, modes: { stamps, map, tickets, photos, dates, end }, punch: 0.9, flash: '#ffffff' };
void EXPO;
