/* 03 · ORBITAL — Doomsday. A vector-monitor world in amber phosphor: real 3D projection on canvas (a wireframe
 * planet, a terrain you fly over, a hyperspace starfield, an incoming asteroid), radar sweeps, transmissions typed
 * line by line. Michroma + Plex Mono. */
import React from 'react';
import { Ctx, EIO, EXPO, SNAPPY, mix, prog, sp } from '../core';
import { AbsoluteFill, Cv, H, N2, Txt, W, at, center, cp, range, rgba, rnd } from '../kit';
import type { World } from './types';

type V3 = [number, number, number];
const rotY = ([x, y, z]: V3, a: number): V3 => [x * Math.cos(a) + z * Math.sin(a), y, -x * Math.sin(a) + z * Math.cos(a)];
const rotX = ([x, y, z]: V3, a: number): V3 => [x, y * Math.cos(a) - z * Math.sin(a), y * Math.sin(a) + z * Math.cos(a)];
const proj = ([x, y, z]: V3, f = 900, cx = W / 2, cy = H / 2): [number, number, number] => {
  const s = f / (f + z);
  return [cx + x * s, cy + y * s, s];
};
const glow = (g: CanvasRenderingContext2D, col: string, w: number, blur = 12) => {
  g.strokeStyle = col; g.lineWidth = w; g.shadowColor = col; g.shadowBlur = blur;
};

const Hud: React.FC<{ c: Ctx; label: string }> = ({ c, label }) => (
  <div style={{ position: 'absolute', inset: 50, fontFamily: c.F.m, fontSize: 24, color: rgba(c.P.ink, 0.75), letterSpacing: '0.12em' }}>
    <div style={{ position: 'absolute', left: 0, top: 0 }}>{c.brand} // {label}</div>
    <div style={{ position: 'absolute', right: 0, top: 0 }}>T+{(c.t).toFixed(2)}</div>
    <div style={{ position: 'absolute', left: 0, bottom: 0 }}>LAT {(41.2 + Math.sin(c.t * 0.3) * 3).toFixed(3)} · LON {(12.9 + c.t * 0.01).toFixed(3)}</div>
    <div style={{ position: 'absolute', right: 0, bottom: 0 }}>YR 2808</div>
    {[[0, 0], [1, 0], [0, 1], [1, 1]].map(([x, y], i) => <div key={i} style={{ position: 'absolute', [x ? 'right' : 'left']: -20, [y ? 'bottom' : 'top']: -20, width: 50, height: 50, borderLeft: x ? undefined : `3px solid ${c.P.ink}`, borderRight: x ? `3px solid ${c.P.ink}` : undefined, borderTop: y ? undefined : `3px solid ${c.P.ink}`, borderBottom: y ? `3px solid ${c.P.ink}` : undefined }} />)}
  </div>
);
const Typed: React.FC<{ c: Ctx; s: string; tau: number; size: number; color: string }> = ({ c, s, tau, size, color }) => {
  const n = Math.floor(Math.max(0, tau) * 40);
  return <div style={{ fontFamily: c.F.m, fontSize: size, color, letterSpacing: '0.08em', whiteSpace: 'pre-wrap' }}>{s.slice(0, n)}{n < s.length || Math.floor(c.t * 3) % 2 ? '█' : ' '}</div>;
};

