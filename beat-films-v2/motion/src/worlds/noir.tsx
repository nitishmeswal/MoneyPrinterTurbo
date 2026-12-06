/* 18 · NOIR — Trunks. A ransom thriller told through evidence: a ransom note glued together one cut-out letter at a
 * time, a flashlight that finds the clues in the dark, a corkboard where red string connects the pins, a newspaper
 * that spins in and stops on the beat, a clock running out to midnight. Abril / Bodoni / Special Elite. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, Img, Txt, W, at, center, cp, img, range, rgba, rnd } from '../kit';
import { font } from '../fonts';
import type { World } from './types';

const CUT_FONTS = ['abril', 'bodoni', 'bungee', 'anton', 'courier', 'cinzel', 'rye', 'staatliches', 'shrikhand', 'luckiest', 'gloock', 'delagothic'];
const PAPERS = [['#f3ecdc', '#111'], ['#111', '#f3ecdc'], ['#b3121b', '#f3ecdc'], ['#f2c14e', '#111'], ['#e9e1cf', '#b3121b'], ['#d6cfbf', '#111']];
const Letter: React.FC<{ ch: string; k: number; size: number; tau: number }> = ({ ch, k, size, tau }) => {
  const [bg, fg] = PAPERS[Math.floor(rnd(k, 1) * PAPERS.length)];
  const s = sp(tau, { z: 0.5, f: 4 });
  return (
    <span style={{ display: 'inline-block', margin: '0 3px', padding: '2px 8px', background: bg, color: fg, fontFamily: font(CUT_FONTS[Math.floor(rnd(k, 2) * CUT_FONTS.length)]), fontSize: size * (0.8 + 0.35 * rnd(k, 3)), lineHeight: 1.05, transform: `rotate(${(rnd(k, 4) - 0.5) * 16}deg) translateY(${(rnd(k, 5) - 0.5) * 14}px) scale(${mix(1.8, 1, s)})`, opacity: tau > 0 ? Math.min(1, tau * 14) : 0, boxShadow: '3px 4px 0 rgba(0,0,0,0.35)', clipPath: `polygon(${rnd(k, 6) * 6}% 0, 100% ${rnd(k, 7) * 8}%, ${100 - rnd(k, 8) * 6}% 100%, 0 ${100 - rnd(k, 9) * 8}%)` }}>{ch}</span>
  );
};

// ---------------------------------------------------------------- ransom: the note is glued together letter by letter
const ransom: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step)).s;
  const letters = w.split('');
  const per = Math.max(0.04, Math.min(0.12, (c.spb * c.rate * 0.6) / Math.max(1, letters.length)));
  const size = Math.min(230, 1500 / Math.max(3, Math.max(...w.split(' ').map((x) => x.length)) + 1));
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 45%, #2a241c, #0b0a09 75%)' }}>
      <div style={{ position: 'absolute', left: 80, top: 300, width: 920, height: 1300, background: '#e9e1cf', transform: 'rotate(-2deg)', boxShadow: '0 30px 80px rgba(0,0,0,0.7)' }}>
        {range(22).map((i) => <div key={i} style={{ position: 'absolute', left: 60, right: 60, top: 80 + i * 56, height: 2, background: 'rgba(0,0,0,0.06)' }} />)}
      </div>
      <AbsoluteFill style={{ ...center, padding: '0 110px' }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', rowGap: 18 }}>
          {letters.map((ch, i) => (ch === ' ' ? <span key={i} style={{ width: size * 0.4 }} /> : <Letter key={i} ch={ch} k={c.step * 31 + i + c.uses * 97} size={size} tau={c.stepT - i * per} />))}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- flashlight: a beam finds one clue per state in the dark
const CLUES = ['eye', 'city-rain', 'desk', 'tower', 'vinyl'];
const flashlight: World['modes'][string] = ({ c }) => {
  const line = cp(at(c.copy, c.step)).s.replace(/^!/, '');
  const spots = [[300, 520], [760, 760], [330, 1120], [740, 1380], [520, 900], [300, 1500]];
  const [tx, ty] = spots[c.step % spots.length], [px, py] = spots[(c.step + spots.length - 1) % spots.length];
  const m = EIO(prog(c.stepT, 0, 0.5));
  const bx = mix(px, tx, m) + Math.sin(c.t * 3) * 14, by = mix(py, ty, m) + Math.cos(c.t * 2.3) * 10;
  const n = Math.floor(Math.max(0, c.stepT - 0.3) * 28);
  return (
    <AbsoluteFill style={{ background: '#050505' }}>
      <AbsoluteFill style={{ WebkitMaskImage: `radial-gradient(circle 330px at ${bx}px ${by}px, #000 40%, rgba(0,0,0,0.25) 75%, transparent 100%)`, maskImage: `radial-gradient(circle 330px at ${bx}px ${by}px, #000 40%, rgba(0,0,0,0.25) 75%, transparent 100%)` }}>
        <AbsoluteFill style={{ background: '#3b3226' }} />
        {spots.map(([x, y], k) => (
          <div key={k} style={{ position: 'absolute', left: x - 210, top: y - 170, width: 420, padding: 16, paddingBottom: 70, background: '#efe7d6', transform: `rotate(${(rnd(k) - 0.5) * 14}deg)`, boxShadow: '0 10px 20px rgba(0,0,0,0.5)' }}>
            <div style={{ width: 388, height: 260, overflow: 'hidden' }}><Img src={img(CLUES[k % CLUES.length])} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(1) contrast(1.2)' }} /></div>
            <div style={{ position: 'absolute', bottom: 16, left: 20, fontFamily: font('marker'), fontSize: 34, color: '#b3121b' }}>EXHIBIT {String.fromCharCode(65 + k)}</div>
            <div style={{ position: 'absolute', top: -14, left: 190, width: 26, height: 26, borderRadius: '50%', background: '#b3121b', boxShadow: '0 3px 0 #000' }} />
          </div>
        ))}
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: 70, right: 70, bottom: 170, fontFamily: c.F.t, fontSize: 56, color: '#e9e1cf', lineHeight: 1.25, textShadow: '0 2px 10px #000' }}>{line.slice(0, n)}<span style={{ opacity: Math.floor(c.t * 3) % 2 }}>_</span></div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- board: red string links one more pin per state
const board: World['modes'][string] = ({ c }) => {
  const words = c.copy.map((x) => cp(x).s);
  const pins = range(6).map((k) => [170 + ((k * 397) % 740), 300 + ((k * 0.61) % 1) * 1300 + rnd(k) * 120] as [number, number]);
  const linked = Math.min(pins.length - 1, c.step + 1);
  const p = prog(c.stepT, 0, 0.45, EIO);
  return (
    <AbsoluteFill style={{ background: '#8a6a45', backgroundImage: 'radial-gradient(rgba(0,0,0,0.18) 1.5px, transparent 2px)', backgroundSize: '9px 9px' }}>
      {pins.map(([x, y], k) => (
        <div key={k} style={{ position: 'absolute', left: x - 170, top: y - 110, width: 340, minHeight: 200, padding: 22, background: k % 2 ? '#f3ecdc' : '#fff', transform: `rotate(${(rnd(k, 2) - 0.5) * 12}deg)`, boxShadow: '0 12px 20px rgba(0,0,0,0.4)', fontFamily: c.F.t, fontSize: 40, color: '#111', opacity: k <= linked ? 1 : 0.35 }}>
          {k % 3 === 1 ? <div style={{ height: 150, overflow: 'hidden', marginBottom: 8 }}><Img src={img(CLUES[k % CLUES.length])} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(1)' }} /></div> : null}
          {words[k % words.length]}
        </div>
      ))}
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {pins.slice(0, linked + 1).map(([x, y], k) => {
          if (k === 0) return null;
          const [x0, y0] = pins[k - 1];
          const pp = k === linked ? p : 1;
          return <path key={k} d={`M${x0},${y0 - 100} Q${(x0 + x) / 2},${(y0 + y) / 2 - 20} ${mix(x0, x, pp)},${mix(y0 - 100, y - 100, pp)}`} stroke="#c4161c" strokeWidth={6} fill="none" style={{ filter: 'drop-shadow(0 3px 2px rgba(0,0,0,0.5))' }} />;
        })}
        {pins.map(([x, y], k) => <circle key={k} cx={x} cy={y - 100} r={k === linked ? 16 + 8 * c.kick : 14} fill="#c4161c" stroke="#000" strokeWidth={3} />)}
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- headline: the paper spins in and stops on the beat
const headline: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const s = sp(c.stepT, { z: 0.6, f: 1.6 });
  return (
    <AbsoluteFill style={{ background: '#0b0a09' }}>
      <AbsoluteFill style={center}>
        <div style={{ width: 900, height: 1300, background: '#e9e1cf', padding: 40, transform: `rotate(${(1 - s) * 720 + (rnd(c.step) - 0.5) * 6}deg) scale(${mix(0.05, 1, s)})`, boxShadow: '0 40px 100px rgba(0,0,0,0.8)' }}>
          <div style={{ fontFamily: c.F.x, fontWeight: 900, fontSize: 92, textAlign: 'center', borderBottom: '6px double #111', color: '#111' }}>The Daily Ransom</div>
          <div style={{ fontFamily: c.F.m, fontSize: 22, display: 'flex', justifyContent: 'space-between', borderBottom: '2px solid #111', padding: '6px 0', color: '#111' }}><span>NEW YORK</span><span>LATE CITY EDITION</span><span>25¢</span></div>
          <div style={{ marginTop: 20 }}><Txt s={w.s} fam={c.F.d} width={820} max={230} color={w.acc ? '#b3121b' : '#111'} lh={0.95} /></div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 20, marginTop: 30 }}>
            {range(3).map((col) => <div key={col}>{range(16).map((i) => <div key={i} style={{ height: 10, margin: '10px 0', background: 'rgba(0,0,0,0.25)', width: `${70 + rnd(col, i) * 30}%` }} />)}</div>)}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- meter: the clock runs to midnight, a tick per beat
const meter: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const beat = Math.floor(Math.max(0, c.k)) + EIO(Math.min(1, c.ph * 4));
  const sec = (beat * 6) % 360, min = 330 + (c.step / Math.max(1, c.nSteps)) * 30 + prog(c.stepT, 0, 0.4) * (30 / c.nSteps);
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 40%, #2a241c, #0b0a09 70%)' }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <g transform="translate(540,780)">
          <circle r={420} fill="#e9e1cf" stroke="#c9a86a" strokeWidth={22} />
          {range(60).map((i) => <line key={i} x1={0} y1={-390} x2={0} y2={i % 5 ? -370 : -340} stroke="#111" strokeWidth={i % 5 ? 3 : 9} transform={`rotate(${i * 6})`} />)}
          {range(12).map((i) => { const a = ((i * 30 - 90) * Math.PI) / 180; return <text key={i} x={Math.cos(a) * 290} y={Math.sin(a) * 290 + 26} textAnchor="middle" fontFamily={c.F.x} fontSize={74} fill={i === 0 ? '#b3121b' : '#111'}>{['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'][i]}</text>; })}
          <line x1={0} y1={30} x2={0} y2={-220} stroke="#111" strokeWidth={22} strokeLinecap="round" transform={`rotate(${-5})`} />
          <line x1={0} y1={40} x2={0} y2={-330} stroke="#111" strokeWidth={14} strokeLinecap="round" transform={`rotate(${min})`} />
          <line x1={0} y1={60} x2={0} y2={-370} stroke="#b3121b" strokeWidth={5} transform={`rotate(${sec})`} />
          <circle r={20} fill="#b3121b" />
        </g>
      </svg>
      <AbsoluteFill style={{ ...center, top: 1300, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.8, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={900} max={170} color={w.acc ? '#b3121b' : '#e9e1cf'} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill style={{ background: '#0b0a09' }}>
      <AbsoluteFill style={{ ...center, gap: 40 }}>
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', maxWidth: 900 }}>
          {c.brand.split('').map((ch, i) => (ch === ' ' ? <span key={i} style={{ width: 40 }} /> : <Letter key={i} ch={ch} k={i * 7 + 3} size={130} tau={c.lt - i * 0.07} />))}
        </div>
        <div style={{ opacity: prog(c.lt, 1, 1.4) }}><Txt s={a} fam={c.F.x} weight={900} width={860} max={90} color="#e9e1cf" style={{ fontStyle: 'italic' }} /></div>
        <div style={{ opacity: prog(c.lt, 1.4, 1.8), borderTop: '2px solid #c9a86a', borderBottom: '2px solid #c9a86a', padding: '10px 30px' }}><Txt s={b} fam={c.F.t} width={620} max={56} color="#c9a86a" /></div>
        <div style={{ opacity: prog(c.lt, 1.8, 2.2) * 0.6 }}><Txt s={d} fam={c.F.m} width={420} max={32} color="#e9e1cf" /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const noir: World = { modes: { ransom, flashlight, board, headline, meter, end }, punch: 0.9, shake: 1.1, flash: '#e9e1cf' };
void EXPO; void SLAM; void rgba; void H;
void ({} as Ctx);
