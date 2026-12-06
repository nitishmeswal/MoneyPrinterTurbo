/* design-work kit: the motion layer shared by all 20 style references (9:16, 1080x1920, 30 fps).
 *
 * Adapted from recaphub-promo/motion/src/kit.tsx (brand removed, vertical frame, a few additions):
 *  - curves (EXPO arrivals, EIO whips, BACK pops), lerp / spr / keys
 *  - Film: shots on a beat grid + music + sound cues, optional film finish (grain, vignette)
 *  - Cam + Layer: a camera with parallax depth and a slow handheld drift
 *  - Shot: designed hand-overs (whip, push, dive, zoom, rise, fade)
 *  - Blur: real motion blur (sub-frame samples), only in the final pass
 *  - Rise / Stagger / Pop / Count / Typed / Draw / Cursor / Photo / Flash / Shake / Grain
 */
import React, { createContext, useContext, useId } from 'react';
import { AbsoluteFill, Audio, Easing, Freeze, Img, Sequence, getInputProps, interpolate, random, spring, staticFile, useCurrentFrame } from 'remotion';

export const FPS = 30;
export const W = 1080;
export const H = 1920;

// ------------------------------------------------------------------ curves
export const EXPO = Easing.bezier(0.16, 1, 0.3, 1); // fast start, long soft landing: arrivals
export const INOUT = Easing.bezier(0.65, 0, 0.35, 1); // camera moves
export const EIO = Easing.bezier(0.83, 0, 0.17, 1); // strong in-out: whips, dives, cursor travel
export const OUTQ = Easing.bezier(0.25, 1, 0.5, 1);
export const INQ = Easing.bezier(0.5, 0, 0.75, 0); // exits
export const INX = Easing.bezier(0.7, 0, 0.84, 0); // hard accelerate: speed ramps, zoom-throughs
export const BACK = Easing.bezier(0.34, 1.56, 0.64, 1); // overshoot: pops
export const LIN = (x: number) => x;
export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

export const lerp = (t: number, a: number, b: number, from = 0, to = 1, ease: (x: number) => number = EXPO) =>
  b <= a ? (t >= b ? to : from) : interpolate(t, [a, b], [from, to], { ...clamp, easing: ease });
export const spr = (t: number, at: number, kind: 'soft' | 'snap' | 'bouncy' | 'slam' = 'soft') => {
  if (t < at) return 0;
  const config =
    kind === 'snap' ? { damping: 22, mass: 0.6, stiffness: 220 } :
    kind === 'bouncy' ? { damping: 11, mass: 0.6, stiffness: 190 } :
    kind === 'slam' ? { damping: 14, mass: 0.5, stiffness: 420 } :
    { damping: 17, mass: 0.85, stiffness: 140 };
  return spring({ frame: (t - at) * FPS, fps: FPS, config });
};
export const src = (p: string) => staticFile(p);
export const mix = (a: number, b: number, p: number) => a + (b - a) * p;
export const keys = (t: number, ks: [number, number, ((x: number) => number)?][]) => {
  if (t <= ks[0][0]) return ks[0][1];
  for (let i = 0; i < ks.length - 1; i++) if (t <= ks[i + 1][0]) return interpolate(t, [ks[i][0], ks[i + 1][0]], [ks[i][1], ks[i + 1][1]], { ...clamp, easing: ks[i + 1][2] ?? INOUT });
  return ks[ks.length - 1][1];
};

// ------------------------------------------------------------------ film + shots on a beat grid
export type Sfx =
  | 'whoosh' | 'whoosh-soft' | 'whip' | 'swish' | 'pop' | 'pop-soft' | 'click' | 'tick' | 'key' | 'ding' | 'chime'
  | 'riser' | 'impact' | 'thud' | 'shimmer' | 'snap' | 'slide' | 'bubble' | 'page' | 'stamp'
  | 'glitch' | 'shutter' | 'tape-stop' | 'sub-drop' | 'reverse' | 'zap' | 'buzz' | 'scribble' | 'boom'
  | 'harp-0' | 'harp-1' | 'harp-2' | 'harp-3' | 'harp-4' | 'harp-5' | 'harp-6' | 'boing' | 'squish' | 'fold' | 'tock';
