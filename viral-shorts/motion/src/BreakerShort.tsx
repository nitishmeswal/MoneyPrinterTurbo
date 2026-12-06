/* Break The Vault, retro arcade cabinet look.
 * The game is drawn pixel by pixel on a 270 x 480 screen (sim units / 4), scaled x4 with no smoothing,
 * then a CRT pass: bloom, scanlines, aperture grille, vignette. Text uses a pixel font.
 * Every position comes from breaker.py; this file only draws. */
import React, { useLayoutEffect, useMemo, useRef } from 'react';
import { AbsoluteFill } from 'remotion';
import { loadFont } from '@remotion/google-fonts/PressStart2P';
import { Short, Spec, rnd, useData } from './kit';

const PX = loadFont().fontFamily;
const LW = 270;
const LH = 480;
const S = 4;

type Cell = [number, number, number, number, number, number]; // r, c, v, colour, gold, region
type D = {
  id: string; spec: Spec; frames: number; payoffAt: number; payoff: string[]; outcome: string;
  grid: { x0: number; y0: number; cw: number; ch: number; cols: number; rows: number; py: number; r: number };
  layoutName: string; limit: number; total: number; left: number; intro: number; n: number;
  cells: Cell[]; gates: number[][][]; regions: number;
  rt: number[]; px: number[]; pw: number[]; balls: number[][]; inside: number[]; spare: number[];
  bricks: [number, number, number, number][]; fx: any[]; caps: [number, number, number, number, number, string, number][];
  slow: [number, number][]; firstIn: number;
};

const ROWC = ['#FCFCFC', '#FC7460', '#3CBCFC', '#80D010', '#FC74B4', '#FCD000', '#FC9838', '#9878F8', '#D82800'];
const POW: Record<string, { ch: string; color: string; shout: string }> = {
  multi: { ch: 'M', color: '#3CBCFC', shout: 'MULTI BALL' },
  fire: { ch: 'F', color: '#FC7460', shout: 'FIRE BALL' },
  bomb: { ch: 'B', color: '#D82800', shout: 'BOMB' },
  plus: { ch: '+', color: '#80D010', shout: '+3 BALLS' },
  big: { ch: 'W', color: '#FCD000', shout: 'WIDE' },
  nuke: { ch: 'N', color: '#9878F8', shout: 'NUKE!!' },
};
const GLYPH: Record<string, string[]> = {
  M: ['101', '111', '111', '101', '101'], F: ['111', '100', '110', '100', '100'], B: ['110', '101', '110', '101', '110'],
  '+': ['000', '010', '111', '010', '000'], W: ['101', '101', '111', '111', '101'], N: ['110', '101', '101', '101', '101'],
  '?': ['111', '001', '010', '000', '010'],
};
const BG = [['#06104A', '#0E2070'], ['#062A10', '#0C4420'], ['#2A0610', '#4A0E1E'], ['#1A0640', '#2E0E62'], ['#04262A', '#0A4048']];
const CAP_V = 330;
const PTS = [50, 60, 70, 80, 90, 100, 110, 120, 80];

const mixc = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16);
  const f = (v: number) => Math.max(0, Math.min(255, Math.round(k >= 0 ? v + (255 - v) * k : v * (1 + k))));
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
};

type Pre = {
  dead: Map<number, number>; hits: Map<number, number[]>; breaks: { f: number; cell: number }[]; removed: Map<number, number>;
  info: Map<number, Cell>; left: Int16Array; score: Int32Array; hiBase: number; tile: HTMLCanvasElement;
};

