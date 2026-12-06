/* Pixel Perfect, retro arcade look (same cabinet as Break The Vault).
 * A 32 x 32 pixel-art picture whose pixels drift out on spiral orbits and float back; one frame per
 * speed level has every pixel home. Drawn on a 270 x 480 screen scaled x4 with no smoothing, then
 * bloom + CRT. Phases come from pixel.py; the maths here matches its check exactly (Math.round). */
import React, { useLayoutEffect, useMemo, useRef } from 'react';
import { AbsoluteFill } from 'remotion';
import { loadFont } from '@remotion/google-fonts/PressStart2P';
import { Short, Spec, rnd, useData } from './kit';

const PX = loadFont().fontFamily;
const LW = 270;
const LH = 480;
const S = 4;
const IX = 55;
const IY = 158;

type D = {
  id: string; spec: Spec; frames: number; n: number; tile: number; levelFrames: number; palette: string[]; pixels: number[];
  picture: string; amp: number[]; psi: number[]; levels: { th: number[]; w: number[]; swirl: number }[]; stars: number[];
};

const lighten = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16);
  const f = (v: number) => Math.round(v + (255 - v) * k);
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
};

export const PixelShort: React.FC<{ id: string }> = ({ id }) => {
  const d = useData<D>(id);
  if (!d) return null;
  return <Short id={id} render={(f) => <Scene d={d} f={f} />} />;
};

const pad = (n: number, w: number) => String(Math.max(0, Math.floor(n))).padStart(w, '0');

