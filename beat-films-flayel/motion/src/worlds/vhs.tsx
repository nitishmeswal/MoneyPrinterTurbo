/* 07 · VHS — Instant Crush. A found home-video world: real photographs played back off tape (chroma bleed, tracking
 * band, scanlines, OSD date stamp), polaroids dropped on a table, rewinds, a CRT that changes channel per state,
 * subtitles in lower case. Instrument Serif + VT323. */
import React from 'react';
import { Ctx, EIO, EXPO, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, H, Img, Txt, W, at, center, cp, fimg, geoBox, img, prop, range, rgba, rnd, staticFile } from '../kit';
import type { World } from './types';

const PICS = ['moon', 'city-rain', 'wave', 'piano', 'vinyl', 'coffee-pour', 'forest-fog', 'skater', 'summit', 'eye', 'desert-road', 'tower'];
/** Flayel: c.x.imgs = the topic's real screenshots + MPT2 stills (public/flayel/...) */
let curImgs: string[] | undefined;
const pic = (k: number) => (curImgs ? fimg(at(curImgs, k)) : img(at(PICS, k)));

/** a photo played off tape: slow push-in + RGB bleed */
const Tape: React.FC<{ c: Ctx; k: number; style?: React.CSSProperties; bleed?: number }> = ({ c, k, style, bleed = 6 }) => {
  curImgs = c.x.imgs;
  const z = 1.08 + 0.08 * prog(c.stepT, 0, 6, (x) => x);
  const base: React.CSSProperties = { position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})` };
  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', ...style }}>
      <Img src={pic(k)} style={{ ...base, filter: 'saturate(0.85) contrast(1.05) sepia(0.15)' }} />
      <Img src={pic(k)} style={{ ...base, transform: `scale(${z}) translateX(${bleed}px)`, mixBlendMode: 'screen', opacity: 0.35, filter: 'sepia(1) saturate(6) hue-rotate(-50deg)' }} />
      <Img src={pic(k)} style={{ ...base, transform: `scale(${z}) translateX(${-bleed}px)`, mixBlendMode: 'screen', opacity: 0.3, filter: 'sepia(1) saturate(6) hue-rotate(150deg)' }} />
    </div>
  );
};

/** the tape overlay that sits over everything: scanlines, tracking band, OSD */
const Front: World['Front'] = ({ c }) => {
  const band = (c.t * 0.13) % 1.3;
  const d = new Date(Date.UTC(1999, 5, 14, 22, 42, 0) + c.t * 1000);
  const hh = d.getUTCHours() % 12 || 12, mm = String(d.getUTCMinutes()).padStart(2, '0'), ss = String(d.getUTCSeconds()).padStart(2, '0');
  const rew = c.kind === 'drop' || c.tier === 3;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <AbsoluteFill style={{ background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.22) 0 2px, transparent 2px 4px)' }} />
      <div style={{ position: 'absolute', left: 0, top: (band - 0.15) * H, width: W, height: 70, background: 'linear-gradient(180deg, transparent, rgba(255,255,255,0.12), rgba(255,255,255,0.28), transparent)', filter: 'blur(2px)' }} />
      <div style={{ position: 'absolute', left: 70, top: 250, fontFamily: c.F.m, fontSize: 64, color: '#f3f3f3', textShadow: '3px 3px 0 rgba(0,0,0,0.6)' }}>{rew ? '▶▶ SP' : 'PLAY ▶'}</div>
      <div style={{ position: 'absolute', right: 70, top: 90, fontFamily: c.F.m, fontSize: 54, color: '#f3f3f3', textShadow: '3px 3px 0 rgba(0,0,0,0.6)' }}>{Math.floor(c.t * 2) % 2 ? '●' : '○'} REC</div>
      <div style={{ position: 'absolute', left: 70, bottom: 110, fontFamily: c.F.m, fontSize: 54, color: '#f3f3f3', textShadow: '3px 3px 0 rgba(0,0,0,0.6)', lineHeight: 1 }}>
        <div>JUN. 14 1999</div>
        <div>{hh}:{mm}:{ss} PM</div>
      </div>
      <div style={{ position: 'absolute', right: 70, bottom: 110, fontFamily: c.F.m, fontSize: 44, color: '#f3f3f3', opacity: 0.8 }}>{String(Math.floor(c.t / 60)).padStart(2, '0')}:{String(Math.floor(c.t % 60)).padStart(2, '0')}</div>
    </AbsoluteFill>
  );
};

/** subtitle line: words appear on the beat */
const Sub: React.FC<{ c: Ctx; s: string; y?: number; size?: number }> = ({ c, s, y = 1330, size = 92 }) => {
  const ws = s.split(' ');
  const shown = Math.max(1, Math.min(ws.length, Math.floor(Math.max(0, c.stepT) / (c.spb * 0.5)) + 1));
  const acc = s.includes('*');
  return (
    <div style={{ position: 'absolute', left: 80, right: 80, top: y, textAlign: 'center', fontFamily: c.F.d, fontSize: size, lineHeight: 1.05, color: '#fff7e6', textShadow: '0 0 2px #000, 3px 3px 0 rgba(0,0,0,0.85)' }}>
      {ws.slice(0, shown).map((w, i) => <span key={i} style={{ color: w.startsWith('*') ? '#ffd36b' : undefined, fontStyle: w.startsWith('*') ? 'italic' : undefined }}>{w.replace('*', '')} </span>)}
      {void acc}
    </div>
  );
};

// ---------------------------------------------------------------- tape: home footage + a subtitle per state
const tape: World['modes'][string] = ({ c }) => (
  <AbsoluteFill>
    <Tape c={c} k={c.step + c.uses * 3} />
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,0.15), rgba(0,0,0,0) 40%, rgba(0,0,0,0.55))' }} />
    <Sub c={c} s={at(c.copy, c.step)} />
  </AbsoluteFill>
);

// ---------------------------------------------------------------- polaroid: a photo lands on the table per state, captioned
const polaroid: World['modes'][string] = ({ c }) => (curImgs = c.x.imgs,
  <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 40%, #3a2a24, #120d0c 75%)' }}>
    {range(Math.min(c.step + 1, 5)).map((j) => {
      const k = c.step - Math.min(c.step, 4) + j;
      const top = k === c.step;
      const tau = top ? c.stepT : 9;
      const s = sp(tau, { z: 0.6, f: 2.2 });
      const rot = (rnd(k, 3) - 0.5) * 22;
      const w = cp(at(c.copy, k));
      return (
        <div key={k} style={{ position: 'absolute', left: W / 2 - 330 + (rnd(k, 1) - 0.5) * (curImgs ? 120 : 160), top: (curImgs ? 520 : 330) + (rnd(k, 2) - 0.5) * 200, width: 660, padding: '30px 30px 150px', background: '#f4efe6', boxShadow: '0 30px 60px rgba(0,0,0,0.6)', transform: `translateY(${(1 - s) * -900}px) rotate(${rot * (curImgs ? 0.5 : 1) + (1 - s) * 30}deg) scale(${mix(1.25, 1, s)})` }}>
          {/* Flayel: a wide instant print for a wide screenshot (600x402 = the crop's 1.49:1), so the UI is never sliced */}
          <div style={{ width: 600, height: curImgs ? 402 : 640, position: 'relative', overflow: 'hidden', filter: `brightness(${top ? mix(2.2, 1, prog(tau, 0.1, 1.6)) : 1}) saturate(0.8)` }}>
            <Img src={pic(k * 5 + 2 + c.uses * 7)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          </div>
          <div style={{ position: 'absolute', left: 0, right: 0, bottom: 34, textAlign: 'center', fontFamily: c.F.d, fontStyle: 'italic', fontSize: 84, color: w.acc ? '#c23a32' : '#2a1f1d' }}>{w.s}</div>
        </div>
      );
    })}
  </AbsoluteFill>
);

// ---------------------------------------------------------------- rewind: footage scrubs back, frames strobe on the beat
const rewind: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const jitter = (rnd(c.f, 1) - 0.5) * 40;
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', inset: 0, filter: 'blur(1px)' }}>
        {range(3).map((i) => (
          <div key={i} style={{ position: 'absolute', left: 0, top: (i * H) / 3, width: W, height: H / 3, overflow: 'hidden' }}>
            <div style={{ position: 'absolute', left: -((c.t * 1800 + i * 500) % W) + jitter * (i - 1), top: -(i * H) / 3, width: W * 2, height: H, display: 'flex' }}>
              <div style={{ position: 'relative', width: W, height: H }}><Tape c={c} k={c.step + i} bleed={18} /></div>
              <div style={{ position: 'relative', width: W, height: H }}><Tape c={c} k={c.step + i + 1} bleed={18} /></div>
            </div>
          </div>
        ))}
      </div>
      <AbsoluteFill style={{ background: rgba('#000000', 0.35) }} />
      <AbsoluteFill style={center}>
        <div style={{ fontFamily: c.F.m, fontSize: 90, color: '#fff', marginBottom: 20 }}>◀◀ REW</div>
        <div style={{ transform: `scale(${1 + 0.12 * c.kick})` }}><Txt s={w.s} fam={c.F.d} width={900} max={320} color={w.acc ? '#ffd36b' : '#fff7e6'} style={{ fontStyle: 'italic', textShadow: '6px 0 0 rgba(255,60,60,0.6), -6px 0 0 rgba(60,200,255,0.6)' }} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- crt: a TV in a dark room changes channel per state
const crt: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const snow = 1 - prog(c.stepT, 0, 0.16);
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 45%, #2a2030, #07060a 70%)' }}>
      {/* Flayel: a real 90s CRT (props.py crt); the tape plays inside its measured glass */}
      {(() => { const g = geoBox('crt', 1000, 540, 800); return (<>
      <Img src={prop('crt.png')} style={{ position: 'absolute', left: g.left, top: g.top, width: g.w, height: g.h, filter: 'drop-shadow(0 40px 60px rgba(0,0,0,0.8))' }} />
      <div style={{ position: 'absolute', left: g.box.x, top: g.box.y }}>
        <div style={{ position: 'absolute', left: 0, top: 0, width: g.box.w, height: g.box.h, borderRadius: '6% / 9%', overflow: 'hidden', background: '#000', boxShadow: `0 0 ${60 + 40 * c.kick}px ${rgba('#9fd3ff', 0.35)}` }}>
          <Tape c={c} k={c.step * 3 + 1} bleed={10} />
          <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.75))' }} />
          {snow > 0 ? <AbsoluteFill style={{ backgroundColor: '#888', opacity: snow }}><Img src={staticFile(`grain/g${c.f % 8}.png`)} style={{ width: '100%', height: '100%', filter: 'contrast(4) grayscale(1)' }} /></AbsoluteFill> : null}
          <div style={{ position: 'absolute', right: 40, top: 30, fontFamily: c.F.m, fontSize: 70, color: '#7dff7d', textShadow: '0 0 10px #3f3' }}>CH {String((c.step % 12) + 2).padStart(2, '0')}</div>
          <AbsoluteFill style={center}><Txt s={w.s} fam={c.F.d} width={g.box.w * 0.85} max={200} color="#fff7e6" style={{ fontStyle: 'italic', textShadow: '0 4px 20px rgba(0,0,0,0.8)' }} /></AbsoluteFill>
        </div>
      </div>
      </>); })()}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- heart: soft light leaks, lines settle in like a diary
const heart: World['modes'][string] = ({ c }) => {
  const shown = Math.min(c.copy.length, c.step + 1);
  return (
    <AbsoluteFill style={{ background: 'linear-gradient(170deg, #3b1f2a, #120c14)' }}>
      {range(3).map((i) => (
        <div key={i} style={{ position: 'absolute', left: -300 + Math.sin(c.t * 0.3 + i * 2) * 300, top: 200 + i * 520, width: 1000, height: 700, borderRadius: '50%', background: rgba(['#ff6b5a', '#ffd36b', '#ff9ec7'][i], 0.28), filter: 'blur(120px)', transform: `scale(${1 + 0.15 * c.kick})` }} />
      ))}
      <AbsoluteFill style={{ ...center, gap: 30 }}>
        {c.copy.slice(0, shown).map((x, i) => {
          const w = cp(x);
          const tau = i === shown - 1 ? c.stepT : 9;
          return <div key={i} style={{ opacity: prog(tau, 0, 0.6), filter: `blur(${(1 - prog(tau, 0, 0.6, EXPO)) * 14}px)` }}><Txt s={w.s} fam={c.F.d} width={i % 2 ? 700 : 940} max={i % 2 ? 110 : 220} color={w.acc ? '#ffd36b' : '#fff1e6'} style={{ fontStyle: i % 2 ? 'italic' : 'normal' }} /></div>;
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill style={{ background: '#05040a' }}>
      <div style={{ position: 'absolute', inset: 0, opacity: 0.35 * (1 - prog(c.lt, 0, 3)) }}><Tape c={c} k={0} /></div>
      <AbsoluteFill style={{ ...center, gap: 34 }}>
        <div style={{ fontFamily: c.F.m, fontSize: 90, color: '#fff' }}>■ STOP</div>
        <Txt s={a} fam={c.F.d} width={900} max={130} color="#fff1e6" style={{ fontStyle: 'italic' }} />
        <div style={{ opacity: prog(c.lt, 0.8, 1.2) }}><Txt s={b} fam={c.F.m} width={600} max={70} color="#ffd36b" /></div>
        <div style={{ opacity: prog(c.lt, 1.2, 1.6) * 0.7 }}><Txt s={`${c.brand} · ${d}`} fam={c.F.m} width={700} max={44} color="#fff" /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const vhs: World = { Front, modes: { tape, polaroid, rewind, crt, heart, end }, punch: 0.6, shake: 0.6, flash: '#fff1e6' };
void EIO; void SNAPPY;