export const BreakerShort: React.FC<{ id: string }> = ({ id }) => {
  const d = useData<D>(id);
  const pre = useMemo<Pre | null>(() => {
    if (!d) return null;
    const { cols } = d.grid;
    const info = new Map<number, Cell>();
    for (const c of d.cells) info.set(c[0] * cols + c[1], c);
    const dead = new Map<number, number>();
    const hits = new Map<number, number[]>();
    const breaks: { f: number; cell: number }[] = [];
    for (const [f, cell, kind] of d.bricks) {
      if (kind === 1) { dead.set(cell, f); breaks.push({ f, cell }); }
      else { if (!hits.has(cell)) hits.set(cell, []); hits.get(cell)!.push(f); }
    }
    breaks.sort((a, b) => a.f - b.f);
    const removed = new Map<number, number>();
    for (const e of d.fx) if (e[1] === 'shatter' || e[1] === 'release') for (const cell of e[3]) removed.set(cell, e[0]);
    const left = new Int16Array(d.frames + 1);
    const score = new Int32Array(d.frames + 1);
    let n = d.total, s = 0, bi = 0;
    for (let f = 0; f <= d.frames; f++) {
      while (bi < breaks.length && breaks[bi].f <= f) {
        const c = info.get(breaks[bi].cell);
        if (c) {
          if (c[5] > 0) n--;
          s += c[4] ? 500 : c[2] >= 3 ? 200 : c[2] === 2 ? 100 : PTS[c[3] % PTS.length];
        }
        bi++;
      }
      left[f] = Math.max(0, n);
      score[f] = s * 10;
    }
    // background tile (one per day)
    const [b0, b1] = BG[((d.spec.day as number) - 1) % BG.length];
    const tile = document.createElement('canvas');
    tile.width = 16; tile.height = 16;
    const t = tile.getContext('2d')!;
    t.fillStyle = b0; t.fillRect(0, 0, 16, 16);
    t.fillStyle = b1;
    for (let i = 0; i < 8; i++) { t.fillRect(8 + i, i, 1, 1); t.fillRect(15 - i, 8 + i, 1, 1); t.fillRect(8 - i, 15 - i, 1, 1); t.fillRect(i, 8 - i, 1, 1); }
    t.fillRect(7, 7, 2, 2);
    return { dead, hits, breaks, removed, info, left, score, hiBase: Math.round((s * 10 * 0.9) / 1000) * 1000 + 20000, tile };
  }, [d]);
  if (!d || !pre) return null;
  return <Short id={id} render={(f) => <Scene d={d} pre={pre} f={f} />} />;
};

const pad = (n: number, w: number) => String(Math.max(0, Math.floor(n))).padStart(w, '0');