// ---------------------------------------------------------------- planet: rotating wireframe globe + ring, transmission log
const planet: World['modes'][string] = ({ c }) => {
  const lines = c.copy.map((x) => cp(x).s.replace(/^!/, '>> '));
  const shown = Math.min(lines.length, c.step + 1);
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        const R = 360 * (1 + 0.03 * c.kick), cy = 760, a = c.t * 0.25, tilt = 0.35;
        const P = (v: V3) => proj(rotX(rotY(v, a), tilt), 1400, W / 2, cy);
        const seg = (pts: V3[]) => {
          for (let i = 1; i < pts.length; i++) {
            const A = rotX(rotY(pts[i - 1], a), tilt), B = rotX(rotY(pts[i], a), tilt);
            const front = (A[2] + B[2]) / 2 < 0;
            const pa = P(pts[i - 1]), pb = P(pts[i]);
            glow(g, rgba(c.P.ink, front ? 0.95 : 0.18), front ? 2.4 : 1.2, front ? 10 : 0);
            g.beginPath(); g.moveTo(pa[0], pa[1]); g.lineTo(pb[0], pb[1]); g.stroke();
          }
        };
        for (let la = -75; la <= 75; la += 15) {
          const r = R * Math.cos((la * Math.PI) / 180), y = -R * Math.sin((la * Math.PI) / 180);
          seg(range(49).map((i) => [r * Math.cos((i / 48) * 7), y, r * Math.sin((i / 48) * 7)] as V3).slice(0, 46));
        }
        for (let lo = 0; lo < 180; lo += 15) {
          const t0 = (lo * Math.PI) / 180;
          seg(range(41).map((i) => { const p = (i / 40) * Math.PI * 2; return [R * Math.cos(p) * Math.cos(t0), R * Math.sin(p), R * Math.cos(p) * Math.sin(t0)] as V3; }));
        }
        // ring
        g.save(); g.translate(W / 2, cy); g.rotate(-0.25); g.scale(1, 0.22);
        glow(g, rgba(c.P.acc, 0.9), 5, 18); g.beginPath(); g.arc(0, 0, R * 1.6, 0, 7); g.stroke();
        glow(g, rgba(c.P.acc, 0.4), 2, 0); g.beginPath(); g.arc(0, 0, R * 1.75, 0, 7); g.stroke();
        g.restore();
        // impact markers appear one per state
        for (let k = 0; k <= c.step; k++) {
          const v = rotX(rotY([R * Math.cos(k * 2.1), R * 0.6 * Math.sin(k * 1.3), R * Math.sin(k * 2.1)] as V3, a), tilt);
          if (v[2] > 0) continue;
          const p = proj(v, 1400, W / 2, cy);
          const pul = k === c.step ? 1 + 2 * (1 - prog(c.stepT, 0, 0.6)) : 1;
          glow(g, c.P.acc, 3, 16); g.beginPath(); g.arc(p[0], p[1], 14 * pul, 0, 7); g.stroke();
        }
        g.shadowBlur = 0;
      }} />
      <div style={{ position: 'absolute', left: 90, right: 90, top: 1300, display: 'flex', flexDirection: 'column', gap: 18 }}>
        {lines.slice(0, shown).map((l, i) => <Typed key={i} c={c} s={`> ${l}`} tau={i === shown - 1 ? c.stepT : 99} size={i === shown - 1 ? 46 : 32} color={i === shown - 1 ? c.P.ink : rgba(c.P.ink, 0.5)} />)}
      </div>
      <Hud c={c} label="ORBIT SCAN" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- radar: a sweep per bar, contacts per state
const radar: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const sweep = ((c.k / 4) % 1) * Math.PI * 2;
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        const cx = W / 2, cy = 800, R = 470;
        for (let i = 1; i <= 5; i++) { glow(g, rgba(c.P.ink, 0.35), 2, 0); g.beginPath(); g.arc(cx, cy, (R * i) / 5, 0, 7); g.stroke(); }
        for (let i = 0; i < 12; i++) { const a = (i / 12) * 7; g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R); g.stroke(); }
        for (let i = 0; i < 40; i++) {
          const a0 = sweep - i * 0.025;
          g.fillStyle = rgba(c.P.ink, 0.22 * (1 - i / 40));
          g.beginPath(); g.moveTo(cx, cy); g.arc(cx, cy, R, a0 - 0.025, a0); g.fill();
        }
        glow(g, c.P.ink, 4, 18); g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(sweep) * R, cy + Math.sin(sweep) * R); g.stroke();
        for (let k = 0; k <= c.step; k++) {
          for (let j = 0; j < 3; j++) {
            const a = rnd(k, j) * 7, r = R * (0.2 + 0.75 * rnd(j, k + 5));
            const since = (((sweep - a) % 7) + 7) % 7;
            const al = Math.max(0.15, 1 - since / 5);
            g.fillStyle = rgba(k === c.step ? c.P.acc : c.P.ink, al); g.shadowColor = c.P.acc; g.shadowBlur = 20;
            g.beginPath(); g.arc(cx + Math.cos(a) * r, cy + Math.sin(a) * r, k === c.step ? 14 : 9, 0, 7); g.fill();
          }
        }
        g.shadowBlur = 0;
      }} />
      <AbsoluteFill style={{ ...center, top: 1330, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ fontFamily: c.F.m, fontSize: 28, color: c.P.acc, letterSpacing: '0.3em' }}>CONTACT {String(c.step + 1).padStart(2, '0')}</div>
        <div style={{ transform: `scale(${mix(0.85, 1, sp(c.stepT, SNAPPY))})`, marginTop: 20, textShadow: `0 0 24px ${c.P.ink}` }}><Txt s={w.s} fam={c.F.d} width={900} max={150} color={w.acc ? c.P.acc : c.P.ink} /></div>
      </AbsoluteFill>
      <Hud c={c} label="RADAR" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- warp: hyperspace, speed follows the mix, glitch word per state
