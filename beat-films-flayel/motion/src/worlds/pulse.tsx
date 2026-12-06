/* 05 · PULSE — GRIT. The film is a workout's data: an ECG whose spikes ARE the song's beats, activity rings that
 * close, a barbell that loads a plate per beat with a rep counter, hazard stripes that chop the word, the app's
 * live screen. Anton + Big Shoulders, charcoal + safety orange. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, Cv, H, Img, Txt, W, at, center, cp, geoBox, prop, range, rgba } from '../kit';
import type { World } from './types';

/** QRS-ish spike shape around dt = 0 (seconds) */
const qrs = (dt: number) => {
  if (dt < -0.12 || dt > 0.3) return 0;
  if (dt < -0.06) return Math.sin(((dt + 0.12) / 0.06) * Math.PI) * 0.12;
  if (dt < -0.02) return -0.15 * Math.sin(((dt + 0.06) / 0.04) * Math.PI);
  if (dt < 0.02) return Math.sin(((dt + 0.02) / 0.04) * Math.PI);
  if (dt < 0.06) return -0.3 * Math.sin(((dt - 0.02) / 0.04) * Math.PI);
  if (dt > 0.12 && dt < 0.28) return Math.sin(((dt - 0.12) / 0.16) * Math.PI) * 0.2;
  return 0;
};
const beatsNear = (c: Ctx, t0: number, t1: number) => c.beats.filter((b) => b > t0 - 0.4 && b < t1 + 0.4);

// ---------------------------------------------------------------- ecg: the trace spikes on the song's real beats
const ecg: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const span = 3.2;
  const bpm = Math.round(60 / c.spb);
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        g.strokeStyle = rgba(c.P.ink, 0.06); g.lineWidth = 1;
        for (let x = 0; x < W; x += 40) { g.beginPath(); g.moveTo(x, 600); g.lineTo(x, 1300); g.stroke(); }
        for (let y = 600; y <= 1300; y += 40) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
        const bs = beatsNear(c, c.t - span, c.t);
        g.strokeStyle = c.P.acc; g.lineWidth = 7; g.shadowColor = c.P.acc; g.shadowBlur = 18; g.lineJoin = 'round';
        g.beginPath();
        for (let i = 0; i <= 360; i++) {
          const tx = c.t - span + (i / 360) * span;
          let v = 0;
          for (const b of bs) v += qrs(tx - b);
          const x = (i / 360) * (W - 120) + 20, y = 950 - v * 300 * (0.7 + 0.5 * c.tier / 3);
          i ? g.lineTo(x, y) : g.moveTo(x, y);
        }
        g.stroke();
        g.shadowBlur = 30; g.fillStyle = '#fff';
        g.beginPath(); g.arc(W - 100, 950, 12 + 10 * c.kick, 0, 7); g.fill();
        g.shadowBlur = 0;
      }} />
      <div style={{ position: 'absolute', right: 80, top: 260, display: 'flex', alignItems: 'baseline', gap: 16 }}>
        <div style={{ fontFamily: c.F.x, fontWeight: 900, fontSize: 220, color: c.P.ink, lineHeight: 0.9, transform: `scale(${1 + 0.05 * c.kick})`, transformOrigin: 'left bottom' }}>{bpm}</div>
        <div style={{ fontFamily: c.F.m, fontSize: 36, color: c.P.acc }}>BPM ♥</div>
      </div>
      <AbsoluteFill style={{ ...center, top: 1380, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `translateY(${(1 - sp(c.stepT, SNAPPY)) * 80}px)`, opacity: prog(c.stepT, 0, 0.12) }}><Txt s={w.s} fam={c.F.d} width={940} max={w.lines.length > 2 ? 150 : w.lines.length > 1 ? 190 : 230} color={w.acc ? c.P.acc : c.P.ink} /></div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- rings: three activity rings close across the block
