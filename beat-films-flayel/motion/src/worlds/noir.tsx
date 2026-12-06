/* 18 · NOIR — Trunks. A ransom thriller told through evidence: a ransom note glued together one cut-out letter at a
 * time, a flashlight that finds the clues in the dark, a corkboard where red string connects the pins, a newspaper
 * that spins in and stops on the beat, a clock running out to midnight. Abril / Bodoni / Special Elite. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, GEO, H, Img, RealDial, Txt, W, at, center, cp, img, prop, range, rgba, rnd, staticFile } from '../kit';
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
      <div style={{ position: 'absolute', left: 80, top: 300, width: 920, height: 1300, background: `#e9e1cf url(${staticFile('flayel/paper.png')}) center / cover`, transform: 'rotate(-2deg)', boxShadow: '0 30px 80px rgba(0,0,0,0.7)' }}>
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
/** Flayel: x.imgs = real screenshots (public/flayel/...) for the exhibits, x.labels = their marker captions */
const clue = (c: Ctx, k: number) => (c.x.imgs ? staticFile(`flayel/${c.x.imgs[k % c.x.imgs.length]}`) : img(CLUES[k % CLUES.length]));
const flashlight: World['modes'][string] = ({ c }) => {
  const line = cp(at(c.copy, c.step)).s.replace(/^!/, '');
  // Flayel: x.big = real screenshots as exhibits, so the cards are bigger and the first two sit apart
  const big = c.x.big ?? 1;
  const spots = c.x.big ? [[370, 640], [700, 1220], [280, 1700], [900, 1760], [1010, 220], [120, 1240]] : [[300, 520], [760, 760], [330, 1120], [740, 1380], [520, 900], [300, 1500]];
  const [tx, ty] = spots[c.step % spots.length], [px, py] = spots[(c.step + spots.length - 1) % spots.length];
  const m = EIO(prog(c.stepT, 0, 0.5));
  const bx = mix(px, tx, m) + Math.sin(c.t * 3) * 14, by = mix(py, ty, m) + Math.cos(c.t * 2.3) * 10;
  const n = Math.floor(Math.max(0, c.stepT - 0.3) * 28);
  return (
    <AbsoluteFill style={{ background: '#050505' }}>
      <AbsoluteFill style={{ WebkitMaskImage: `radial-gradient(circle ${330 * big}px at ${bx}px ${by}px, #000 40%, rgba(0,0,0,0.25) 75%, transparent 100%)`, maskImage: `radial-gradient(circle ${330 * big}px at ${bx}px ${by}px, #000 40%, rgba(0,0,0,0.25) 75%, transparent 100%)` }}>
        <AbsoluteFill style={{ background: '#3b3226' }} />
        {spots.map(([x, y], k) => (
          <div key={k} style={{ position: 'absolute', left: x - 210 * big, top: y - 170 * big, width: 420 * big, padding: 16, paddingBottom: 70, background: '#efe7d6', transform: `rotate(${(rnd(k) - 0.5) * (big > 1 ? 8 : 14)}deg)`, boxShadow: '0 10px 20px rgba(0,0,0,0.5)' }}>
            <div style={{ width: 420 * big - 32, height: (420 * big - 32) * 0.67, overflow: 'hidden' }}><Img src={clue(c, k)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: c.x.pos?.[k % (c.x.pos?.length || 1)] ?? 'center', filter: c.x.imgs ? 'grayscale(0.6) contrast(1.15)' : 'grayscale(1) contrast(1.2)' }} /></div>
            <div style={{ position: 'absolute', bottom: 16, left: 20, fontFamily: font('marker'), fontSize: 34 * Math.sqrt(big), color: '#b3121b' }}>{c.x.labels?.[k] ?? `EXHIBIT ${String.fromCharCode(65 + k)}`}</div>
            <div style={{ position: 'absolute', top: -14, left: 190, width: 26, height: 26, borderRadius: '50%', background: '#b3121b', boxShadow: '0 3px 0 #000' }} />
          </div>
        ))}
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: 70, right: 70, bottom: 170, fontFamily: c.F.t, fontSize: 56, color: '#e9e1cf', lineHeight: 1.25, textShadow: '0 2px 10px #000' }}>{line.slice(0, n)}<span style={{ opacity: Math.floor(c.t * 3) % 2 }}>_</span></div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- board: red string links one more pin per state
/** Flayel: x.hub = a blue card in the middle; one pin per state gets its string to the hub (the memory layer) */
const HUB_PINS: [number, number][] = [[270, 560], [810, 640], [250, 1420], [830, 1480], [540, 1700], [540, 420]];
const boardHub: World['modes'][string] = ({ c }) => {
  const words = c.copy.map((x) => cp(x).s);
  const hx = 540, hy = 1030;
  const linkedF = (k: number) => prog(c.lt, c.at(k * c.rate), c.at(k * c.rate) + 0.4, EIO);
  const hubOn = sp(c.lt - c.at(words.length * c.rate), SLAM);
  const allIn = c.lt >= c.at(words.length * c.rate);
  return (
    <AbsoluteFill style={{ background: '#8a6a45' }}>
      <Img src={prop('cork.jpg')} style={{ position: 'absolute', inset: 0, width: W, height: H, objectFit: 'cover' }} />
      {words.map((w, k) => {
        const [x, y] = HUB_PINS[k % HUB_PINS.length];
        const on = c.lt >= c.at(k * c.rate);
        const s = sp(c.lt - c.at(k * c.rate), { z: 0.5, f: 4 });
        return (
          <div key={k} style={{ position: 'absolute', left: x - 190, top: y - 80, width: 380, padding: '30px 18px', background: `url(${prop('indexcard.png')}) center / 100% 100% no-repeat`, transform: `rotate(${(rnd(k, 2) - 0.5) * 10}deg) scale(${on ? mix(1.25, 1, s) : 1})`, boxShadow: '0 12px 20px rgba(0,0,0,0.4)', fontFamily: c.F.t, fontSize: 46, color: '#111', textAlign: 'center', opacity: on ? 1 : 0.28 }}>
            {w}
          </div>
        );
      })}
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {words.map((_, k) => {
          const [x, y] = HUB_PINS[k % HUB_PINS.length];
          const pp = linkedF(k);
          if (pp <= 0) return null;
          const px = x, py = y - 78;
          return <path key={k} d={`M${px},${py} Q${(px + hx) / 2},${(py + hy) / 2 + 40} ${mix(px, hx, pp)},${mix(py, hy, pp)}`} stroke={allIn ? '#1D6FE0' : '#c4161c'} strokeWidth={7} fill="none" style={{ filter: 'drop-shadow(0 3px 2px rgba(0,0,0,0.5))' }} />;
        })}
      </svg>
      {/* real push pins (generated); they turn Flayel-blue when every clue is connected */}
      {words.map((_, k) => {
        const [x, y] = HUB_PINS[k % HUB_PINS.length];
        const pop = c.lt >= c.at(k * c.rate) && c.lt < c.at(k * c.rate) + 0.3 ? 1 + 0.4 * c.kick : 1;
        return <Img key={k} src={prop('pushpin.png')} style={{ position: 'absolute', left: x - 34, top: y - 78 - 58, width: 68, height: 68, objectFit: 'contain', transform: `scale(${pop})`, filter: `${allIn ? 'hue-rotate(215deg) saturate(1.4)' : ''} drop-shadow(0 4px 3px rgba(0,0,0,0.5))` }} />;
      })}
      <div style={{ position: 'absolute', left: hx - 250, top: hy - 95, width: 500, height: 190, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18, background: allIn ? '#1D6FE0' : '#e9e1cf', border: '4px solid #111', transform: `rotate(-2deg) scale(${allIn ? mix(1.4, 1, hubOn) : 0.92})`, boxShadow: '0 18px 30px rgba(0,0,0,0.5)' }}>
        <Img src={staticFile('flayel/bird.png')} style={{ width: 96, height: 96, objectFit: 'contain' }} />
        <div style={{ fontFamily: font('outfit'), fontWeight: 800, fontSize: 70, letterSpacing: '0.14em', color: allIn ? '#fff' : '#111' }}>{c.x.hub}</div>
      </div>
      {c.x.title ? (
        <div style={{ position: 'absolute', left: 0, right: 0, top: 300, display: 'flex', justifyContent: 'center', opacity: allIn ? 1 : 0, transform: `scale(${mix(0.7, 1, hubOn)})` }}>
          <div style={{ background: '#111', color: '#e9e1cf', fontFamily: c.F.t, fontSize: 46, padding: '12px 26px', transform: 'rotate(-1deg)' }}>{c.x.title}</div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

const board: World['modes'][string] = ({ c }) => {
  if (c.x.hub) return boardHub({ c });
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
        <div style={{ width: 900, height: 1300, background: `#e9e1cf url(${prop('newsprint.jpg')}) center / cover`, padding: 40, transform: `rotate(${(1 - s) * 720 + (rnd(c.step) - 0.5) * 6}deg) scale(${mix(0.05, 1, s)})`, boxShadow: '0 40px 100px rgba(0,0,0,0.8)' }}>
          <div style={{ fontFamily: c.F.x, fontWeight: 900, fontSize: 92, textAlign: 'center', borderBottom: '6px double #111', color: '#111' }}>{c.x.mast ?? 'The Daily Ransom'}</div>
          <div style={{ fontFamily: c.F.m, fontSize: 22, display: 'flex', justifyContent: 'space-between', borderBottom: '2px solid #111', padding: '6px 0', color: '#111' }}>{(c.x.dateline ?? ['NEW YORK', 'LATE CITY EDITION', '25¢']).map((s: string, i: number) => <span key={i}>{s}</span>)}</div>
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
      {/* Flayel: a real antique clock + real iron hands (props.py clock, clockhand); only the thin second hand is drawn */}
      <RealDial name="clock" size={880} cx={540} cy={780} />
      <Hand cx={540} cy={780} len={GEO.clock.r * 880 * 0.55} rot={-5} thick={1.25} />
      <Hand cx={540} cy={780} len={GEO.clock.r * 880 * 0.82} rot={min} thick={0.9} />
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <g transform="translate(540,780)">
          <line x1={0} y1={50} x2={0} y2={-GEO.clock.r * 880 * 0.9} stroke="#b3121b" strokeWidth={5} transform={`rotate(${sec})`} />
          <circle r={16} fill="#b3121b" />
        </g>
      </svg>
      <AbsoluteFill style={{ ...center, top: 1300, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.8, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={900} max={170} color={w.acc ? '#b3121b' : '#e9e1cf'} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** the generated iron clock hand, pivot at 82% of its height (just above the counterweight) */
const Hand: React.FC<{ cx: number; cy: number; len: number; rot: number; thick: number }> = ({ cx, cy, len, rot, thick }) => {
  const h = len / 0.82, w = h * 0.12 * thick;
  return <Img src={prop('clockhand.png')} style={{ position: 'absolute', left: cx - w / 2, top: cy - 0.82 * h, width: w, height: h, objectFit: 'fill', transformOrigin: '50% 82%', transform: `rotate(${rot}deg)`, filter: 'drop-shadow(4px 6px 4px rgba(0,0,0,0.45))' }} />;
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