const warp: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const s = sp(c.stepT, SNAPPY);
  const rgb = 18 * (1 - prog(c.stepT, 0, 0.25)) + 6 * c.kick;
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        const v = 1.2 + 4 * c.e('rms') + 3 * c.kick;
        for (let i = 0; i < 520; i++) {
          const z = 1 - ((c.t * 0.35 * v + rnd(i, 1)) % 1);
          const a = rnd(i, 2) * 7, r = 40 + rnd(i, 3) * 900;
          const p1 = 1 / (z + 0.02), p0 = 1 / (z + 0.02 + 0.03 * v);
          const x1 = W / 2 + Math.cos(a) * r * p1 * 0.25, y1 = H / 2 + Math.sin(a) * r * p1 * 0.25;
          const x0 = W / 2 + Math.cos(a) * r * p0 * 0.25, y0 = H / 2 + Math.sin(a) * r * p0 * 0.25;
          g.strokeStyle = rgba(i % 7 ? c.P.ink : c.P.acc, Math.min(1, (1 - z) * 1.5)); g.lineWidth = 1 + 3 * (1 - z);
          g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();
        }
        const tun = 6;
        for (let i = 0; i < tun; i++) {
          const z = 1 - ((c.k / 2 + i / tun) % 1);
          glow(g, rgba(c.P.acc, (1 - z) * 0.7), 3, 14);
          const rr = 120 / (z + 0.05);
          g.beginPath();
          for (let j = 0; j <= 6; j++) { const a = (j / 6) * Math.PI * 2 + c.t * 0.3; const x = W / 2 + Math.cos(a) * rr, y = H / 2 + Math.sin(a) * rr; j ? g.lineTo(x, y) : g.moveTo(x, y); }
          g.stroke();
        }
        g.shadowBlur = 0;
      }} />
      <AbsoluteFill style={center}>
        <div style={{ transform: `scale(${mix(1.45, 1, s)})`, textShadow: `${rgb}px 0 0 rgba(255,60,30,0.9), ${-rgb}px 0 0 rgba(60,200,255,0.8)` }}>
          <Txt s={w.s} fam={c.F.d} width={960} max={200} color={c.P.ink} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- impact: an asteroid grows per state, shockwaves on kicks
const ROCK = range(18).map((i) => 0.78 + 0.3 * rnd(i, 77));
const impact: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const near = (c.step + prog(c.stepT, 0, c.spb * c.rate, EIO)) / Math.max(1, c.nSteps);
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        // horizon of the planet
        glow(g, c.P.ink, 3, 16);
        g.beginPath(); g.ellipse(W / 2, H + 1400, 1900, 1650, 0, Math.PI, 2 * Math.PI); g.stroke();
        for (let i = 1; i < 6; i++) { glow(g, rgba(c.P.ink, 0.25), 1.5, 0); g.beginPath(); g.ellipse(W / 2, H + 1400, 1900 - i * 30, 1650 - i * 120, 0, Math.PI, 2 * Math.PI); g.stroke(); }
        // asteroid
        const R = mix(60, 520, near * near), cx = W / 2 + Math.sin(c.t) * 30 * near, cy = mix(420, 820, near);
        const rot = c.t * 0.6;
        g.fillStyle = c.P.bg; glow(g, c.P.acc, 4, 24);
        g.beginPath();
        ROCK.forEach((r, i) => { const a = (i / ROCK.length) * 7 + rot; const x = cx + Math.cos(a) * R * r, y = cy + Math.sin(a) * R * r; i ? g.lineTo(x, y) : g.moveTo(x, y); });
        g.closePath(); g.fill(); g.stroke();
        for (let i = 0; i < 6; i++) { glow(g, rgba(c.P.acc, 0.5), 2, 0); g.beginPath(); g.arc(cx + Math.cos(i * 2 + rot) * R * 0.4, cy + Math.sin(i * 3 + rot) * R * 0.4, R * 0.12, 0, 7); g.stroke(); }
        // trail
        for (let i = 0; i < 30; i++) { g.strokeStyle = rgba(c.P.acc, 0.4 * (1 - i / 30)); g.lineWidth = R * 0.6 * (1 - i / 30); g.beginPath(); g.moveTo(cx - i * 8, cy - R - i * 22); g.lineTo(cx - i * 8 - 4, cy - R - i * 22 - 20); g.stroke(); }
        // shockwave per kick
        const sw = c.kick;
        if (sw > 0) { glow(g, rgba(c.P.ink, sw), 6, 20); g.beginPath(); g.arc(cx, cy, R * (1 + (1 - sw) * 1.5), 0, 7); g.stroke(); }
        g.shadowBlur = 0;
      }} />
      <div style={{ position: 'absolute', left: 90, top: 1420, fontFamily: c.F.m, fontSize: 30, color: c.P.acc }}>DISTANCE {Math.round(mix(384400, 120, near)).toLocaleString('en-US')} KM</div>
      <AbsoluteFill style={{ ...center, top: 1480, bottom: 'auto', justifyContent: 'flex-start' }}><div style={{ transform: `scale(${mix(1.4, 1, sp(c.stepT, SNAPPY))})` }}><Txt s={w.s} fam={c.F.d} width={900} max={150} color={w.acc ? c.P.acc : c.P.ink} /></div></AbsoluteFill>
      <Hud c={c} label="INCOMING" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- terrain: fly over a wireframe landscape driven by the spectrum