const rings: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const base = (c.step + prog(c.stepT, 0, c.spb * c.rate, EIO)) / c.nSteps;
  const cols = [c.P.acc, '#c6ff3d', '#3ad6ff'];
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {cols.map((col, i) => {
          const r = 400 - i * 105, p = Math.min(1.25, base * (1.25 - i * 0.12));
          return (
            <g key={i} transform={`translate(540,800) rotate(-90)`}>
              <circle r={r} fill="none" stroke={rgba(col, 0.16)} strokeWidth={84} />
              <circle r={r} fill="none" stroke={col} strokeWidth={84} strokeLinecap="round" pathLength={1} strokeDasharray={`${Math.min(1, p)} 1`} />
              {p > 1 ? <circle r={r} fill="none" stroke={col} strokeWidth={84} strokeLinecap="round" pathLength={1} strokeDasharray={`${p - 1} 1`} style={{ filter: 'brightness(1.3) drop-shadow(0 0 10px #000)' }} /> : null}
            </g>
          );
        })}
      </svg>
      <AbsoluteFill style={{ ...center, top: 1300, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ transform: `scale(${mix(0.8, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={900} max={w.lines.length > 2 ? 130 : w.lines.length > 1 ? 170 : 220} color={c.P.ink} /></div>
        <div style={{ fontFamily: c.F.m, fontSize: 30, color: c.P.acc, letterSpacing: '0.3em', marginTop: 12 }}>{Math.round(base * 100)}% · {c.brand}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- reps: a plate loads on each beat, the rep counter ticks
const reps: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const beat = Math.max(0, Math.floor(c.k));
  const loaded = (beat % 8) + 1;
  const lift = Math.sin(Math.min(1, c.ph * 1.4) * Math.PI) * (c.tier >= 2 ? 1 : 0.5);
  return (
    <AbsoluteFill>
      {/* Flayel: a real loaded barbell (props.py barbell) lifted on every beat */}
      <Img src={prop('barbell.png')} style={{ position: 'absolute', left: 30, top: 800, width: W - 60, height: 420, objectFit: 'contain', transform: `translateY(${-lift * 180}px) rotate(${Math.sin(c.k * Math.PI) * 1.2}deg)`, filter: 'drop-shadow(0 30px 30px rgba(0,0,0,0.6))' }} />
      {void loaded}
      <div style={{ ...center, top: 220, bottom: 'auto' }}>
        <div style={{ fontFamily: c.F.m, fontSize: 34, color: c.P.acc, letterSpacing: '0.35em' }}>REP</div>
        <div style={{ fontFamily: c.F.x, fontWeight: 900, fontSize: 380, lineHeight: 0.85, color: c.P.ink, transform: `scale(${1 + 0.08 * c.kick})` }}>{String(beat + 1).padStart(2, '0')}</div>
      </div>
      <AbsoluteFill style={{ ...center, top: 1360, bottom: 'auto', justifyContent: 'flex-start' }}><Txt s={w.s} fam={c.F.d} width={900} max={170} color={w.acc ? c.P.acc : c.P.ink} /></AbsoluteFill>
      <div style={{ position: 'absolute', left: 80, bottom: 120, fontFamily: c.F.m, fontSize: 30, color: rgba(c.P.ink, 0.6) }}>{loaded * 20 + 20} KG</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- stripes (drop): hazard stripes race, the word is chopped in 3
const stripes: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const off = (c.t * 900) % 160;
  const sl = (i: number) => (i - 1) * 60 * (1 - sp(c.stepT, SLAM)) * (c.step % 2 ? 1 : -1) + (i - 1) * 14 * c.kick;
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: -400, top: -400, width: W + 800, height: H + 800, transform: 'rotate(-30deg)', background: `repeating-linear-gradient(90deg, ${c.P.acc} 0 80px, ${c.P.bg} 80px 160px)`, backgroundPosition: `${off}px 0`, opacity: 0.9 }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: H / 2 - 330, height: 660, background: c.P.bg }} />
      {[0, 1, 2].map((i) => (
        <AbsoluteFill key={i} style={{ ...center, clipPath: `inset(${H / 2 - 330 + i * 220}px 0 ${H - (H / 2 - 330 + (i + 1) * 220)}px 0)`, transform: `translateX(${sl(i) * 3}px)` }}>
          <Txt s={w.s} fam={c.F.d} width={1000} max={w.lines.length > 1 ? 330 : 560} color={i === 1 && w.acc ? c.P.acc : c.P.ink} lh={0.82} />
        </AbsoluteFill>
      ))}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- app: the phone screen live in the workout
const app: World['modes'][string] = ({ c }) => {
  const items = c.copy;
  const cur = c.step % items.length;
  const hr = Math.round(120 + 50 * c.e('rms') + 10 * c.kick);
  const el = c.t;
  // Flayel: the real phone (props.py phone); the app lives inside its measured screen
  const g = geoBox('phone', 700, 540, 960);
  const sc = g.box.w / 620;
  return (
    <AbsoluteFill style={{ transform: `rotate(${-3 + 1.5 * Math.sin(c.t)}deg)` }}>
      <Img src={prop('phone.png')} style={{ position: 'absolute', left: g.left, top: g.top, width: g.w, height: g.h, filter: `drop-shadow(0 40px 60px ${rgba(c.P.acc, 0.3)})` }} />
      <div style={{ position: 'absolute', left: g.box.x, top: g.box.y, width: g.box.w, height: g.box.h, overflow: 'hidden', borderRadius: g.box.w * 0.09 }}>
      <div style={{ width: 620, height: g.box.h / sc, background: '#050505', position: 'relative', overflow: 'hidden', transform: `scale(${sc})`, transformOrigin: '0 0' }}>
        <div style={{ position: 'absolute', top: 70, left: 50, fontFamily: c.F.m, fontSize: 26, color: c.P.acc }}>{c.brand}</div>
        <div style={{ position: 'absolute', top: 130, left: 50, fontFamily: c.F.x, fontWeight: 900, fontSize: 150, color: '#fff' }}>{String(Math.floor(el / 60)).padStart(2, '0')}:{String(Math.floor(el % 60)).padStart(2, '0')}</div>
        <div style={{ position: 'absolute', top: 320, left: 50, fontFamily: c.F.d, fontSize: 60, color: c.P.acc }}>♥ {hr}</div>
        <div style={{ position: 'absolute', top: 420, left: 30, right: 30, display: 'flex', flexDirection: 'column', gap: 16 }}>
          {items.map((it, i) => {
            const on = i === cur;
            return (
              <div key={i} style={{ padding: '26px 30px', borderRadius: 30, background: on ? c.P.acc : '#1a1a1a', color: on ? '#111' : '#ddd', fontFamily: c.F.d, fontSize: 46, transform: `scale(${on ? mix(0.9, 1, sp(c.stepT, SNAPPY)) : 1})`, display: 'flex', justifyContent: 'space-between' }}>
                <span>{cp(it).s}</span><span>{on ? '●' : '›'}</span>
              </div>
            );
          })}
        </div>
      </div>
      </div>
    </AbsoluteFill>
  );
};

const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  const p = prog(c.lt, 0, 1.6, EIO);
  return (
    <AbsoluteFill style={{ ...center, gap: 30 }}>
      <svg width={400} height={400}><g transform="translate(200,200) rotate(-90)">{[c.P.acc, '#c6ff3d', '#3ad6ff'].map((col, i) => <circle key={i} r={170 - i * 50} fill="none" stroke={col} strokeWidth={38} strokeLinecap="round" pathLength={1} strokeDasharray={`${p} 1`} />)}</g></svg>
      <Txt s={a} fam={c.F.d} width={900} max={120} color={c.P.ink} />
      <div style={{ opacity: prog(c.lt, 1, 1.4), background: c.P.acc, padding: '20px 50px', borderRadius: 60 }}><Txt s={b} fam={c.F.d} width={560} max={64} color={c.P.bg} /></div>
      <div style={{ opacity: prog(c.lt, 1.4, 1.8) * 0.7 }}><Txt s={d} fam={c.F.m} width={420} max={30} color={c.P.ink} /></div>
    </AbsoluteFill>
  );
};

export const pulse: World = { modes: { ecg, rings, reps, stripes, app, end }, punch: 1.3, shake: 1.2 };
void EXPO; void H;