export type Cue = [number, Sfx, number?];
export type ShotCtx = { t: number; B: (n: number) => number; dur: number; T: number };
export type ShotDef = {
  from: number;
  to: number;
  name: string;
  render: (c: ShotCtx) => React.ReactNode;
  /** sound cues in shot time (seconds; use B(n) for beats) */
  sfx?: (B: (n: number) => number) => Cue[];
  /** render with motion blur in the final pass */
  mb?: boolean;
};
export type FilmDef = {
  id: string; bpm: number; music: string; shots: ShotDef[]; tail?: number; musicVol?: number;
  /** extra audio (a voice-over) placed at t seconds */
  voice?: { file: string; at: number; vol?: number };
  /** film finish over everything: grain strength (0..1) and vignette (0..1) */
  grain?: number; vignette?: number;
};

const INPUT = getInputProps() as { mb?: boolean; samples?: number };
export const MB_ON = !!INPUT.mb;
const SAMPLES = INPUT.samples ?? 6;

export const spbOf = (f: FilmDef) => 60 / f.bpm;
export const endBeat = (f: FilmDef) => Math.max(...f.shots.map((s) => s.to));
export const framesOf = (f: FilmDef) => Math.ceil((endBeat(f) * spbOf(f) + (f.tail ?? 0)) * FPS);

const ShotBody: React.FC<{ spb: number; dur: number; start: number; render: ShotDef['render'] }> = ({ spb, dur, start, render }) => {
  const t = useCurrentFrame() / FPS;
  return <>{render({ t, B: (n: number) => n * spb, dur, T: start + t })}</>;
};

/** Film-camera motion blur: `samples` sub-frame renders across a 180° shutter, averaged. */
export const Blur: React.FC<{ children: React.ReactNode; samples?: number; shutter?: number }> = ({ children, samples = SAMPLES, shutter = 180 }) => {
  const f = useCurrentFrame();
  const frac = shutter / 360;
  if (f < 1 || samples < 2) return <>{children}</>;
  return (
    <AbsoluteFill style={{ isolation: 'isolate' }}>
      {Array.from({ length: samples }, (_, i) => (
        <AbsoluteFill key={i} style={{ mixBlendMode: 'plus-lighter', filter: `opacity(${1 / samples})` }}>
          <Freeze frame={f - frac / 2 + (frac * (i + 0.5)) / samples}>{children}</Freeze>
        </AbsoluteFill>
      ))}
    </AbsoluteFill>
  );
};

