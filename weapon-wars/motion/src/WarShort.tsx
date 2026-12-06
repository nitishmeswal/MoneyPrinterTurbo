/* Weapon Wars renderer: arcade screen 270 x 480 scaled x4 (pixel canvas + pixel font + CRT pass).
 *   0.0-3.6 s  the wheel spins: every weapon still alive twice; top pointer = P1, bottom pointer = P2 (names update live)
 *   3.6-4.2 s  the two slices flash
 *   4.2-6.4 s  VS card, then FIGHT!
 *   6.4 s ...  the fight (all positions from battle.py), KO in slow motion, winner, then the ELIMINATED card */
import React, { useLayoutEffect, useMemo, useRef } from 'react';
import { AbsoluteFill } from 'remotion';
import { loadFont } from '@remotion/google-fonts/PressStart2P';
import { Short, rnd, useData, useSprites } from './kit';

const PX = loadFont().fontFamily;
const LW = 270;
const LH = 480;
const S = 4;
const P1C = '#FC3030';
const P2C = '#3CBCFC';
const SIDEC = [P1C, P2C];
const WR = 122; // wheel radius
const mixc = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16);
  const f = (v: number) => Math.max(0, Math.min(255, Math.round(k >= 0 ? v + (255 - v) * k : v * (1 + k))));
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
};
/** which slice sits under a pointer at screen angle pa */
const under = (w: D['wheel'], t: number, pa: number) => {
  const n = w.order.length;
  const step = (2 * Math.PI) / n;
  let a = pa - (wheelAngle(w, t) * Math.PI) / 180 + step / 2;
  a = ((a % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
  return w.order[Math.floor(a / step) % n];
};

type W = { name: string; power: string; glow: string; hp: number; atk: number; df: number; spd: number; era: string };
type D = {
  id: string; spec: any; frames: number; payoffAt: number; payoff: string[]; a: string; b: string; names: string[]; hpmax: number[];
  fightAt: number; n: number; winner: number; arena: { cx: number; cy: number; r: number; fr: number };
  wheel: { order: string[]; final: number; total: number; dur: number; step: number; ia: number };
  alive: string[]; out: string[]; loser: string; final: boolean; wheelEnd: number;
  rt: number[]; f: number[][]; shots: number[][]; clones: number[][]; aim: number[][][]; zap: number[][][];
  ev: any[]; slow: [number, number][]; roster: Record<string, W>;
};

const wheelAngle = (w: D['wheel'], t: number) => {
  const u = Math.min(1, Math.max(0, t / w.dur));
  return w.final + (1 - u) ** 3 * w.total;
};

const tintCache = new Map<string, HTMLCanvasElement>();
const tinted = (img: HTMLImageElement, color: string) => {
  const key = img.src + color;
  let c = tintCache.get(key);
  if (!c) {
    c = document.createElement('canvas');
    c.width = img.width; c.height = img.height;
    const g = c.getContext('2d')!;
    g.drawImage(img, 0, 0);
    g.globalCompositeOperation = 'source-atop';
    g.fillStyle = color;
    g.fillRect(0, 0, c.width, c.height);
    tintCache.set(key, c);
  }
  return c;
};

const SHOUT: Record<string, string> = {
  quake: 'QUAKE!', shot: 'MUSKET SHOT', mark: 'STORM!', charge: 'CHARGING...', freeze: 'FREEZE!', grind: 'GRIND!',
  phase: 'PHASE!', blink: 'BACKSTAB!', glitch: 'GLITCH x3!', deflect: 'DEFLECT!', beam: 'RAIL BEAM!',
};

export const WarShort: React.FC<{ id: string }> = ({ id }) => {
  const d = useData<D>(id);
  const sp = useSprites();
  const pre = useMemo(() => {
    if (!d) return null;
    // static arena, drawn once
    const ar = document.createElement('canvas');
    ar.width = LW; ar.height = LH;
    const g = ar.getContext('2d')!;
    const { cx, cy, r } = d.arena;
    const day = d.spec.day as number;
    const hue = [[40, 44, 60], [44, 36, 30], [30, 44, 40], [44, 30, 50], [30, 38, 54]][day % 5];
    for (let y = Math.floor(cy - r - 8); y <= cy + r + 8; y++) {
      for (let x = Math.floor(cx - r - 8); x <= cx + r + 8; x++) {
        const dd = Math.hypot(x + 0.5 - cx, y + 0.5 - cy);
        if (dd > r + 7) continue;
        let col: number[];
        if (dd > r + 3) col = [70, 70, 92];
        else if (dd > r) col = (Math.floor(Math.atan2(y - cy, x - cx) * 18 / Math.PI) % 2) ? [214, 214, 230] : [150, 150, 172];
        else {
          const k = 1 - (dd / r) * 0.55;
          const ring = Math.floor(dd / 12) % 2 ? 1 : 0.86;
          const dither = (x + y) % 2 && dd > r * 0.8 ? 0.85 : 1;
          col = hue.map((v) => v * k * ring * dither * 1.6);
          if (Math.abs(dd - r * 0.45) < 0.8 || Math.abs(dd - r * 0.8) < 0.8) col = [90, 90, 120];
        }
        g.fillStyle = `rgb(${col.map((v) => Math.round(Math.min(255, v))).join(',')})`;
        g.fillRect(x, y, 1, 1);
      }
    }
    g.fillStyle = '#FCD000';
    for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2 + Math.PI / 4; g.fillRect(Math.round(cx + Math.cos(a) * r * 0.45) - 1, Math.round(cy + Math.sin(a) * r * 0.45) - 1, 2, 2); }
    // shouts and numbers
    const shouts: { f: number; side: number; text: string; color: string }[] = [];
    const nums: { f: number; x: number; y: number; text: string; color: string; big: boolean }[] = [];
    let lastHeal = [-99, -99];
    for (const e of d.ev) {
      const k = e[1];
      if (k === 'hit') {
        const dmg = Math.round(e[5]);
        if (dmg < 1 && e[6] === 'dot') continue;
        nums.push({ f: e[0], x: e[3], y: e[4], text: `${e[7] ? 'CRIT ' : ''}-${Math.max(1, dmg)}`, color: e[7] ? '#FCD000' : e[6] === 'dot' ? '#FC9838' : '#FCFCFC', big: !!e[7] || dmg >= 15 });
      } else if (k === 'heal') {
        if (e[0] - lastHeal[e[2]] > 30) { shouts.push({ f: e[0], side: e[2], text: 'SOUL DRAIN', color: '#9878F8' }); lastHeal[e[2]] = e[0]; }
      } else if (k === 'power' && e[3] === 'trident') shouts.push({ f: e[0], side: e[2], text: 'TRIPLE STAB', color: '#2EE6D6' });
      else if (k === 'beam') shouts.push({ f: e[0], side: e[2], text: e[7] === 0 ? 'BEAM MISSED' : 'RAIL BEAM!', color: '#3DF5FF' });
      else if (k === 'zap') shouts.push({ f: e[0], side: e[2], text: e[5] ? 'LIGHTNING!' : 'DODGED!', color: e[5] ? '#7DF9FF' : '#FCFCFC' });
      else if (k === 'freeze') shouts.push({ f: e[0], side: 1 - e[2], text: 'FREEZE!', color: '#8FE8FF' });
      else if (k === 'deflect') shouts.push({ f: e[0], side: e[2], text: 'DEFLECT!', color: '#FF4D2E' });
      else if (k === 'lead') continue;
      else if (SHOUT[k] && k !== 'charge') shouts.push({ f: e[0], side: e[2], text: SHOUT[k], color: d.roster[[d.a, d.b][e[2]]].glow });
    }
    // berserk / bleed starts from flags
    let prevB = [0, 0];
    for (let i = 0; i < d.n; i++) {
      for (let s = 0; s < 2; s++) {
        const fl = d.f[i][s * 5 + 4];
        if (fl & 16 && !(prevB[s] & 16)) shouts.push({ f: d.fightAt + i, side: s, text: 'BERSERK!', color: '#FC3030' });
        if (fl & 8 && !(prevB[s] & 8)) shouts.push({ f: d.fightAt + i, side: 1 - s, text: 'BLEED!', color: '#E63946' });
        prevB[s] = fl;
      }
    }
    shouts.sort((a, b) => a.f - b.f);
    return { arena: ar, shouts, nums };
  }, [d]);
  if (!d || !pre || !sp) return null;
  return <Short id={id} render={(f) => <Scene d={d} pre={pre} sp={sp} f={f} />} />;
};

type Pre = { arena: HTMLCanvasElement; shouts: { f: number; side: number; text: string; color: string }[]; nums: { f: number; x: number; y: number; text: string; color: string; big: boolean }[] };

const Scene: React.FC<{ d: D; pre: Pre; sp: Map<string, HTMLImageElement>; f: number }> = ({ d, pre, sp, f }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const buf = useMemo(() => { const c = document.createElement('canvas'); c.width = LW; c.height = LH; return c; }, []);
  const fa = d.fightAt;
  const idx = Math.max(0, Math.min(d.n - 1, f - fa));
  const P = Math.round(d.payoffAt * 60);
  const t = f / 60;
  const ids = [d.a, d.b];
  const W0 = d.roster[d.a], W1 = d.roster[d.b];
  const WE = d.wheelEnd;
  const RE = WE + 36;
  const EC = P + 126; // elimination card
  const phase = f < WE ? 'wheel' : f < RE ? 'reveal' : f < fa - 36 ? 'vs' : f < fa ? 'fight-in' : f < P ? 'fight' : f < EC ? 'win' : 'out';
  const koF = d.ev.find((e) => e[1] === 'ko')?.[0] ?? P;
  const blink = Math.floor(f / 12) % 2 === 0;

  // shake
  let shake = 0;
  for (const e of d.ev) {
    if (f < e[0] || f > e[0] + 16) continue;
    if (e[1] === 'quake' || e[1] === 'ko') shake = Math.max(shake, 4);
    else if (e[1] === 'zap' && e[5]) shake = Math.max(shake, 3);
    else if (e[1] === 'beam' && e[7]) shake = Math.max(shake, 3);
    else if (e[1] === 'clash' && e[4] > 1.2 && f < e[0] + 5) shake = Math.max(shake, 1);
  }
  const sx = shake ? Math.round((rnd(f * 3.1) - 0.5) * 2 * shake) : 0;
  const sy = shake ? Math.round((rnd(f * 7.7 + 1) - 0.5) * 2 * shake) : 0;

  useLayoutEffect(() => {
    const g = buf.getContext('2d')!;
    g.imageSmoothingEnabled = false;
    g.globalAlpha = 1;
    g.fillStyle = '#000';
    g.fillRect(0, 0, LW, LH);
    // starfield backdrop
    for (let i = 0; i < 70; i++) {
      const x = Math.floor(rnd(i * 3.7) * LW), y = Math.floor((rnd(i * 9.1) * LH + f * (0.2 + rnd(i) * 0.5)) % LH);
      g.fillStyle = i % 5 ? '#24244A' : '#5A5A9A';
      g.fillRect(x, y, 1, 1);
    }
    const R = (x: number, y: number, w: number, h: number, c: string) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), w, h); };
    const { cx, cy, r } = d.arena;
    const drawSprite = (img: HTMLImageElement | HTMLCanvasElement | undefined, x: number, y: number, ang: number, size: number, alpha = 1, flip = false) => {
      if (!img) return;
      g.save();
      g.globalAlpha = alpha;
      g.translate(Math.round(x), Math.round(y));
      g.rotate(ang);
      if (flip) g.scale(-1, 1);
      g.drawImage(img, -size / 2, -size / 2, size, size);
      g.restore();
    };

    if (phase === 'wheel' || phase === 'reveal' || (phase === 'vs' && f < RE + 20)) {
      // big, clear wheel: every live weapon twice, each weapon in its own colour
      const w = d.wheel;
      const rot = (wheelAngle(w, t) * Math.PI) / 180;
      const fade = phase === 'vs' ? 1 - (f - RE) / 20 : 1;
      const wr = WR;
      const n = w.order.length;
      const step = (2 * Math.PI) / n;
      const picked = (k: number) => k === w.ia || k === (w.ia + n / 2) % n;
      g.globalAlpha = fade;
      for (let y = Math.floor(cy - wr - 6); y <= cy + wr + 6; y++) {
        for (let x = Math.floor(cx - wr - 6); x <= cx + wr + 6; x++) {
          const dd = Math.hypot(x + 0.5 - cx, y + 0.5 - cy);
          if (dd > wr + 6) continue;
          if (dd > wr) { R(x, y, 1, 1, dd > wr + 4 ? '#5A3A10' : '#C89848'); continue; }
          let a = Math.atan2(y + 0.5 - cy, x + 0.5 - cx) - rot + step / 2;
          a = ((a % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
          const k = Math.floor(a / step) % n;
          const glow = d.roster[w.order[k]].glow;
          let c = dd > wr - 8 ? mixc(glow, 0.25) : mixc(glow, k % 2 ? -0.62 : -0.5);
          if (phase === 'reveal') {
            if (picked(k)) c = blink ? (dd > wr - 8 ? '#FFFFFF' : mixc(glow, -0.15)) : c;
            else c = mixc(glow, -0.85);
          }
          if (Math.abs(a - Math.round(a / step) * step) * dd < 0.7 && dd > 16) c = '#05050C';
          R(x, y, 1, 1, c);
        }
      }
      const size = Math.min(60, 31 + (28 - n) * 1.4);
      for (let k = 0; k < n; k++) {
        const a = rot + k * step;
        const dim = phase === 'reveal' && !picked(k);
        drawSprite(sp.get(w.order[k]), cx + Math.cos(a) * (wr * 0.62), cy + Math.sin(a) * (wr * 0.62), a + Math.PI / 4, size, fade * (dim ? 0.3 : 1));
      }
      for (let k = 0; k < 36; k++) {
        const a = (k / 36) * Math.PI * 2;
        R(cx + Math.cos(a) * (wr + 3) - 1, cy + Math.sin(a) * (wr + 3) - 1, 2, 2, (k + Math.floor(f / 5)) % 2 ? '#FFF6B0' : '#7A5A20');
      }
      for (let yy = -15; yy <= 15; yy++) for (let xx = -15; xx <= 15; xx++) { const q = xx * xx + yy * yy; if (q <= 225) R(cx + xx, cy + yy, 1, 1, q > 170 ? '#7A5A20' : q > 120 ? '#C89848' : '#FCD000'); }
      // pointers: P1 on top pointing down, P2 at the bottom pointing up; they flick as edges pass
      for (const side of [0, 1]) {
        const pa = side === 0 ? -Math.PI / 2 : Math.PI / 2;
        let a = pa - rot + step / 2;
        a = ((a % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
        const frac = (a / step) % 1;
        const flick = phase === 'wheel' && frac < 0.18 ? 3 : 0;
        const dir = side === 0 ? 1 : -1;
        const y0 = side === 0 ? cy - wr - 14 - flick : cy + wr + 14 + flick;
        for (let i = 0; i < 14; i++) { R(cx - (14 - i), y0 + dir * i, (14 - i) * 2, 1, i === 0 ? '#FFFFFF' : SIDEC[side]); R(cx - (14 - i), y0 + dir * i, 1, 1, '#FFFFFF'); R(cx + (14 - i) - 1, y0 + dir * i, 1, 1, '#FFFFFF'); }
      }
      g.globalAlpha = 1;
    }

    if (phase === 'vs') {
      const k = Math.min(1, (f - RE) / 18);
      const ease = 1 - (1 - k) ** 3;
      for (const s of [0, 1]) {
        const x = s === 0 ? -60 + ease * 132 : LW + 60 - ease * 132;
        const bob = Math.sin(f / 9 + s * 2) * 2;
        drawSprite(tinted(sp.get(ids[s])!, SIDEC[s]), x + 2, 170 + bob + 2, 0, 96, 0.5, s === 1);
        drawSprite(sp.get(ids[s]), x, 170 + bob, 0, 96, 1, s === 1);
        const wst = d.roster[ids[s]];
        ([['HP', wst.hp], ['ATK', wst.atk], ['DEF', wst.df], ['SPD', wst.spd]] as [string, number][]).forEach(([, v], i) => {
          for (let q = 0; q < 10; q++) R((s === 0 ? 30 : 160) + q * 8, 290 + i * 11, 6, 5, q < v ? wst.glow : '#26264A');
        });
      }
    }

    if (phase === 'fight-in' || phase === 'fight' || phase === 'win' || phase === 'out') {
      const fadeIn = phase === 'fight-in' ? Math.min(1, (f - (fa - 36)) / 20) : 1;
      g.globalAlpha = fadeIn;
      g.drawImage(pre.arena, sx, sy);
      g.globalAlpha = 1;
    }

    if (phase === 'fight' || phase === 'win' || phase === 'fight-in' || phase === 'out') {
      const ox = sx, oy = sy;
      const fr = d.f[idx];
      // lightning telegraphs
      for (const z of d.zap[idx] ?? []) {
        const rr = 32 * (1 - 0.3 * z[2]);
        for (let k = 0; k < 24; k++) {
          if ((k + Math.floor(f / 3)) % 2) continue;
          const a = (k / 24) * Math.PI * 2;
          R(z[0] + Math.cos(a) * rr + ox, z[1] + Math.sin(a) * rr + oy, 2, 2, blink ? '#FCD000' : '#FCFCFC');
        }
      }
      // rail aim lines
      for (const [side, ang, prog] of d.aim[idx] ?? []) {
        const x0 = fr[side * 5], y0 = fr[side * 5 + 1];
        const locked = prog >= 0.92;
        for (let q = 6; q < 230; q += locked ? 1 : 3) {
          const x = x0 + Math.cos(ang) * q, y = y0 + Math.sin(ang) * q;
          if (Math.hypot(x - cx, y - cy) > r) break;
          if (!locked && Math.floor((q + f * 2) / 6) % 2) continue;
          R(x + ox, y + oy, 1, 1, locked ? '#FFFFFF' : '#FC3030');
        }
      }
      // fighters: shadow + side ring, trail, sprite, status fx
      for (const s of [0, 1]) {
        const x = fr[s * 5] + ox, y = fr[s * 5 + 1] + oy, ang = fr[s * 5 + 2], fl = fr[s * 5 + 4];
        const img = sp.get(ids[s]);
        g.fillStyle = 'rgba(0,0,0,0.45)';
        g.beginPath(); g.ellipse(Math.round(x + 2), Math.round(y + 7), 21, 11, 0, 0, Math.PI * 2); g.fill();
        for (let k = 0; k < 28; k++) { const a = (k / 28) * Math.PI * 2 + f / 20; R(x + Math.cos(a) * 22, y + Math.sin(a) * 22 * 0.55 + 7, 1, 1, SIDEC[s]); }
        const dead = fl & 128;
        const pv = d.f[Math.max(0, idx - 2)];
        if (!dead) drawSprite(img, pv[s * 5] + ox, pv[s * 5 + 1] + oy, pv[s * 5 + 2], 54, 0.25);
        const phasing = fl & 64;
        const a = phasing && f % 4 < 2 ? 0.25 : 1;
        if (dead) {
          const since = f - koF;
          drawSprite(tinted(img!, '#3A3A4A'), x, y + Math.min(6, since * 0.2), ang, 54, 0.9);
        } else {
          drawSprite(img, x, y, ang, 54, a);
          if (fl & 16) drawSprite(tinted(img!, '#FC3030'), x, y, ang, 54, 0.35 + 0.25 * Math.sin(f / 3));
          if (f - (pre.nums.find((n) => n.f <= f && n.f > f - 4 && Math.hypot(n.x - (x - ox), n.y - (y - oy)) < 30)?.f ?? -99) < 4) drawSprite(tinted(img!, '#FFFFFF'), x, y, ang, 54, 0.8);
        }
        if (fl & 2) { // frozen
          g.globalAlpha = 0.55;
          R(x - 20, y - 20, 40, 40, '#8FE8FF');
          g.globalAlpha = 1;
          R(x - 20, y - 20, 40, 1, '#FFFFFF'); R(x - 20, y - 20, 1, 40, '#FFFFFF'); R(x + 19, y - 20, 1, 40, '#3FB6E0'); R(x - 20, y + 19, 40, 1, '#3FB6E0');
          R(x - 8, y - 10, 2, 6, '#FFFFFF');
        }
        if (fl & 4) for (let k = 0; k < 6; k++) { const q = (f + k * 7) % 18; R(x - 10 + rnd(k + Math.floor(f / 18) * 9) * 20, y - 6 - q, 2, 2, q < 6 ? '#FCFCA0' : q < 12 ? '#FC9838' : '#D82800'); }
        if (fl & 8) for (let k = 0; k < 3; k++) { const q = (f + k * 11) % 22; R(x - 6 + k * 6, y + 4 + q * 0.8, 1, 2, '#D82800'); }
        if (fl & 1) for (let k = 0; k < 3; k++) { const a2 = f / 8 + (k * Math.PI * 2) / 3; const px = x + Math.cos(a2) * 13, py = y - 20 + Math.sin(a2) * 4; R(px - 1, py, 3, 1, '#FCD000'); R(px, py - 1, 1, 3, '#FCD000'); }
        if (fl & 32) for (let k = 0; k < 8; k++) { const o = d.f[idx][(1 - s) * 5]; const mx = (x - ox + o) / 2 + ox, my = (y - oy + d.f[idx][(1 - s) * 5 + 1]) / 2 + oy; R(mx + (rnd(f * 13 + k) - 0.5) * 22, my + (rnd(f * 7 + k) - 0.5) * 22, 1, 1, k % 2 ? '#FCD000' : '#FFFFFF'); }
      }
      // glitch clones
      const cl = d.clones[idx] ?? [];
      for (let k = 0; k + 3 < cl.length; k += 4) {
        const img = sp.get(ids[cl[k + 3]]);
        drawSprite(tinted(img!, '#FF3DCB'), cl[k] + ox - 2, cl[k + 1] + oy, cl[k + 2], 46, 0.5);
        drawSprite(tinted(img!, '#3DF5FF'), cl[k] + ox + 2, cl[k + 1] + oy, cl[k + 2], 46, 0.5);
        drawSprite(img, cl[k] + ox, cl[k + 1] + oy, cl[k + 2], 46, 0.7);
      }
      // shots
      const sh = d.shots[idx] ?? [];
      for (let k = 0; k + 2 < sh.length; k += 3) {
        R(sh[k] - 1 + ox, sh[k + 1] - 1 + oy, 3, 3, '#40404A');
        R(sh[k] - 1 + ox, sh[k + 1] - 1 + oy, 1, 1, '#FFFFFF');
        R(sh[k] - 4 + ox, sh[k + 1] + oy, 2, 1, '#A0A0A0');
      }
      // events: clash sparks, quake rings, lightning, beams, blinks, KO
      for (const e of d.ev) {
        const age = f - e[0];
        if (age < 0 || age > 26) continue;
        if (e[1] === 'clash' && age < 10) {
          for (let k = 0; k < 10; k++) { const a = rnd(e[0] + k * 3) * Math.PI * 2; const v = 1.2 + rnd(e[0] * 7 + k) * 1.8; R(e[2] + Math.cos(a) * v * age + ox, e[3] + Math.sin(a) * v * age + oy, 1, 1, k % 3 ? '#FCD000' : '#FFFFFF'); }
          if (age < 3) for (let yy = -5; yy <= 5; yy++) for (let xx = -5; xx <= 5; xx++) if (xx * xx + yy * yy <= 25 - age * 6) R(e[2] + xx + ox, e[3] + yy + oy, 1, 1, '#FFFFFF');
        } else if (e[1] === 'quake') {
          const rr = age * 3.2;
          for (let k = 0; k < 48; k++) { const a = (k / 48) * Math.PI * 2; R(e[3] + Math.cos(a) * rr + ox, e[4] + Math.sin(a) * rr + oy, 2, 2, age < 12 ? '#FCD000' : '#B88848'); }
        } else if (e[1] === 'zap' && age < 12) {
          let x = e[3] + (rnd(e[0]) - 0.5) * 30, y = 92;
          while (y < e[4]) {
            const nx = e[3] + (rnd(e[0] + y) - 0.5) * 24 * (1 - y / e[4]) , ny = y + 8;
            for (let q = 0; q <= 8; q++) R(x + (nx - x) * q / 8 - 1 + ox, y + q + oy, 3, 1, age % 4 < 2 ? '#FFFFFF' : '#7DF9FF');
            x = nx; y = ny;
          }
          if (age < 4) { g.globalAlpha = 0.35; R(0, 0, LW, LH, '#FFFFFF'); g.globalAlpha = 1; }
        } else if (e[1] === 'beam' && age < 14) {
          const [x1, y1, x2, y2] = [e[3], e[4], e[5], e[6]];
          const len = Math.hypot(x2 - x1, y2 - y1);
          const w = age < 4 ? 5 : age < 9 ? 3 : 1;
          for (let q = 0; q < len; q++) {
            const x = x1 + (x2 - x1) * q / len, y = y1 + (y2 - y1) * q / len;
            if (Math.hypot(x - cx, y - cy) > r + 2) break;
            R(x - w / 2 + ox, y - w / 2 + oy, w, w, '#3DF5FF');
            R(x + ox, y + oy, 1, 1, '#FFFFFF');
          }
        } else if (e[1] === 'blink' && age < 12) {
          for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; R(e[3] + Math.cos(a) * (12 - age) + ox, e[4] + Math.sin(a) * (12 - age) + oy, 1, 1, '#7CFFB2'); R(e[5] + Math.cos(a) * age * 1.5 + ox, e[6] + Math.sin(a) * age * 1.5 + oy, 1, 1, '#FF3DF2'); }
        } else if (e[1] === 'shot' && age < 10) {
          for (let k = 0; k < 6; k++) R(e[3] + (rnd(e[0] + k) - 0.5) * age * 2 + ox, e[4] - age * 0.8 + (rnd(k * 9 + e[0]) - 0.5) * age + oy, 2, 2, age < 4 ? '#FCD000' : '#9090A0');
        } else if (e[1] === 'ko' && age < 26) {
          const rr = age * 4;
          for (let k = 0; k < 64; k++) { const a = (k / 64) * Math.PI * 2; R(e[3] + Math.cos(a) * rr + ox, e[4] + Math.sin(a) * rr + oy, 2, 2, age % 4 < 2 ? '#FFFFFF' : '#FC3030'); }
        }
      }
    }

    if (phase === 'win') {
      const k = Math.min(1, (f - P) / 20);
      g.globalAlpha = 0.7 * k;
      R(0, 110, LW, 230, '#000000');
      g.globalAlpha = 1;
      const s = d.winner;
      const img = sp.get(ids[s]);
      const size = 38 + 70 * (1 - (1 - k) ** 3);
      drawSprite(tinted(img!, d.roster[ids[s]].glow), 135 + 2, 200 + 2, f / 30, size, 0.45);
      drawSprite(img, 135, 200, f / 30, size);
    }

    if (phase === 'out') {
      const k = Math.min(1, (f - EC) / 16);
      g.globalAlpha = 0.85 * k;
      R(0, 100, LW, 250, '#000000');
      g.globalAlpha = 1;
      if (d.final) {
        const img = sp.get(ids[d.winner]);
        for (let q = 0; q < 24; q++) { const a = (q / 24) * Math.PI * 2 + f / 40; R(135 + Math.cos(a) * (58 + 4 * Math.sin(f / 5 + q)), 210 + Math.sin(a) * (58 + 4 * Math.sin(f / 5 + q)), 2, 2, q % 2 ? '#FCD000' : '#FFF6B0'); }
        drawSprite(tinted(img!, '#FCD000'), 137, 212, f / 40, 104, 0.5);
        drawSprite(img, 135, 210, f / 40, 104);
      } else {
        const img = sp.get(d.loser);
        drawSprite(tinted(img!, '#3A3A4A'), 135, 205, Math.PI / 4 * 0, 100, k);
        const xk = Math.min(1, Math.max(0, (f - EC - 12) / 10));
        for (let q = 0; q < 70 * xk; q++) { R(100 + q, 170 + q, 4, 4, '#FC3030'); R(170 - q, 170 + q, 4, 4, '#FC3030'); }
      }
    }

    // who is still alive: a fixed strip of all 14, crossed out as they fall
    if (phase === 'wheel' || phase === 'reveal' || phase === 'vs' || phase === 'out') {
      const all = Object.keys(d.roster);
      const x0 = 135 - (all.length * 18) / 2;
      all.forEach((wid, i) => {
        const x = x0 + i * 18 + 9, y = 398;
        const gone = d.out.includes(wid) || (phase === 'out' && wid === d.loser && f >= EC + 22);
        const fighting = (phase !== 'out') && (wid === d.a || wid === d.b) && phase !== 'wheel';
        if (fighting) { const c = wid === d.a ? P1C : P2C; R(x - 9, y - 9, 18, 1, c); R(x - 9, y + 8, 18, 1, c); R(x - 9, y - 9, 1, 18, c); R(x + 8, y - 9, 1, 18, c); }
        const img = sp.get(wid);
        if (gone) {
          drawSprite(tinted(img!, '#2A2A36'), x, y, 0, 16);
          for (let q = 0; q < 12; q++) { R(x - 6 + q, y - 6 + q, 1, 1, '#FC3030'); R(x + 5 - q, y - 6 + q, 1, 1, '#FC3030'); }
        } else drawSprite(img, x, y, 0, 16);
      });
    }

    const out = ref.current;
    if (!out) return;
    const o = out.getContext('2d')!;
    o.globalCompositeOperation = 'source-over';
    o.globalAlpha = 1;
    o.filter = 'none';
    o.imageSmoothingEnabled = false;
    o.drawImage(buf, 0, 0, LW * S, LH * S);
    o.globalCompositeOperation = 'lighter';
    o.globalAlpha = 0.3;
    o.imageSmoothingEnabled = true;
    o.filter = 'blur(10px)';
    o.drawImage(buf, 0, 0, LW * S, LH * S);
    o.filter = 'none';
    o.globalAlpha = 1;
    o.globalCompositeOperation = 'source-over';
  });

  // ------------------------------------------------------------------ text layer
  const Tx: React.FC<{ x: number; y: number; s?: number; c?: string; align?: 'left' | 'center' | 'right'; w?: number; children: React.ReactNode; op?: number }> = ({ x, y, s = 8, c = '#FCFCFC', align = 'left', w = 240, children, op = 1 }) => (
    <div style={{ position: 'absolute', left: align === 'center' ? x - w / 2 : align === 'right' ? x - w : x, top: y, width: w, textAlign: align, opacity: op,
      fontFamily: PX, fontSize: s, lineHeight: `${s + 4}px`, color: c, whiteSpace: 'pre-wrap',
      textShadow: '1px 0 #000, -1px 0 #000, 0 1px #000, 0 -1px #000, 2px 2px #000' }}>{children}</div>
  );
  const fr = d.f[idx];
  const lag = d.f[Math.max(0, idx - 24)];
  const title = String(d.spec.title).toUpperCase();
  const day = d.spec.day as number;
  const inFight = phase === 'fight' || phase === 'win' || phase === 'fight-in';
  const elapsed = Math.max(0, d.rt[idx] ?? 0);
  const slow = d.slow.some(([a, b]) => f >= a && f < b) && phase === 'fight';

  const bar = (s: number) => {
    const hp = fr[s * 5 + 3] / d.hpmax[s], lg = lag[s * 5 + 3] / d.hpmax[s];
    const w = 104;
    const x0 = s === 0 ? 12 : 154;
    const fill = (v: number) => Math.max(0, Math.min(1, v)) * w;
    const low = hp < 0.25;
    return (
      <div style={{ position: 'absolute', left: x0, top: 78, width: w, height: 9, background: '#1A1A2E', border: '1px solid #FCFCFC', boxShadow: '1px 1px 0 #000' }}>
        <div style={{ position: 'absolute', top: 0, height: 9, [s === 0 ? 'right' : 'left']: 0, width: fill(lg), background: '#FCFCFC' } as React.CSSProperties} />
        <div style={{ position: 'absolute', top: 0, height: 9, [s === 0 ? 'right' : 'left']: 0, width: fill(hp), background: low ? (blink ? '#FC3030' : '#FC9838') : '#FCD000', boxShadow: 'inset 0 2px 0 rgba(255,255,255,0.5)' } as React.CSSProperties} />
      </div>
    );
  };

  // shouts near each fighter (latest per side)
  const shoutFor = (s: number) => {
    let cur: Pre['shouts'][number] | null = null;
    for (const q of pre.shouts) if (q.side === s && q.f <= f && f < q.f + 45) cur = q;
    return cur;
  };

  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <canvas ref={ref} width={LW * S} height={LH * S} style={{ position: 'absolute', left: 0, top: 0, width: LW * S, height: LH * S }} />
      <div style={{ position: 'absolute', left: 0, top: 0, width: LW, height: LH, transform: `scale(${S})`, transformOrigin: '0 0' }}>
        <div style={{ position: 'absolute', left: 135 - 26, top: 6, width: 52, height: 13, background: '#FCD000', boxShadow: '2px 2px 0 #D82800' }}>
          <div style={{ fontFamily: PX, fontSize: 8, lineHeight: '13px', textAlign: 'center', color: '#000' }}>DAY {day}</div>
        </div>
        <div style={{ position: 'absolute', left: 10, width: 250, top: 24, textAlign: 'center', fontFamily: PX, fontSize: title.length > 18 ? 11 : 13, lineHeight: title.length > 18 ? '16px' : '18px', color: '#FCFCFC', textShadow: '2px 2px 0 #D82800' }}>{title}</div>

        {phase === 'wheel' || phase === 'reveal' ? (() => {
          const n1 = d.roster[under(d.wheel, t, -Math.PI / 2)].name.toUpperCase();
          const n2 = d.roster[under(d.wheel, t, Math.PI / 2)].name.toUpperCase();
          const done = phase === 'reveal';
          return (
            <>
              <Tx x={135} y={70} align="center" w={260} c={done && blink ? '#FFFFFF' : P1C}>{`P1 ${n1}`}</Tx>
              <Tx x={135} y={364} align="center" w={260} c={done && blink ? '#FFFFFF' : P2C}>{`P2 ${n2}`}</Tx>
            </>
          );
        })() : null}
        {phase === 'wheel' || phase === 'reveal' || phase === 'vs' ? (
          <Tx x={135} y={380} align="center" w={260} c="#FCD000">{d.final ? 'THE FINAL' : `${d.alive.length} WEAPONS LEFT`}</Tx>
        ) : null}
        {phase === 'out' ? (
          d.final ? (
            <>
              <Tx x={135} y={116} s={16} align="center" w={260} c={blink ? '#FCD000' : '#FFFFFF'}>CHAMPION</Tx>
              <Tx x={135} y={278} s={13} align="center" w={260} c="#FCD000">{d.names[d.winner].toUpperCase()}</Tx>
              <Tx x={135} y={300} align="center" w={260} c="#FCFCFC">LAST WEAPON STANDING</Tx>
            </>
          ) : (
            <>
              <Tx x={135} y={116} s={16} align="center" w={260} c="#FC3030">ELIMINATED</Tx>
              <Tx x={135} y={272} s={13} align="center" w={260} c="#FCFCFC">{d.roster[d.loser].name.toUpperCase()}</Tx>
              <Tx x={135} y={300} align="center" w={260} c="#7C7C94">WIPED OFF THE WHEEL</Tx>
              <Tx x={135} y={380} align="center" w={260} c={blink ? '#FCD000' : '#FFFFFF'}>{`${d.alive.length - 1} WEAPONS LEFT`}</Tx>
            </>
          )
        ) : null}
        {phase === 'fight-in' ? <Tx x={135} y={330} s={24} align="center" c="#FCFCFC" w={250}>FIGHT!</Tx> : null}
        {phase === 'vs' ? (
          <>
            <Tx x={72} y={226} align="center" c={P1C} w={130}>{W0.name.toUpperCase()}</Tx>
            <Tx x={72} y={238} align="center" c="#7C7C94" w={130}>{W0.era}</Tx>
            <Tx x={72} y={258} align="center" c={W0.glow} w={130}>{W0.power}</Tx>
            <Tx x={198} y={226} align="center" c={P2C} w={130}>{W1.name.toUpperCase()}</Tx>
            <Tx x={198} y={238} align="center" c="#7C7C94" w={130}>{W1.era}</Tx>
            <Tx x={198} y={258} align="center" c={W1.glow} w={130}>{W1.power}</Tx>
            {['HP', 'ATK', 'DEF', 'SPD'].map((l, i) => <Tx key={l} x={135} y={289 + i * 11} align="center" c="#7C7C94" w={40}>{l}</Tx>)}
            <Tx x={135} y={160} s={24} align="center" c={blink ? '#FCD000' : '#FC3030'} w={100}>VS</Tx>
          </>
        ) : null}

        {inFight ? (
          <>
            <Tx x={12} y={66} c={P1C} w={110}>{W0.name.toUpperCase()}</Tx>
            <Tx x={258} y={66} c={P2C} align="right" w={110}>{W1.name.toUpperCase()}</Tx>
            {bar(0)}
            {bar(1)}
            <div style={{ position: 'absolute', left: 120, top: 74, width: 30, height: 16, background: '#000', border: '1px solid #FCD000' }}>
              <div style={{ fontFamily: PX, fontSize: 8, lineHeight: '16px', textAlign: 'center', color: '#FCD000' }}>{String(Math.max(0, 40 - Math.floor(elapsed))).padStart(2, '0')}</div>
            </div>
            <Tx x={12} y={92} c={W0.glow} w={120} s={8}>{W0.power}</Tx>
            <Tx x={258} y={92} c={W1.glow} align="right" w={120} s={8}>{W1.power}</Tx>
            {phase === 'fight' ? [0, 1].map((s) => {
              const q = shoutFor(s);
              if (!q) return null;
              const age = f - q.f;
              return <Tx key={s} x={Math.max(60, Math.min(210, fr[s * 5]))} y={fr[s * 5 + 1] - 34 - age * 0.2} align="center" w={130} c={q.color} op={age > 35 ? (45 - age) / 10 : 1}>{q.text}</Tx>;
            }) : null}
            {phase === 'fight' ? pre.nums.filter((n) => f >= n.f && f < n.f + 32).map((n, i) => {
              const age = f - n.f;
              return <Tx key={i} x={n.x + (rnd(n.f + i) - 0.5) * 10} y={n.y - 14 - age * 0.6} align="center" w={90} s={n.big ? 10 : 8} c={n.color} op={age > 22 ? (32 - age) / 10 : 1}>{n.text}</Tx>;
            }) : null}
            {slow ? <Tx x={20} y={120} c="#FCD000">{blink ? 'SLOW' : ''}</Tx> : null}
            {f >= koF && f < P + 10 ? <Tx x={135} y={190} s={32} align="center" w={260} c={blink ? '#FC3030' : '#FCFCFC'}>K.O.</Tx> : null}
          </>
        ) : null}
        {phase === 'win' ? (
          <>
            <Tx x={135} y={124} s={16} align="center" w={260} c={blink ? '#FCD000' : '#FCFCFC'}>WINNER</Tx>
            <Tx x={135} y={262} s={13} align="center" w={260} c={SIDEC[d.winner]}>{d.names[d.winner].toUpperCase()}</Tx>
            <Tx x={135} y={284} align="center" w={260} c="#FCFCFC">{d.payoff[1].toUpperCase()}</Tx>
            <Tx x={135} y={306} align="center" w={260} c="#80D010">{blink ? 'DID YOU CALL IT?' : ''}</Tx>
          </>
        ) : null}
        <Tx x={12} y={414} c="#7C7C94">@daily.sensory</Tx>
        <Tx x={228} y={414} c="#7C7C94" align="right" w={100}>{`DAY ${day}`}</Tx>
      </div>
      <AbsoluteFill style={{ backgroundImage: 'repeating-linear-gradient(to bottom, rgba(0,0,0,0) 0px, rgba(0,0,0,0) 2px, rgba(0,0,0,0.38) 2px, rgba(0,0,0,0.38) 4px)' }} />
      <AbsoluteFill style={{ backgroundImage: 'repeating-linear-gradient(to right, rgba(255,40,40,0.06) 0px, rgba(255,40,40,0.06) 1px, rgba(40,255,40,0.06) 1px, rgba(40,255,40,0.06) 2px, rgba(60,60,255,0.06) 2px, rgba(60,60,255,0.06) 3px)' }} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 85% 75% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.6) 100%)' }} />
      <AbsoluteFill style={{ background: 'linear-gradient(160deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0) 35%)' }} />
    </AbsoluteFill>
  );
};