const Scene: React.FC<{ d: D; pre: Pre; f: number }> = ({ d, pre, f }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const buf = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = LW; c.height = LH;
    return c;
  }, []);
  const { x0, y0, cw, ch, cols } = d.grid;
  const idx = Math.max(0, Math.min(d.n - 1, f - d.intro));
  const P = Math.round(d.payoffAt * 60);
  const ended = f >= P;
  const t = d.rt[idx] ?? 0;
  const day = d.spec.day as number;

  // shake in whole screen pixels
  let shake = 0;
  for (const e of d.fx) {
    if (e[1] === 'boom' && f >= e[0] && f < e[0] + 16) shake = Math.max(shake, e[5] === 'nuke' ? 4 : 2);
    if ((e[1] === 'shatter' || e[1] === 'release') && f >= e[0] && f < e[0] + 20) shake = Math.max(shake, 4);
  }
  if (f >= d.firstIn && f < d.firstIn + 14) shake = Math.max(shake, 2);
  if (ended && d.outcome === 'yes' && f < P + 20) shake = Math.max(shake, 4);
  const sx = shake ? Math.round((rnd(f * 3.1) - 0.5) * 2 * shake) : 0;
  const sy = shake ? Math.round((rnd(f * 7.7 + 1) - 0.5) * 2 * shake) : 0;

  useLayoutEffect(() => {
    const g = buf.getContext('2d')!;
    g.imageSmoothingEnabled = false;
    g.fillStyle = '#000';
    g.fillRect(0, 0, LW, LH);
    const R = (x: number, y: number, w: number, h: number, c: string) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), w, h); };
    const FX0 = x0 / S, FY0 = y0 / S, FX1 = (x0 + cols * cw) / S, FY1 = 360;
    // field backdrop
    g.save();
    g.beginPath();
    g.rect(FX0, FY0, FX1 - FX0, FY1 - FY0);
    g.clip();
    g.fillStyle = g.createPattern(pre.tile, 'repeat')!;
    g.translate(0, Math.floor(f / 8) % 16);
    g.fillRect(FX0, FY0 - 16, FX1 - FX0, FY1 - FY0 + 16);
    g.restore();
    g.fillStyle = 'rgba(0,0,0,0.35)';
    g.fillRect(FX0, FY0, FX1 - FX0, FY1 - FY0);
    // pipes
    const pipe = (x: number, y: number, w: number, h: number, vertical: boolean) => {
      R(x, y, w, h, '#7C7C94');
      if (vertical) { R(x + 1, y, 1, h, '#D8D8EC'); R(x + w - 1, y, 1, h, '#34344A'); for (let yy = y + 10; yy < y + h; yy += 24) { R(x, yy, w, 3, '#B8B8CC'); R(x + 1, yy + 1, 1, 1, '#FFFFFF'); } }
      else { R(x, y + 1, w, 1, '#D8D8EC'); R(x, y + h - 1, w, 1, '#34344A'); for (let xx = x + 10; xx < x + w; xx += 24) { R(xx, y, 3, h, '#B8B8CC'); R(xx + 1, y + 1, 1, 1, '#FFFFFF'); } }
    };
    pipe(FX0 - 4, FY0 - 4, 4, FY1 - FY0 + 4, true);
    pipe(FX1, FY0 - 4, 4, FY1 - FY0 + 4, true);
    pipe(FX0 - 4, FY0 - 4, FX1 - FX0 + 8, 4, false);

    const glyph = (chr: string, x: number, y: number, c: string) => {
      const gl = GLYPH[chr];
      if (!gl) return;
      gl.forEach((row, j) => [...row].forEach((b, i) => { if (b === '1') R(x + i, y + j, 1, 1, c); }));
    };

    // cells
    for (const c of d.cells) {
      const [r, cc, v, colour, gold] = c;
      const key = r * cols + cc;
      const appear = f >= 40 ? 1 : f >= 4 + r * 1.5 ? 1 : 0;
      if (!appear) continue;
      let x = FX0 + cc * (cw / S);
      let y = FY0 + r * (ch / S);
      const W = cw / S, H = ch / S;
      if (v === -1 || v === -2) {
        const gone = pre.removed.get(key);
        const blow = gone !== undefined && f >= gone ? f - gone : ended && d.outcome === 'yes' ? f - P : -1;
        if (blow >= 0) {
          const a = rnd(key * 3.3) * Math.PI * 2;
          const sp = 1.6 + rnd(key * 5.1) * 3;
          x += Math.cos(a) * sp * blow;
          y += Math.sin(a) * sp * blow + 0.09 * blow * blow;
          if (blow > 60 || y > LH) continue;
        }
        if (v === -1) {
          R(x, y, W, H, '#30303E');
          R(x, y, W - 1, H - 1, '#6C6C80');
          R(x, y, W - 1, 1, '#A8A8BC');
          R(x, y, 1, H - 1, '#A8A8BC');
          R(x + 2, y + 2, 1, 1, '#E0E0F0');
          R(x + W - 4, y + H - 3, 1, 1, '#24242E');
        } else {
          R(x, y, W, H, '#001808');
          const blink = Math.floor(f / 8) % 2 === 0;
          const col = blink ? '#80D010' : '#38A800';
          const o = Math.floor(f / 4) % 3;
          R(x + 4, y + 1 + (2 - o), 2, 1, col);
          R(x + 3, y + 2 + (2 - o), 4, 1, col);
          R(x, y, 1, H, '#80D010');
          R(x + W - 1, y, 1, H, '#80D010');
        }
        continue;
      }
      const deadAt = pre.dead.get(key);
      if (deadAt !== undefined && f >= deadAt + 2) continue;
      const hs = pre.hits.get(key) ?? [];
      let hp = v, last = -99;
      for (const h of hs) if (h <= f) { hp--; last = h; }
      const white = (deadAt !== undefined && f >= deadAt) || f - last < 3;
      let base = gold ? (Math.floor(f / 10) % 2 ? '#FCD000' : '#FC9838') : hp >= 3 ? '#B88848' : hp === 2 ? '#B8B8C8' : ROWC[colour % ROWC.length];
      if (white) base = '#FFFFFF';
      R(x, y, W, H, '#000000');
      R(x, y, W - 1, H - 1, base);
      R(x, y, W - 1, 1, mixc(base, 0.55));
      R(x, y, 1, H - 1, mixc(base, 0.55));
      R(x + 1, y + H - 2, W - 2, 1, mixc(base, -0.3));
      if (hp >= 2 && !white) {
        const sh = f - last;
        if (sh >= 0 && sh < 10) R(x + sh, y + 1, 2, H - 3, '#FFFFFF');
        if (hp >= 3) { R(x + 2, y + 2, 1, 1, '#FCE0A0'); R(x + W - 4, y + 2, 1, 1, '#FCE0A0'); }
      }
      if (hs.length && hs[0] <= f && hp >= 1 && !white) { R(x + 3, y + 1, 1, 2, '#000'); R(x + 4, y + 3, 1, 1, '#000'); }
      if (gold && !white) glyph('?', x + 3, y, '#7A3000');
    }

    // debris
    for (let i = pre.breaks.length - 1; i >= 0; i--) {
      const b = pre.breaks[i];
      if (b.f > f) continue;
      const age = f - b.f;
      if (age > 26) break;
      const c = pre.info.get(b.cell);
      if (!c) continue;
      const cx = FX0 + (c[1] + 0.5) * (cw / S), cy = FY0 + (c[0] + 0.5) * (ch / S);
      const col = c[4] ? '#FCD000' : c[2] >= 2 ? '#B8B8C8' : ROWC[c[3] % ROWC.length];
      for (let k = 0; k < 5; k++) {
        const a = rnd(b.cell * 13 + k * 7) * Math.PI * 2;
        const sp = 0.6 + rnd(b.cell * 3 + k) * 1.3;
        R(cx + Math.cos(a) * sp * age, cy + Math.sin(a) * sp * age + 0.05 * age * age, k % 2 ? 1 : 2, 1, col);
      }
    }

    // explosions (dithered pixel discs)
    for (const e of d.fx) {
      if (e[1] !== 'boom' || f < e[0] || f > e[0] + 28) continue;
      const age = f - e[0];
      const nuke = e[5] === 'nuke';
      const rr = (e[4] * (ch / S) * (nuke ? 1.7 : 1.5)) * Math.min(1, 0.25 + age / 10);
      const cx = e[2] / S, cy = e[3] / S;
      const cols3 = age < 6 ? ['#FFFFFF', '#FCD000'] : age < 14 ? ['#FCD000', '#FC7460'] : ['#D82800', '#7A1000'];
      for (let yy = Math.floor(cy - rr); yy <= cy + rr; yy++) {
        for (let xx = Math.floor(cx - rr); xx <= cx + rr; xx++) {
          const dd = Math.hypot(xx - cx, yy - cy);
          if (dd > rr) continue;
          if (age > 14 && (xx + yy + age) % 2) continue;
          R(xx, yy, 1, 1, dd < rr * 0.55 ? cols3[0] : cols3[1]);
        }
      }
    }

    // capsules
    for (const c of d.caps) {
      const [f0, f1, x, yc, t0, kind, got] = c;
      if (f < f0 || f >= f1 + (got ? 0 : 1)) continue;
      const y = (yc + CAP_V * (t - t0)) / S;
      if (y > LH) continue;
      const p = POW[kind];
      const cx = Math.round(x / S - 6), cy = Math.round(y - 3);
      R(cx + 1, cy, 10, 6, p.color);
      R(cx, cy + 1, 12, 4, p.color);
      R(cx + 1, cy, 10, 1, mixc(p.color, 0.6));
      R(cx + 1, cy + 5, 10, 1, mixc(p.color, -0.45));
      R(cx + 1 + ((Math.floor(f / 3)) % 10), cy + 1, 1, 4, mixc(p.color, 0.4));
      glyph(p.ch, cx + 4, cy + 0.5, '#FFFFFF');
    }

    // balls
    const fl = d.balls[idx] ?? [];
    for (let k = 0; k + 2 < fl.length; k += 3) {
      const bx = Math.round(fl[k] / S), by = Math.round(fl[k + 1] / S), flag = fl[k + 2];
      const fire = flag & 1, bomb = flag & 2;
      if (fire) {
        const pv = d.balls[Math.max(0, idx - 2)] ?? [];
        if (pv[k] !== undefined) R(Math.round(pv[k] / S) - 1, Math.round(pv[k + 1] / S) - 1, 3, 3, '#D82800');
      }
      const c = fire ? (f % 4 < 2 ? '#FCD000' : '#FC9838') : bomb ? (f % 8 < 4 ? '#FC3030' : '#FFFFFF') : '#FFFFFF';
      R(bx - 1, by - 2, 3, 5, c);
      R(bx - 2, by - 1, 5, 3, c);
      R(bx - 1, by - 1, 1, 1, '#FFFFFF');
      R(bx + 1, by + 1, 1, 1, fire ? '#D82800' : '#9898B0');
    }

    // paddle
    const px = d.px[idx] / S, pw = d.pw[idx] / S, py = d.grid.py / S;
    const hitP = d.fx.some((e) => e[1] === 'paddle' && f >= e[0] && f < e[0] + 4);
    const left = Math.round(px - pw / 2), wid = Math.round(pw);
    R(left + 4, py, wid - 8, 5, hitP ? '#FFFFFF' : '#A8A8BC');
    R(left + 4, py, wid - 8, 1, '#F0F0FF');
    R(left + 4, py + 4, wid - 8, 1, '#50506A');
    R(left + 4, py + 2, wid - 8, 1, '#D8D8EC');
    for (const ex of [left, left + wid - 4]) {
      R(ex, py, 4, 5, '#D82800');
      R(ex + 1, py, 2, 1, '#FC7460');
      R(ex, py + 4, 4, 1, '#7A1000');
    }
    R(left + 3, py + 1, 1, 3, '#3CBCFC');
    R(left + wid - 4, py + 1, 1, 3, '#3CBCFC');

    // spare paddles (lives), bottom-left
    const spare = d.spare[idx] ?? 0;
    for (let i = 0; i < spare; i++) { R(16 + i * 14, 366, 12, 3, '#A8A8BC'); R(16 + i * 14, 366, 2, 3, '#D82800'); R(26 + i * 14, 366, 2, 3, '#D82800'); }

    // to the real canvas, with bloom
    const out = ref.current;
    if (!out) return;
    const o = out.getContext('2d')!;
    o.globalCompositeOperation = 'source-over';
    o.globalAlpha = 1;
    o.filter = 'none';
    o.fillStyle = '#000';
    o.fillRect(0, 0, LW * S, LH * S);
    o.imageSmoothingEnabled = false;
    o.drawImage(buf, sx * S, sy * S, LW * S, LH * S);
    o.globalCompositeOperation = 'lighter';
    o.globalAlpha = 0.32;
    o.imageSmoothingEnabled = true;
    o.filter = 'blur(10px)';
    o.drawImage(buf, sx * S, sy * S, LW * S, LH * S);
    o.filter = 'none';
    o.globalAlpha = 1;
    o.globalCompositeOperation = 'source-over';
  });

  // ---------------- text layer (pixel font, screen pixels)
  const remain = Math.max(0, d.limit - t);
  const urgent = remain < 5 && !ended;
  const score = pre.score[Math.min(f, d.frames)];
  const hi = Math.max(pre.hiBase, score);
  const left = pre.left[Math.min(f, d.frames)];
  const insideN = d.inside[idx] ?? 0;
  const blink = Math.floor(f / 15) % 2 === 0;

  const shouts: { at: number; text: string; color: string; big?: boolean }[] = [];
  for (const e of d.fx) {
    if (e[1] === 'in') shouts.push({ at: e[0], text: e[5] ? (e[2] === 2 ? (d.layoutName === 'THE CORE' ? 'CORE IN!' : 'VAULT 2 IN!') : "IT'S IN!") : 'IN!', color: '#80D010', big: !!e[5] });
    else if (e[1] === 'power') shouts.push({ at: e[0], text: POW[e[2]].shout, color: POW[e[2]].color, big: e[2] === 'nuke' || e[2] === 'multi' });
    else if (e[1] === 'shatter') shouts.push({ at: e[0], text: 'CORE BROKEN', color: '#9878F8', big: true });
    else if (e[1] === 'release') shouts.push({ at: e[0], text: d.regions > 1 ? `VAULT ${e[2]} CLEAR` : 'VAULT OPEN', color: '#FCD000', big: true });
    else if (e[1] === 'lost') shouts.push({ at: e[0], text: 'MISS!', color: '#FC3030' });
    else if (e[1] === 'serve' && d.spare[Math.max(0, Math.min(d.n - 1, e[0] - d.intro))] === 0) shouts.push({ at: e[0], text: 'LAST BALL', color: '#FC3030', big: true });
  }
  shouts.sort((a, b) => a.at - b.at);
  let shout: (typeof shouts)[number] | null = null;
  for (const s of shouts) if (s.at <= f && f < s.at + (s.big ? 75 : 40)) shout = s;
  if (ended || f < d.intro) shout = null;
  const slow = d.slow.some(([a, b]) => f >= a && f < b) && !ended;

  const T: React.FC<{ x: number; y: number; s?: number; c?: string; align?: 'left' | 'center' | 'right'; w?: number; children: React.ReactNode; outline?: boolean }> = ({ x, y, s = 8, c = '#FCFCFC', align = 'left', w, children, outline }) => (
    <div style={{ position: 'absolute', left: align === 'center' ? x - (w ?? 240) / 2 : align === 'right' ? x - (w ?? 240) : x, top: y, width: w ?? (align === 'left' ? undefined : 240), textAlign: align,
      fontFamily: PX, fontSize: s, lineHeight: `${s + 4}px`, color: c, whiteSpace: 'pre-wrap',
      textShadow: outline ? '1px 0 #000, -1px 0 #000, 0 1px #000, 0 -1px #000, 1px 1px #000, 2px 2px #000' : `1px 1px 0 #000, 0 0 4px ${c}88` }}>{children}</div>
  );

  const title = String(d.spec.title).toUpperCase();
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <canvas ref={ref} width={LW * S} height={LH * S} style={{ position: 'absolute', left: 0, top: 0, width: LW * S, height: LH * S }} />
      <div style={{ position: 'absolute', left: sx * S, top: sy * S, width: LW, height: LH, transform: `scale(${S})`, transformOrigin: '0 0' }}>
        <T x={16} y={4} c="#FC3030">1UP</T>
        <T x={16} y={13}>{pad(score, 6)}</T>
        <T x={124} y={4} c="#FC3030" align="center" w={120}>HI-SCORE</T>
        <T x={124} y={13} align="center" w={120}>{pad(hi, 6)}</T>
        <T x={228} y={4} c="#FC3030" align="right" w={60}>TIME</T>
        <T x={228} y={13} c={urgent && blink ? '#FC3030' : '#FCFCFC'} align="right" w={60}>{remain.toFixed(1)}</T>
        <div style={{ position: 'absolute', left: 135 - 26, top: 32, width: 52, height: 13, background: '#FCD000', boxShadow: '2px 2px 0 #D82800' }}>
          <div style={{ fontFamily: PX, fontSize: 8, lineHeight: '13px', textAlign: 'center', color: '#000' }}>DAY {day}</div>
        </div>
        <div style={{ position: 'absolute', left: 15, width: 240, top: 52, textAlign: 'center', fontFamily: PX, fontSize: title.length > 18 ? 11 : 13, lineHeight: title.length > 18 ? '17px' : '19px', color: '#FCFCFC',
          textShadow: '2px 2px 0 #D82800, 0 0 6px rgba(255,255,255,0.35)' }}>{title}</div>
        <T x={16} y={100} c="#3CBCFC">BRICKS {pad(left, 3)}</T>
        <T x={228} y={100} c={insideN ? '#80D010' : '#7C7C94'} align="right" w={80}>IN {pad(insideN, 2)}</T>
        <T x={228} y={364} c="#7C7C94" align="right" w={90}>ROUND {day}</T>
        <T x={16} y={378} c="#7C7C94">@daily.sensory</T>

        {f < d.intro + 30 ? (
          <>
            <T x={135} y={272} align="center" c="#FCD000" w={230}>{`STAGE ${day}  ${d.layoutName}`}</T>
            <T x={135} y={290} align="center" c="#FCFCFC" w={230}>{f < d.intro ? (blink ? 'READY' : ' ') : 'GO!'}</T>
            <T x={135} y={308} align="center" c="#80D010" w={230}>{`${d.limit} SEC · ${d.total} BRICKS`}</T>
          </>
        ) : null}
        {f < 170 && d.gates[0] ? (() => {
          const gc = d.gates[0];
          const gx = (x0 + (gc.reduce((s, q) => s + q[1], 0) / gc.length + 0.5) * cw) / S;
          const gy = (y0 + (gc[0][0] + 1) * ch) / S;
          return blink ? <T x={Math.max(70, Math.min(200, gx))} y={gy + 4} align="center" w={120} c="#80D010" outline>{'▲\nONLY WAY IN'}</T> : null;
        })() : null}
        {slow ? <T x={20} y={122} c="#FCD000" outline>{blink ? 'SLOW' : ''}</T> : null}
        {shout ? (
          <T x={135} y={shout.big ? 210 : 300} s={shout.big ? 16 : 8} align="center" w={250} c={Math.floor((f - shout.at) / 4) % 2 && shout.big ? '#FFFFFF' : shout.color} outline>{shout.text}</T>
        ) : null}
        {ended ? (
          <>
            <div style={{ position: 'absolute', left: 25, top: 196, width: 220, height: 64, background: 'rgba(0,0,0,0.78)', border: `2px solid ${d.outcome === 'yes' ? '#80D010' : '#FC3030'}` }} />
            <T x={135} y={206} s={16} align="center" w={230} c={d.outcome === 'yes' ? (blink ? '#80D010' : '#FCD000') : '#FC3030'} outline>{d.outcome === 'yes' ? 'ROUND CLEAR' : 'TIME OVER'}</T>
            <T x={135} y={232} align="center" w={230} c="#FCFCFC">{d.payoff[1].toUpperCase()}</T>
            {d.outcome !== 'yes' && f > P + 70 ? <T x={135} y={244} align="center" w={230} c="#FC3030">{blink ? 'GAME OVER' : ''}</T> : null}
          </>
        ) : null}
      </div>
      {/* CRT */}
      <AbsoluteFill style={{ backgroundImage: 'repeating-linear-gradient(to bottom, rgba(0,0,0,0) 0px, rgba(0,0,0,0) 2px, rgba(0,0,0,0.38) 2px, rgba(0,0,0,0.38) 4px)' }} />
      <AbsoluteFill style={{ backgroundImage: 'repeating-linear-gradient(to right, rgba(255,40,40,0.06) 0px, rgba(255,40,40,0.06) 1px, rgba(40,255,40,0.06) 1px, rgba(40,255,40,0.06) 2px, rgba(60,60,255,0.06) 2px, rgba(60,60,255,0.06) 3px)' }} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 85% 75% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.6) 100%)' }} />
      <AbsoluteFill style={{ background: 'linear-gradient(160deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0) 35%)', opacity: 0.9 + 0.1 * Math.sin(f * 1.7) }} />
    </AbsoluteFill>
  );
};
