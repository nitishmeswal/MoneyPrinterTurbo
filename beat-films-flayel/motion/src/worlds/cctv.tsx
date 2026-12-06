/* 12 · CCTV — NO TRESPASSING. You are watching the security system: a 4-feed monitor wall of corridors with a
 * figure walking through, laser trip-wires that sweep the dark, a keypad that takes one digit per beat and answers
 * ACCESS DENIED / GRANTED, a biometric scan, a red alarm beacon on the drops. Staatliches + mono. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, Cv, H, Img, Txt, W, at, center, cp, fimg, prop, range, rgba, rnd, staticFile } from '../kit';
import type { World } from './types';

const Front: World['Front'] = ({ c }) => {
  const d = new Date(Date.UTC(2026, 11, 12, 2, 13, 0) + c.t * 1000);
  const ts = `12-12-2026  ${String(d.getUTCHours()).padStart(2, '0')}:${String(d.getUTCMinutes()).padStart(2, '0')}:${String(d.getUTCSeconds()).padStart(2, '0')}`;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <AbsoluteFill style={{ background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.25) 0 3px, transparent 3px 6px)' }} />
      <Img src={staticFile(`grain/g${(c.f * 3) % 8}.png`)} style={{ position: 'absolute', width: W, height: H, opacity: 0.12, mixBlendMode: 'screen' }} />
      <div style={{ position: 'absolute', left: 60, top: 60, fontFamily: c.F.m, fontSize: 34, color: '#e9f1e6' }}>CAM {String((c.bi % 9) + 1).padStart(2, '0')} · {c.brand}</div>
      <div style={{ position: 'absolute', right: 60, top: 60, fontFamily: c.F.m, fontSize: 34, color: '#ff2a2a' }}>{Math.floor(c.t * 2) % 2 ? '●' : ' '} REC</div>
      <div style={{ position: 'absolute', left: 60, bottom: 60, fontFamily: c.F.m, fontSize: 34, color: '#e9f1e6' }}>{ts}</div>
    </AbsoluteFill>
  );
};

/** a corridor feed: perspective lines + a figure walking across */
const Feed: React.FC<{ c: Ctx; w: number; h: number; k: number; hot?: boolean }> = ({ c, w, h, k, hot }) => (
  <Cv scale={1} style={{ width: w, height: h }} draw={(g) => {
    const sx = w / W, sy = h / H;
    g.save(); g.scale(1 / sx, 1 / sy); g.scale(sx, sy);
    g.fillStyle = '#0b0f0c'; g.fillRect(0, 0, w, h);
    const vx = w * (0.3 + 0.4 * rnd(k)), vy = h * 0.42;
    g.strokeStyle = 'rgba(190,220,190,0.35)'; g.lineWidth = 2;
    for (const [x, y] of [[0, 0], [w, 0], [0, h], [w, h]]) { g.beginPath(); g.moveTo(x, y); g.lineTo(vx, vy); g.stroke(); }
    for (let i = 1; i < 7; i++) { const t = Math.pow(i / 7, 1.6); g.strokeRect(vx - vx * t, vy - vy * t, w * t, h * t); }
    const tt = ((c.t * 0.18 + rnd(k, 3)) % 1);
    const fx = mix(-0.1, 1.1, tt) * w, s = 0.5 + 0.5 * Math.sin(tt * Math.PI);
    g.fillStyle = hot ? 'rgba(255,60,60,0.85)' : 'rgba(220,230,220,0.8)';
    g.beginPath(); g.arc(fx, h * 0.55 - 120 * s, 22 * s + 6, 0, 7); g.fill();
    g.fillRect(fx - 20 * s - 4, h * 0.55 - 96 * s, 40 * s + 8, 150 * s + 10);
    g.restore();
  }} />
);