/** Animated film grain (SVG turbulence, new seed each frame) — the cheapest "expensive" finish. */
export const Grain: React.FC<{ amount?: number }> = ({ amount = 0.5 }) => {
  const f = useCurrentFrame();
  const id = useId().replace(/:/g, '');
  if (amount <= 0) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', mixBlendMode: 'overlay', opacity: amount }}>
      <svg width={W} height={H}>
        <filter id={`g${id}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={f % 97} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width={W} height={H} filter={`url(#g${id})`} />
      </svg>
    </AbsoluteFill>
  );
};
export const Vignette: React.FC<{ amount?: number }> = ({ amount = 0.5 }) =>
  amount > 0 ? <AbsoluteFill style={{ pointerEvents: 'none', background: `radial-gradient(ellipse 75% 60% at 50% 50%, transparent 55%, rgba(0,0,0,${0.75 * amount}) 100%)` }} /> : null;

export const Film: React.FC<{ film: FilmDef; bg?: string; font?: string }> = ({ film, bg = '#111', font }) => {
  const spb = spbOf(film);
  const total = framesOf(film);
  const last = endBeat(film);
  const B = (n: number) => n * spb;
  const mv = film.musicVol ?? 0.8;
  return (
    <AbsoluteFill style={{ background: bg, fontFamily: font, overflow: 'hidden' }}>
      {film.shots.map((s, i) => {
        const from = Math.round(s.from * spb * FPS);
        const to = s.to === last ? total : Math.round(s.to * spb * FPS);
        const body = <ShotBody spb={spb} dur={(to - from) / FPS} start={from / FPS} render={s.render} />;
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} name={s.name}>
            {s.mb && MB_ON ? <Blur>{body}</Blur> : body}
          </Sequence>
        );
      })}
      <Vignette amount={film.vignette ?? 0} />
      <Grain amount={film.grain ?? 0} />
      <Audio src={src(film.music)} volume={(f) => interpolate(f, [0, 2, total - 18, total - 1], [mv, mv, mv, 0], clamp)} />
      {film.voice ? (
        <Sequence from={Math.round(film.voice.at * FPS)} name="voice">
          <Audio src={src(film.voice.file)} volume={film.voice.vol ?? 1} />
        </Sequence>
      ) : null}
      {film.shots.flatMap((s, i) =>
        (s.sfx?.(B) ?? []).map(([at, name, vol], k) => (
          <Sequence key={`c${i}-${k}`} from={Math.max(0, Math.round((s.from * spb + at) * FPS))} durationInFrames={Math.round(2.5 * FPS)} name={`sfx ${name}`}>
            <Audio src={src(`sfx/${name}.wav`)} volume={vol ?? 0.4} />
          </Sequence>
        )),
      )}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ camera with depth
export type CamKey = { t: number; x?: number; y?: number; s?: number; rx?: number; ry?: number; rz?: number; ease?: (x: number) => number };
type CamV = { x: number; y: number; s: number; rx: number; ry: number; rz: number };
const NEUTRAL: CamV = { x: 0, y: 0, s: 1, rx: 0, ry: 0, rz: 0 };
export const camAt = (t: number, ks: CamKey[]): CamV => {
  const v = { ...NEUTRAL };
  const sorted = [...ks].sort((a, b) => a.t - b.t);
  (Object.keys(NEUTRAL) as (keyof CamV)[]).forEach((p) => {
    let cur = NEUTRAL[p];
    const pk = sorted.map((k) => {
      cur = (k[p] as number | undefined) ?? cur;
      return [k.t, cur, k.ease] as [number, number, ((x: number) => number)?];
    });
    v[p] = keys(t, pk);
  });
  return v;
};
const CamCtx = createContext<CamV>(NEUTRAL);
export const Cam: React.FC<{ t: number; keys?: CamKey[]; drift?: number; children: React.ReactNode; perspective?: number; shake?: number }> = ({ t, keys: ks = [{ t: 0 }], drift = 1, children, perspective = 2400, shake = 0 }) => {
  const c = camAt(t, ks);
  const f = Math.round(t * FPS);
  const sx = shake ? (random(`sx${f}`) - 0.5) * 2 * shake : 0;
  const sy = shake ? (random(`sy${f}`) - 0.5) * 2 * shake : 0;
  const d = { x: c.x + Math.sin(t * 0.8) * 12 * drift + sx, y: c.y + Math.cos(t * 0.62) * 14 * drift + sy, s: c.s * (1 + 0.012 * drift * Math.sin(t * 0.5)), rx: c.rx, ry: c.ry, rz: c.rz + 0.2 * drift * Math.sin(t * 0.55) + sx * 0.02 };
  return (
    <CamCtx.Provider value={d}>
      <AbsoluteFill style={{ perspective, overflow: 'hidden' }}>{children}</AbsoluteFill>
    </CamCtx.Provider>
  );
};
export const Layer: React.FC<{ depth?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ depth = 1, children, style }) => {
  const c = useContext(CamCtx);
  const s = 1 + (c.s - 1) * depth;
  return (
    <AbsoluteFill style={{ transform: `translate(${c.x * depth}px, ${c.y * depth}px) scale(${s}) rotateX(${c.rx * depth}deg) rotateY(${c.ry * depth}deg) rotateZ(${c.rz * depth}deg)`, transformOrigin: '50% 50%', ...style }}>
      {children}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ transitions
export type TIn = 'cut' | 'fade' | 'rise' | 'whip-l' | 'whip-r' | 'whip-u' | 'whip-d' | 'zoom' | 'push' | 'spin';
export type TOut = 'cut' | 'fade' | 'dive' | 'whip-l' | 'whip-r' | 'whip-u' | 'whip-d' | 'sink' | 'pull' | 'spin';

export const DirBlur: React.FC<{ x: number; y?: number; children: React.ReactNode }> = ({ x, y = 0, children }) => {
  const id = useId().replace(/:/g, '');
  if (x < 0.3 && y < 0.3) return <>{children}</>;
  return (
    <AbsoluteFill>
      <svg width={0} height={0} style={{ position: 'absolute' }}>
        <filter id={`db${id}`} x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation={`${x} ${y}`} />
        </filter>
      </svg>
      <AbsoluteFill style={{ filter: `url(#db${id})` }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Shot: React.FC<{ t: number; dur: number; tin?: TIn; tout?: TOut; din?: number; dout?: number; children: React.ReactNode; bg?: string }> = ({ t, dur, tin = 'cut', tout = 'cut', din = 0.4, dout = 0.4, children, bg }) => {
  const a = tin === 'cut' ? 1 : lerp(t, 0, din, 0, 1, tin === 'fade' ? LIN : EIO);
  const b = tout === 'cut' ? 0 : lerp(t, dur - dout, dur, 0, 1, tout === 'fade' ? LIN : EIO);
  let tx = 0, ty = 0, sc = 1, op = 1, bx = 0, by = 0, bl = 0, rz = 0;
  const whip = (p: number) => Math.sin(Math.PI * p) * 70 + p * 20;
  if (tin === 'fade') op *= a;
  if (tin === 'rise') { ty += (1 - a) * 300; op *= Math.min(1, a * 2.5); bl += (1 - a) * 18; }
  if (tin === 'whip-l') { tx -= (1 - a) * W; bx += whip(1 - a); }
  if (tin === 'whip-r') { tx += (1 - a) * W; bx += whip(1 - a); }
  if (tin === 'whip-u') { ty += (1 - a) * H; by += whip(1 - a); }
  if (tin === 'whip-d') { ty -= (1 - a) * H; by += whip(1 - a); }
  if (tin === 'zoom') { sc *= mix(0.6, 1, a); op *= Math.min(1, a * 2); bl += (1 - a) * 26; }
  if (tin === 'push') { sc *= mix(1.6, 1, a); op *= Math.min(1, a * 2.2); bl += (1 - a) * 22; }
  if (tin === 'spin') { rz += (1 - a) * -90; sc *= mix(1.8, 1, a); bl += (1 - a) * 24; }
  if (tout === 'fade') op *= 1 - b;
  if (tout === 'dive') { sc *= mix(1, 3.4, b); op *= 1 - lerp(b, 0.55, 1, 0, 1, LIN); bl += b * 30; }
  if (tout === 'pull') { sc *= mix(1, 0.6, b); op *= 1 - lerp(b, 0.4, 1, 0, 1, LIN); bl += b * 18; }
  if (tout === 'sink') { ty -= b * 260; op *= 1 - b; bl += b * 16; }
  if (tout === 'whip-l') { tx -= b * W; bx += whip(b); }
  if (tout === 'whip-r') { tx += b * W; bx += whip(b); }
  if (tout === 'whip-u') { ty -= b * H; by += whip(b); }
  if (tout === 'whip-d') { ty += b * H; by += whip(b); }
  if (tout === 'spin') { rz += b * 90; sc *= mix(1, 1.8, b); bl += b * 24; }
  return (
    <AbsoluteFill style={{ opacity: op, transform: `translate(${tx}px, ${ty}px) scale(${sc}) rotate(${rz}deg)`, filter: bl > 0.3 ? `blur(${bl}px)` : undefined, background: bg, overflow: 'hidden' }}>
      <DirBlur x={bx} y={by}>{children}</DirBlur>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ element motion
type RiseP = { t: number; at: number; children: React.ReactNode; y?: number; x?: number; s?: number; r?: number; blur?: number; dur?: number; ease?: (x: number) => number; out?: number; outDur?: number; origin?: string; style?: React.CSSProperties; spring?: 'soft' | 'snap' | 'bouncy' | 'slam' };
export const Rise: React.FC<RiseP> = ({ t, at, children, y = 70, x = 0, s = 0.94, r = 0, blur = 14, dur = 0.7, ease = EXPO, out, outDur = 0.35, origin = '50% 50%', style, spring: sp }) => {
  if (t < at) return null;
  const p = sp ? spr(t, at, sp) : lerp(t, at, at + dur, 0, 1, ease);
  const q = out === undefined ? 0 : lerp(t, out, out + outDur, 0, 1, INQ);
  if (q >= 1) return null;
  const pc = Math.min(1, p);
  return (
    <div style={{ opacity: Math.min(1, pc * 1.8) * (1 - q), transform: `translate(${(1 - p) * x}px, ${(1 - p) * y - q * 40}px) scale(${mix(s, 1, p) - q * 0.04}) rotate(${(1 - p) * r}deg)`, transformOrigin: origin, filter: pc < 0.99 || q ? `blur(${(1 - pc) * blur + q * 12}px)` : undefined, ...style }}>
      {children}
    </div>
  );
};
export const Stagger: React.FC<Omit<RiseP, 'children'> & { step?: number; children: React.ReactNode; gap?: number; dir?: 'row' | 'column'; wrapStyle?: React.CSSProperties }> = ({ children, step = 0.09, at, gap = 0, dir = 'column', wrapStyle, ...p }) => (
  <div style={{ display: 'flex', flexDirection: dir, gap, ...wrapStyle }}>
    {React.Children.toArray(children).map((c, i) => (
      <Rise key={i} {...p} at={at + i * step}>{c}</Rise>
    ))}
  </div>
);
export const Pop: React.FC<{ t: number; at: number; children: React.ReactNode; out?: number; from?: number; style?: React.CSSProperties; origin?: string }> = ({ t, at, children, out, from = 0.4, style, origin = '50% 50%' }) => {
  if (t < at) return null;
  const p = spr(t, at, 'bouncy');
  const q = out === undefined ? 0 : lerp(t, out, out + 0.25, 0, 1, INQ);
  if (q >= 1) return null;
  return <div style={{ opacity: Math.min(1, p * 2) * (1 - q), transform: `scale(${mix(from, 1, p) - q * 0.1})`, transformOrigin: origin, filter: p < 0.9 || q ? `blur(${Math.max(0, 1 - p) * 8 + q * 10}px)` : undefined, ...style }}>{children}</div>;
};
export const Count: React.FC<{ t: number; at: number; dur?: number; from?: number; to: number; fmt?: (n: number) => string; style?: React.CSSProperties; ease?: (x: number) => number }> = ({ t, at, dur = 1.2, from = 0, to, fmt = (n) => String(Math.round(n)), style, ease = OUTQ }) => (
  <span style={{ fontVariantNumeric: 'tabular-nums', ...style }}>{fmt(lerp(t, at, at + dur, from, to, ease))}</span>
);
export const Typed: React.FC<{ t: number; at: number; text: string; cps?: number; caret?: boolean; style?: React.CSSProperties }> = ({ t, at, text, cps = 28, caret = true, style }) => {
  const n = Math.max(0, Math.min(text.length, Math.floor((t - at) * cps)));
  const done = n >= text.length;
  return (
    <span style={{ whiteSpace: 'pre-wrap', ...style }}>
      {text.slice(0, n)}
      {caret && t >= at && (!done || Math.floor(t * 2.2) % 2 === 0) ? <span style={{ display: 'inline-block', width: '0.08em', height: '1em', background: 'currentColor', marginLeft: '0.04em', verticalAlign: '-0.12em' }} /> : null}
    </span>
  );
};
export const Draw: React.FC<{ d: string; p: number; stroke: string; width?: number; style?: React.CSSProperties; cap?: 'round' | 'butt'; fill?: string }> = ({ d, p, stroke, width = 4, style, cap = 'round', fill = 'none' }) => (
  <path d={d} pathLength={1} fill={fill} stroke={stroke} strokeWidth={width} strokeLinecap={cap} strokeLinejoin="round" strokeDasharray="1 1" strokeDashoffset={1 - Math.max(0, Math.min(1, p))} style={style} />
);

/** A word whose letters arrive one by one from below inside a mask (the classic editorial reveal). */
export const MaskWords: React.FC<{ t: number; at: number; text: string; step?: number; dur?: number; style?: React.CSSProperties; out?: number; by?: 'char' | 'word' }> = ({ t, at, text, step = 0.035, dur = 0.6, style, out, by = 'char' }) => {
  const parts = by === 'char' ? text.split('') : text.split(' ');
  return (
    <span style={{ display: 'inline-flex', flexWrap: 'wrap', ...style }}>
      {parts.map((ch, i) => {
        const p = lerp(t, at + i * step, at + i * step + dur, 0, 1, EXPO);
        const q = out === undefined ? 0 : lerp(t, out + i * step * 0.6, out + i * step * 0.6 + 0.4, 0, 1, INQ);
        return (
          <span key={i} style={{ display: 'inline-block', overflow: 'hidden', paddingBottom: '0.08em', marginBottom: '-0.08em' }}>
            <span style={{ display: 'inline-block', transform: `translateY(${(1 - p) * 110 - q * 110}%)`, whiteSpace: 'pre' }}>{ch === ' ' ? ' ' : ch}{by === 'word' && i < parts.length - 1 ? ' ' : ''}</span>
          </span>
        );
      })}
    </span>
  );
};

// ------------------------------------------------------------------ the cursor
export type CurKey = { t: number; x: number; y: number; click?: boolean; arc?: number };
export const curAt = (path: CurKey[], tt: number) => {
  if (tt <= path[0].t) return { x: path[0].x, y: path[0].y };
  for (let i = 0; i < path.length - 1; i++) {
    const a = path[i], b = path[i + 1];
    if (tt <= b.t) {
      const p = EIO((tt - a.t) / (b.t - a.t));
      const dx = b.x - a.x, dy = b.y - a.y;
      const len = Math.hypot(dx, dy) || 1;
      const arc = (b.arc ?? 0.12) * len * Math.sin(Math.PI * p);
      return { x: a.x + dx * p - (dy / len) * arc, y: a.y + dy * p + (dx / len) * arc };
    }
  }
  const l = path[path.length - 1];
  return { x: l.x, y: l.y };
};
export const Cursor: React.FC<{ t: number; path: CurKey[]; size?: number; color?: string; edge?: string }> = ({ t, path, size = 64, color = '#ffffff', edge = '#222' }) => {
  if (t < path[0].t - 0.3) return null;
  const o = lerp(t, path[0].t - 0.3, path[0].t);
  const p = curAt(path, t);
  const v = curAt(path, t - 1 / FPS);
  const lean = Math.max(-16, Math.min(16, (p.x - v.x) * FPS * 0.012));
  const clicks = path.filter((k) => k.click);
  const press = clicks.reduce((m, k) => (t >= k.t && t < k.t + 0.35 ? Math.max(m, 1 - (t - k.t) / 0.35) : m), 0);
  const sq = 1 - 0.18 * press;
  const sh = 'M0 0 L0 31 L8.6 23.2 L14.2 35.6 L19.6 33.2 L14 21 L25 21 Z';
  return (
    <div style={{ position: 'absolute', left: 0, top: 0, width: W, height: H, pointerEvents: 'none', opacity: o }}>
      {clicks.map((k, i) => {
        const r = lerp(t, k.t, k.t + 0.55, 0, 1, OUTQ);
        return t >= k.t && t < k.t + 0.6 ? <div key={i} style={{ position: 'absolute', left: k.x - 60 * r, top: k.y - 60 * r, width: 120 * r, height: 120 * r, borderRadius: '50%', border: `${5 * (1 - r) + 1}px solid ${edge}`, opacity: 1 - r }} /> : null;
      })}
      <div style={{ position: 'absolute', left: p.x, top: p.y, transform: `rotate(${-8 + lean}deg) scale(${sq})`, transformOrigin: '2px 2px', filter: 'drop-shadow(0 14px 14px rgba(0,0,0,0.3))' }}>
        <svg width={size} height={size * 1.45} viewBox="-2 -2 32 44" style={{ overflow: 'visible' }}>
          <path d={sh} fill={color} stroke={edge} strokeWidth={1.8} strokeLinejoin="round" />
        </svg>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------ media + finishing
/** A full-frame photo with a Ken Burns move: scale s0→s1 and pan (x0,y0)→(x1,y1) px over [a,b]. */
export const Photo: React.FC<{ name: string; t: number; a?: number; b?: number; s0?: number; s1?: number; x0?: number; x1?: number; y0?: number; y1?: number; ease?: (x: number) => number; filter?: string; style?: React.CSSProperties; origin?: string }> = ({ name, t, a = 0, b = 6, s0 = 1.08, s1 = 1.2, x0 = 0, x1 = 0, y0 = 0, y1 = 0, ease = LIN, filter, style, origin = '50% 50%' }) => {
  const p = lerp(t, a, b, 0, 1, ease);
  return (
    <AbsoluteFill style={{ overflow: 'hidden', ...style }}>
      <Img src={src(`img/${name}.jpg`)} style={{ width: W, height: H, objectFit: 'cover', transform: `translate(${mix(x0, x1, p)}px, ${mix(y0, y1, p)}px) scale(${mix(s0, s1, p)})`, transformOrigin: origin, filter }} />
    </AbsoluteFill>
  );
};
export const Flash: React.FC<{ t: number; at: number; color?: string; dur?: number; peak?: number }> = ({ t, at, color = '#fff', dur = 0.25, peak = 1 }) => {
  const o = t < at ? 0 : Math.max(0, 1 - (t - at) / dur) ** 2 * peak;
  return o > 0 ? <AbsoluteFill style={{ background: color, opacity: o, pointerEvents: 'none' }} /> : null;
};
/** Decaying camera shake amount for impacts at the given times. */
export const shakeAt = (t: number, hits: number[], amp = 28, decay = 0.35) =>
  hits.reduce((m, h) => (t >= h && t < h + decay ? Math.max(m, amp * (1 - (t - h) / decay) ** 2) : m), 0);
/** RGB split: three tinted copies offset horizontally. */
export const RGBSplit: React.FC<{ amount: number; children: React.ReactNode }> = ({ amount, children }) => {
  if (amount < 0.5) return <>{children}</>;
  return (
    <AbsoluteFill style={{ isolation: 'isolate', background: '#000' }}>
      {[['#f00', -amount], ['#0f0', 0], ['#00f', amount]].map(([c, dx], i) => (
        <AbsoluteFill key={i} style={{ mixBlendMode: 'screen', transform: `translateX(${dx}px)` }}>
          <AbsoluteFill>{children}</AbsoluteFill>
          <AbsoluteFill style={{ background: c as string, mixBlendMode: 'multiply' }} />
        </AbsoluteFill>
      ))}
    </AbsoluteFill>
  );
};
export const Full: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => <AbsoluteFill style={style}>{children}</AbsoluteFill>;
export const Center: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', ...style }}>{children}</AbsoluteFill>
);