const Scene: React.FC<{ d: D; f: number }> = ({ d, f }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const buf = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = LW; c.height = LH;
    return c;
  }, []);
  const lf = d.levelFrames;
  const L = Math.min(d.levels.length - 1, Math.floor(f / lf));
  const fl = f - L * lf;
  const lv = d.levels[L];
  const N = d.n, T = d.tile, total = N * N;

  // positions (logical px) and how many pixels are home
  const pos = useMemo(() => {
    const out = new Int16Array(total * 2);
    let home = 0;
    for (let i = 0; i < total; i++) {
      const ang = lv.th[i] + lv.w[i] * (fl / 60);
      const a = d.amp[i], p = d.psi[i];
      const ox = a * (Math.cos(p) * (1 - Math.cos(ang)) - Math.sin(p) * lv.swirl * Math.sin(ang));
      const oy = a * (Math.sin(p) * (1 - Math.cos(ang)) + Math.cos(p) * lv.swirl * Math.sin(ang));
      const rx = Math.round(ox), ry = Math.round(oy);
      out[i * 2] = rx; out[i * 2 + 1] = ry;
      if (rx === 0 && ry === 0) home++;
    }
    return { out, home };
  }, [d, lv, fl, total]);

  useLayoutEffect(() => {
    const g = buf.getContext('2d')!;
    g.imageSmoothingEnabled = false;
    // night backdrop: two-tone dither tile + slow twinkling stars
    g.fillStyle = '#05081A';
    g.fillRect(0, 0, LW, LH);
    g.fillStyle = '#0A1030';
    for (let y = 0; y < LH; y += 8) for (let x = (y / 8) % 2 ? 4 : 0; x < LW; x += 8) g.fillRect(x, y, 1, 1);
    for (let k = 0; k < 46; k++) {
      const x = Math.floor(rnd(k * 3.3) * LW), y = Math.floor(rnd(k * 9.1 + 2) * LH);
      const tw = 0.5 + 0.5 * Math.sin(f / (30 + 20 * rnd(k)) + k);
      g.fillStyle = tw > 0.75 ? '#A8B8F8' : '#283868';
      g.fillRect(x, y, 1, 1);
    }
    // the frame the picture belongs in
    const P = N * T;
    g.fillStyle = '#0E1636';
    g.fillRect(IX - 3, IY - 3, P + 6, P + 6);
    g.fillStyle = '#05081A';
    g.fillRect(IX - 1, IY - 1, P + 2, P + 2);
    g.fillStyle = '#3C4C8C';
    for (const [x, y] of [[IX - 3, IY - 3], [IX + P + 1, IY - 3], [IX - 3, IY + P + 1], [IX + P + 1, IY + P + 1]]) g.fillRect(x, y, 2, 2);
    // pixels: home ones draw full size and seamless, flying ones a size smaller and a touch brighter
    const { out } = pos;
    for (let i = 0; i < total; i++) {
      const rx = out[i * 2], ry = out[i * 2 + 1];
      const r = Math.floor(i / N), c = i % N;
      const col = d.palette[d.pixels[i]];
      if (rx === 0 && ry === 0) {
        g.fillStyle = col;
        g.fillRect(IX + c * T, IY + r * T, T, T);
      } else {
        const dist = Math.hypot(rx, ry);
        g.fillStyle = lighten(col, Math.min(0.22, dist / 160));
        g.fillRect(IX + c * T + rx, IY + r * T + ry, T - 1, T - 1);
      }
    }
    // goal thumbnail, 1 logical px per picture pixel
    const TX = 119, TY = 6;
    g.fillStyle = '#3C4C8C';
    g.fillRect(TX - 2, TY - 2, N + 4, N + 4);
    for (let i = 0; i < total; i++) {
      g.fillStyle = d.palette[d.pixels[i]];
      g.fillRect(TX + (i % N), TY + Math.floor(i / N), 1, 1);
    }

    const o = ref.current?.getContext('2d');
    if (!o) return;
    o.globalCompositeOperation = 'source-over';
    o.globalAlpha = 1;
    o.filter = 'none';
    o.imageSmoothingEnabled = false;
    o.drawImage(buf, 0, 0, LW * S, LH * S);
    o.globalCompositeOperation = 'lighter';
    o.globalAlpha = 0.26;
    o.imageSmoothingEnabled = true;
    o.filter = 'blur(10px)';
    o.drawImage(buf, 0, 0, LW * S, LH * S);
    o.filter = 'none';
    o.globalAlpha = 1;
    o.globalCompositeOperation = 'source-over';
  });

  const T8: React.FC<{ x: number; y: number; s?: number; c?: string; align?: 'left' | 'center' | 'right'; w?: number; children: React.ReactNode }> = ({ x, y, s = 8, c = '#FCFCFC', align = 'left', w = 120, children }) => (
    <div style={{ position: 'absolute', left: align === 'center' ? x - w / 2 : align === 'right' ? x - w : x, top: y, width: w, textAlign: align,
      fontFamily: PX, fontSize: s, lineHeight: `${s + 4}px`, color: c, whiteSpace: 'pre', textShadow: `1px 1px 0 #000, 0 0 4px ${c}88` }}>{children}</div>
  );

  const title = String(d.spec.title).toUpperCase();
  const day = d.spec.day as number;
  const pop = fl < 40 && L > 0;
  const hot = L >= 4;
  const chipC = hot ? '#FC3030' : '#80D010';
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <canvas ref={ref} width={LW * S} height={LH * S} style={{ position: 'absolute', left: 0, top: 0, width: LW * S, height: LH * S }} />
      <div style={{ position: 'absolute', left: 0, top: 0, width: LW, height: LH, transform: `scale(${S})`, transformOrigin: '0 0' }}>
        <T8 x={16} y={8} c="#FC3030">SPEED</T8>
        <T8 x={16} y={18}>{`${L + 1}/${d.levels.length}`}</T8>
        <T8 x={254} y={8} c="#FC3030" align="right">PIXELS</T8>
        <T8 x={254} y={18} c={pos.home === total ? '#FCD000' : '#FCFCFC'} align="right">{`${pad(pos.home, 4)}/${total}`}</T8>
        <div style={{ position: 'absolute', left: 135 - 26, top: 46, width: 52, height: 13, background: '#FCD000', boxShadow: '2px 2px 0 #D82800' }}>
          <div style={{ fontFamily: PX, fontSize: 8, lineHeight: '13px', textAlign: 'center', color: '#000' }}>DAY {day}</div>
        </div>
        <div style={{ position: 'absolute', left: 15, width: 240, top: 66, textAlign: 'center', fontFamily: PX, fontSize: title.length > 18 ? 11 : 13, lineHeight: title.length > 18 ? '17px' : '19px', color: '#FCFCFC',
          textShadow: '2px 2px 0 #3C4CFC, 0 0 6px rgba(255,255,255,0.35)' }}>{title}</div>
        {/* speed pips */}
        <div style={{ position: 'absolute', left: 135 - 52, top: 112, width: 104, display: 'flex', justifyContent: 'space-between' }}>
          {d.levels.map((_, k) => (
            <div key={k} style={{ width: 12, height: 6, background: k < L ? '#3C4C8C' : k === L ? chipC : '#141C40', boxShadow: k === L ? `0 0 4px ${chipC}` : 'none' }} />
          ))}
        </div>
        {pop ? (
          <T8 x={135} y={124} s={8} align="center" w={200} c={Math.floor(fl / 5) % 2 ? '#FFFFFF' : chipC}>{`SPEED ${L + 1}${L === d.levels.length - 1 ? '  MAX' : ''}`}</T8>
        ) : null}
        <T8 x={135} y={348} align="center" w={240} c="#7C88C8">{`PAUSE ON 1024/1024`}</T8>
        <T8 x={16} y={378} c="#5C6898" w={200}>@daily.sensory</T8>
      </div>
      {/* CRT */}
      <AbsoluteFill style={{ backgroundImage: 'repeating-linear-gradient(to bottom, rgba(0,0,0,0) 0px, rgba(0,0,0,0) 2px, rgba(0,0,0,0.34) 2px, rgba(0,0,0,0.34) 4px)' }} />
      <AbsoluteFill style={{ backgroundImage: 'repeating-linear-gradient(to right, rgba(255,40,40,0.05) 0px, rgba(255,40,40,0.05) 1px, rgba(40,255,40,0.05) 1px, rgba(40,255,40,0.05) 2px, rgba(60,60,255,0.05) 2px, rgba(60,60,255,0.05) 3px)' }} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 85% 75% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.6) 100%)' }} />
      <AbsoluteFill style={{ background: 'linear-gradient(160deg, rgba(255,255,255,0.05) 0%, rgba(255,255,255,0) 35%)' }} />
    </AbsoluteFill>
  );
};