const terrain: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        const horizon = 760, cols = 34, rows = 30, speed = c.t * (3 + c.tier * 2);
        // sun
        const sg = g.createLinearGradient(0, horizon - 420, 0, horizon);
        sg.addColorStop(0, c.P.ink); sg.addColorStop(1, c.P.acc);
        g.fillStyle = sg; g.beginPath(); g.arc(W / 2, horizon, 330 + 30 * c.kick, Math.PI, 0); g.fill();
        g.fillStyle = c.P.bg;
        for (let i = 0; i < 8; i++) g.fillRect(0, horizon - 40 - i * 46, W, 6 + i * 1.2);
        const pt = (ix: number, iz: number): [number, number] => {
          const zw = iz - (speed % 1);
          const xw = (ix - cols / 2) * 140;
          const band = Math.min(11, Math.floor(Math.abs(ix - cols / 2) / 1.5));
          const hgt = (N2(ix * 0.25, (iz + Math.floor(speed)) * 0.25) * 0.5 + 0.5) * 380 * (0.3 + Math.abs(ix - cols / 2) / (cols / 2)) + c.spec(band) * 260;
          const z = 80 + zw * 120;
          const s = 900 / z;
          return [W / 2 + xw * s, horizon + (500 - hgt) * s * 0.55];
        };
        g.fillStyle = c.P.bg;
        g.fillRect(0, horizon, W, H - horizon);
        for (let iz = rows; iz >= 1; iz--) {
          const fade = 1 - iz / rows;
          glow(g, rgba(c.P.ink, 0.15 + 0.85 * fade), 1 + 2 * fade, 0);
          g.beginPath();
          for (let ix = 0; ix <= cols; ix++) { const [x, y] = pt(ix, iz); ix ? g.lineTo(x, y) : g.moveTo(x, y); }
          g.stroke();
          for (let ix = 0; ix <= cols; ix += 1) { const [x0, y0] = pt(ix, iz), [x1, y1] = pt(ix, iz - 1); g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); }
        }
      }} />
      <AbsoluteFill style={{ ...center, top: 220, bottom: 'auto', justifyContent: 'flex-start' }}>
        <div style={{ opacity: prog(c.stepT, 0, 0.15), transform: `translateY(${(1 - sp(c.stepT, SNAPPY)) * 40}px)`, textShadow: `0 0 30px ${c.P.acc}` }}><Txt s={w.s} fam={c.F.d} width={900} max={130} color={c.P.ink} /></div>
      </AbsoluteFill>
      <Hud c={c} label="SURFACE" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- end: the signal returns (oscilloscope locked to the mix)
const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        for (let k = 0; k < 3; k++) {
          glow(g, rgba(k ? c.P.acc : c.P.ink, k ? 0.4 : 1), k ? 2 : 4, 18);
          g.beginPath();
          for (let i = 0; i <= 200; i++) {
            const x = 80 + (i / 200) * (W - 160);
            const band = Math.floor((i / 200) * 11);
            const y = 640 + Math.sin(i * 0.25 + c.t * 8 + k) * 120 * c.specF(band, c.f - k * 2) * prog(c.lt, 0, 1.5);
            i ? g.lineTo(x, y) : g.moveTo(x, y);
          }
          g.stroke();
        }
        g.shadowBlur = 0;
      }} />
      <AbsoluteFill style={{ ...center, top: 900, bottom: 'auto', justifyContent: 'flex-start', gap: 30 }}>
        <Typed c={c} s={c.brand} tau={c.lt * 0.5} size={90} color={c.P.ink} />
        <div style={{ opacity: prog(c.lt, 1, 1.4) }}><Txt s={a} fam={c.F.d} width={900} max={70} color={c.P.ink} /></div>
        <div style={{ opacity: prog(c.lt, 1.6, 2), border: `2px solid ${c.P.acc}`, padding: '14px 36px' }}><Txt s={b} fam={c.F.d} width={520} max={44} color={c.P.acc} ls={0.2} /></div>
        <div style={{ opacity: prog(c.lt, 2, 2.4) * 0.6 }}><Txt s={d} fam={c.F.m} width={520} max={28} color={c.P.ink} /></div>
      </AbsoluteFill>
      <Hud c={c} label="SIGNAL" />
    </AbsoluteFill>
  );
};

export const orbital: World = { modes: { planet, radar, warp, impact, terrain, end }, punch: 0.8, shake: 1.3 };
void EXPO;