// ---------------------------------------------------------------- quad: four feeds, one goes hot per state with a log line
const quad: World['modes'][string] = ({ c }) => {
  const line = cp(at(c.copy, c.step)).s.replace(/^!/, '');
  const hot = c.step % 4;
  const n = Math.floor(Math.max(0, c.stepT) * 34);
  return (
    <AbsoluteFill style={{ background: '#030403' }}>
      {range(4).map((i) => {
        const x = 40 + (i % 2) * 520, y = 200 + Math.floor(i / 2) * 640;
        return (
          <div key={i} style={{ position: 'absolute', left: x, top: y, width: 480, height: 600, overflow: 'hidden', border: `4px solid ${i === hot ? '#ff2a2a' : '#2a2f2a'}`, filter: i === hot ? undefined : 'grayscale(1) brightness(0.8)' }}>
            {/* Flayel: generated security-camera plates (props.py corridor1-4) instead of drawn perspective lines */}
            <Img src={prop(`corridor${((i + c.step) % 4) + 1}.jpg`)} style={{ position: 'absolute', inset: 0, width: 480, height: 600, objectFit: 'cover', transform: `scale(${1.04 + 0.03 * Math.sin(c.t * 0.5 + i)})`, filter: `contrast(1.1) ${i === hot ? 'sepia(1) hue-rotate(-50deg) saturate(3)' : ''}` }} />
            {i === hot && c.x.imgs ? <Img src={fimg(c.x.imgs[c.step % c.x.imgs.length])} style={{ position: 'absolute', left: 30, top: 150, width: 420, height: 300, objectFit: 'cover', opacity: 0.85, filter: 'grayscale(0.4) contrast(1.1)', border: '3px solid #ff2a2a' }} /> : null}
            <div style={{ position: 'absolute', left: 14, top: 10, fontFamily: c.F.m, fontSize: 24, color: i === hot ? '#ff2a2a' : '#9aa69a' }}>CAM {i + 1}{i === hot ? ' · MOTION' : ''}</div>
          </div>
        );
      })}
      <div style={{ position: 'absolute', left: 60, right: 60, top: 1500, fontFamily: c.F.m, fontSize: 54, color: '#e9f1e6', lineHeight: 1.2 }}>
        &gt; {line.slice(0, n)}{Math.floor(c.t * 3) % 2 ? '█' : ''}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- laser: trip-wires sweep the dark, the warning in their light
const laser: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  return (
    <AbsoluteFill style={{ background: '#040202' }}>
      <AbsoluteFill style={center}>
        <div style={{ transform: `scale(${mix(1.3, 1, sp(c.stepT, SLAM))})`, textShadow: `0 0 ${20 + 30 * c.kick}px #ff2a2a` }}><Txt s={w.s} fam={c.F.d} width={940} max={300} color={w.acc ? '#ffd400' : '#ffdede'} /></div>
      </AbsoluteFill>
      <Cv draw={(g) => {
        g.globalCompositeOperation = 'lighter';
        for (let i = 0; i < 9; i++) {
          const y0 = (i / 8) * H, a = Math.sin(c.t * (0.4 + 0.1 * i) + i) * 0.5 + (c.step % 2 ? 0.3 : -0.3) * EIO(Math.min(1, c.stepT * 2));
          const x0 = i % 2 ? 0 : W, x1 = W - x0, y1 = y0 + Math.tan(a) * W * (i % 2 ? 1 : -1);
          for (const [lw, al] of [[18, 0.12], [6, 0.35], [2, 1]] as const) { g.strokeStyle = `rgba(255,40,40,${al * (0.6 + 0.4 * c.kick)})`; g.lineWidth = lw; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); }
        }
      }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- keypad: one digit per beat, then the verdict
const keypad: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const beatsIn = Math.max(0, c.k - c.step * c.rate);
  const digits = Math.min(4, Math.floor(beatsIn * (4 / Math.max(1, c.rate * 0.75))) + 1);
  const code = range(4).map((i) => (i < digits ? String(Math.floor(rnd(c.step, i) * 10)) : '_')).join(' ');
  const done = digits >= 4 && c.stepT > c.spb * c.rate * 0.75;
  const ok = c.step % 3 === 2;
  const pressed = Math.floor(rnd(c.step, digits) * 12);
  return (
    <AbsoluteFill style={{ background: '#0a0a0a' }}>
      <div style={{ position: 'absolute', left: 140, top: 200, width: 800, padding: '24px 40px', background: '#111a12', border: '6px solid #2a2f2a', fontFamily: c.F.m, fontSize: 110, color: done ? (ok ? '#4cff7a' : '#ff2a2a') : '#d8ffd8', textAlign: 'center', letterSpacing: '0.2em' }}>{done ? (ok ? 'GRANTED' : 'DENIED') : code}</div>
      <div style={{ position: 'absolute', left: 190, top: 430, width: 700, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 30 }}>
        {['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#'].map((k, i) => {
          const on = i === pressed && c.ph < 0.35;
          return <div key={k} style={{ height: 170, borderRadius: 24, background: on ? '#ffd400' : '#1c1c1c', boxShadow: on ? '0 0 40px #ffd400' : 'inset 0 -8px 0 #000', fontFamily: c.F.d, fontSize: 100, color: on ? '#000' : '#cfcfcf', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{k}</div>;
        })}
      </div>
      <AbsoluteFill style={{ ...center, top: 1380, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.8, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={900} max={200} color={done && !ok ? '#ff2a2a' : '#e9f1e6'} /></div>
      </AbsoluteFill>
      {done ? <AbsoluteFill style={{ background: ok ? 'rgba(60,255,120,0.12)' : 'rgba(255,40,40,0.18)' }} /> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- scan: a fingerprint is read line by line, MATCH %
const scan: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const bar = ((c.k / 4) % 1);
  return (
    <AbsoluteFill style={{ background: '#050806' }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <defs><clipPath id="fp"><ellipse cx={540} cy={820} rx={300} ry={400} /></clipPath></defs>
        <g clipPath="url(#fp)">
          {range(26).map((i) => {
            const r = 20 + i * 16;
            const d = range(61).map((k) => { const a = (k / 60) * Math.PI * 2; const wob = 1 + 0.06 * Math.sin(a * 3 + i * 0.7) + 0.04 * Math.sin(a * 7 + i); return `${k ? 'L' : 'M'}${540 + Math.cos(a) * r * 0.8 * wob},${860 + Math.sin(a) * r * wob}`; }).join(' ');
            const lit = 220 + bar * 1250 > 860 - r && 220 + bar * 1250 < 860 + r;
            return <path key={i} d={d} fill="none" stroke={lit ? '#4cff7a' : 'rgba(150,200,160,0.35)'} strokeWidth={6} strokeDasharray={i % 3 ? '40 12' : '80 18'} />;
          })}
        </g>
        <rect x={180} y={220 + bar * 1250} width={720} height={8} fill="#4cff7a" style={{ filter: 'drop-shadow(0 0 16px #4cff7a)' }} />
      </svg>
      <div style={{ position: 'absolute', left: 60, top: 160, fontFamily: c.F.m, fontSize: 40, color: '#4cff7a' }}>BIOMETRIC · MATCH {Math.min(99, Math.round(40 + bar * 59))}%</div>
      <AbsoluteFill style={{ ...center, top: 1350, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ opacity: prog(c.stepT, 0, 0.2) }}><Txt s={w.s} fam={c.F.d} width={900} max={210} color={w.acc ? '#ffd400' : '#e9f1e6'} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- alarm (drop): a red beacon sweeps, the word strobes on the beat
const alarm: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const rot = c.t * 400;
  const strobe = c.kick > 0.6;
  return (
    <AbsoluteFill style={{ background: strobe ? '#3a0000' : '#080000' }}>
      <div style={{ position: 'absolute', left: W / 2 - 1600, top: 300 - 1600, width: 3200, height: 3200, background: `conic-gradient(from ${rot}deg, rgba(255,30,30,0.55), transparent 18%, transparent 50%, rgba(255,30,30,0.55) 50%, transparent 68%)`, borderRadius: '50%' }} />
      {/* Flayel: the generated warning beacon (props.py beacon) */}
      <div style={{ position: 'absolute', left: W / 2 - 150, top: 170, width: 300, height: 300, borderRadius: '50%', boxShadow: `0 0 ${140 + 80 * c.kick}px ${50 + 30 * c.kick}px rgba(255,30,30,0.55)` }} />
      <Img src={prop('beacon.png')} style={{ position: 'absolute', left: W / 2 - 170, top: 150, width: 340, height: 340, objectFit: 'contain', filter: `brightness(${1 + 0.5 * c.kick})` }} />
      <AbsoluteFill style={{ ...center, top: 600 }}>
        <div style={{ transform: `scale(${mix(1.5, 1, sp(c.stepT, SLAM))})`, background: strobe ? '#ff2a2a' : 'transparent', padding: '0 30px' }}><Txt s={w.s} fam={c.F.d} width={960} max={380} color={strobe ? '#000' : '#fff'} /></div>
        <div style={{ marginTop: 30, background: `repeating-linear-gradient(-45deg, #ffd400 0 40px, #000 40px 80px)`, width: W, height: 70, transform: `translateX(${((c.t * 300) % 113) - 56}px)` }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill style={{ background: '#050505' }}>
      <AbsoluteFill style={{ ...center, gap: 34 }}>
        <div style={{ border: '8px solid #ffd400', padding: '20px 40px', transform: `scale(${mix(0.7, 1, sp(c.lt, SNAPPY))})` }}><Txt s={c.brand} fam={c.F.d} width={700} max={200} color="#ffd400" /></div>
        <div style={{ opacity: prog(c.lt, 0.6, 1) }}><Txt s={a} fam={c.F.d} width={860} max={110} color="#fff" /></div>
        <div style={{ opacity: prog(c.lt, 1, 1.4) }}><Txt s={b} fam={c.F.m} width={700} max={56} color="#e9f1e6" /></div>
        <div style={{ opacity: prog(c.lt, 1.4, 1.8) * 0.7 }}><Txt s={d} fam={c.F.m} width={700} max={40} color="#e9f1e6" /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const cctv: World = { Front, modes: { quad, laser, keypad, scan, alarm, end }, punch: 0.9, flash: '#ff2a2a' };
void EXPO; void rgba;
