/* Flayel film kit (2026-11-14). The grammar of the RecapHub remake (recaphub-videos/2026-11-14),
 * in Flayel's own look:
 *  - stages: night navy (hooks, problems) with a cool silver glow, the cream grid the real app uses
 *    (product), and the navy end card with the silver bird
 *  - Outfit headlines that blur in word by word; *accent* (Flayel blue), ~grey shimmer~, ^marker^
 *  - Swap: one line blurs out while its replacement blurs in
 *  - Cam: keyframed 3D camera with focus-zoom; Region: any rectangle of a real recording (crop → uncrop)
 *  - Lift: depth of field (a real screen goes soft while one real card rises sharp off it)
 *  - Rec: a real 2x screen recording of flayel.com or the app, with the cursor drawn from the logged clicks
 *  - the small bird badge on screen the whole film, and one shiny-bird sting at the turn
 * Everything that shows the product is a real recording or a real still. */
import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame } from 'remotion';
import { loadFont } from '@remotion/google-fonts/Outfit';
import { loadFont as loadMono } from '@remotion/google-fonts/JetBrainsMono';
import { MacOSCursor } from '@remotion/mac-cursors';
import { TAKES } from './takes';

export const OUTFIT = loadFont('normal', { weights: ['300', '400', '500', '600', '700', '800'], subsets: ['latin'] }).fontFamily;
export const MONO = loadMono('normal', { weights: ['400', '500', '700'], subsets: ['latin'] }).fontFamily;
export const FPS = 30;
export const W = 1920;
export const H = 1080;

export const C = {
  night: '#070B12',
  night2: '#0E1522',
  steel: '#1B2638',
  silver: '#DCE2EC',
  cream: '#F6F3EC',
  cream2: '#ECE5D6',
  paper: '#FFFFFF',
  ink: '#13233B',
  ink2: '#4B5871',
  grey: '#8A93A6',
  line: '#DDD5C5',
  blue: '#1D6FE0',
  blueDeep: '#1557B8',
  blueSoft: '#86B6FF',
  blue50: '#E7F0FD',
  orange: '#E2733A',
  green: '#1F9460',
  green50: '#E2F4EA',
  amber: '#E2A13A',
  red: '#E5484D',
  white: '#FFFFFF'
};

export const EXPO = Easing.bezier(0.16, 1, 0.3, 1);
export const INOUT = Easing.bezier(0.65, 0, 0.35, 1);
export const OUTQ = Easing.bezier(0.25, 1, 0.5, 1);
export const INQ = Easing.bezier(0.5, 0, 0.75, 0);
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

export const lerp = (t: number, a: number, b: number, from = 0, to = 1, ease: (x: number) => number = EXPO) =>
  b <= a ? (t >= b ? to : from) : interpolate(t, [a, b], [from, to], { ...clamp, easing: ease });
export const spr = (t: number, at: number, damping = 16, mass = 0.8, stiffness = 140) =>
  t < at ? 0 : spring({ frame: (t - at) * FPS, fps: FPS, config: { damping, mass, stiffness } });
export const fadeIO = (t: number, a: number, b: number, c: number, d: number) => Math.min(lerp(t, a, b), 1 - lerp(t, c, d));
export const src = (p: string) => staticFile(p);

// ------------------------------------------------------------------ film + shots on a beat grid

export type Tone = 'dark' | 'light' | 'none';
export type ShotCtx = { t: number; B: (n: number) => number; dur: number };
export type ShotDef = { from: number; to: number; render: (c: ShotCtx) => React.ReactNode; name?: string; tone?: Tone };
export type SfxDef = { at: number; src: 'whoosh' | 'whip' | 'mouse-click' | 'switch' | 'ding' | 'page-turn' | 'snip' | 'pop' | 'key' | 'tick'; vol?: number };
export type FilmDef = { bpm: number; music: string; shots: ShotDef[]; sfx?: SfxDef[]; tail?: number };

export const spbOf = (f: FilmDef) => 60 / f.bpm;
export const framesOf = (f: FilmDef) => Math.ceil((Math.max(...f.shots.map((s) => s.to)) * spbOf(f) + (f.tail ?? 0)) * FPS);

const ShotBody: React.FC<{ spb: number; dur: number; render: ShotDef['render']; tone: Tone }> = ({ spb, dur, render, tone }) => {
  const t = useCurrentFrame() / FPS;
  return (
    <>
      {render({ t, B: (n: number) => n * spb, dur })}
      {tone !== 'none' ? <BirdBadge tone={tone} /> : null}
    </>
  );
};

/** A film: shots placed on beats (later shots draw on top), music, effects, and the bird badge per shot tone. */
export const Film: React.FC<{ film: FilmDef }> = ({ film }) => {
  const spb = spbOf(film);
  const total = framesOf(film);
  const last = Math.max(...film.shots.map((x) => x.to));
  return (
    <AbsoluteFill style={{ background: C.night, fontFamily: OUTFIT }}>
      {film.shots.map((s, i) => {
        const from = Math.round(s.from * spb * FPS);
        const to = s.to === last ? total : Math.round(s.to * spb * FPS);
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} name={s.name ?? `shot ${i}`}>
            <ShotBody spb={spb} dur={(to - from) / FPS} render={s.render} tone={s.tone ?? 'light'} />
          </Sequence>
        );
      })}
      <Audio src={src(film.music)} volume={(f) => interpolate(f, [0, 2, total - 20, total - 1], [0.9, 0.9, 0.9, 0], clamp)} />
      {(film.sfx ?? []).map((s, i) => (
        <Sequence key={`sfx${i}`} from={Math.max(0, Math.round(s.at * spb * FPS))} durationInFrames={50} name={`sfx ${s.src}`}>
          <Audio src={src(`sfx/${s.src}.wav`)} volume={s.vol ?? 0.35} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ stages

/** Night navy: hooks and problems. A cool silver-blue glow drifts; a faint grid like the app's. */
export const Night: React.FC<{ t: number; glow?: number }> = ({ t, glow = 1 }) => (
  <AbsoluteFill style={{ background: C.night, overflow: 'hidden' }}>
    <AbsoluteFill style={{ backgroundImage: 'linear-gradient(rgba(140,170,220,0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(140,170,220,0.05) 1px, transparent 1px)', backgroundSize: '64px 64px', opacity: 0.8 }} />
    <div style={{ position: 'absolute', left: -320 + Math.sin(t * 0.33) * 90, top: -520, width: 1700, height: 1500, borderRadius: '50%', background: `radial-gradient(circle, rgba(70,120,210,${0.34 * glow}) 0%, rgba(30,60,120,${0.2 * glow}) 38%, transparent 68%)` }} />
    <div style={{ position: 'absolute', left: 980 + Math.cos(t * 0.27) * 70, top: 320, width: 1500, height: 1300, borderRadius: '50%', background: `radial-gradient(circle, rgba(200,214,236,${0.1 * glow}) 0%, transparent 62%)` }} />
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 50%, transparent 45%, rgba(0,0,0,0.6) 100%)' }} />
  </AbsoluteFill>
);

/** Cream: the product stage, the app's own cream and grid, with warm light. */
export const Cream: React.FC<{ t: number }> = ({ t }) => (
  <AbsoluteFill style={{ background: C.cream, overflow: 'hidden' }}>
    <AbsoluteFill style={{ backgroundImage: 'linear-gradient(rgba(19,35,59,0.045) 1px, transparent 1px), linear-gradient(90deg, rgba(19,35,59,0.045) 1px, transparent 1px)', backgroundSize: '48px 48px' }} />
    <div style={{ position: 'absolute', left: 760 + Math.sin(t * 0.3) * 110, top: -720, width: 1600, height: 1400, borderRadius: '50%', background: 'radial-gradient(circle, rgba(29,111,224,0.10) 0%, transparent 62%)' }} />
    <div style={{ position: 'absolute', left: -620, top: 460 + Math.cos(t * 0.25) * 80, width: 1400, height: 1200, borderRadius: '50%', background: 'radial-gradient(circle, rgba(226,115,58,0.08) 0%, transparent 62%)' }} />
  </AbsoluteFill>
);

/** A quick exposure flash for match cuts. */
export const Flash: React.FC<{ t: number; at: number; color?: string; dur?: number }> = ({ t, at, color = '#fff', dur = 0.35 }) => {
  const o = t < at ? 0 : Math.max(0, 1 - (t - at) / dur) ** 2;
  return o > 0 ? <AbsoluteFill style={{ background: color, opacity: o }} /> : null;
};

// ------------------------------------------------------------------ the bird

/** The small badge, top left, the whole film: the real bird mark + FLAYEL in mono, like the app header. */
export const BirdBadge: React.FC<{ tone: Tone }> = ({ tone }) => (
  <div style={{ position: 'absolute', left: 64, top: 50, display: 'flex', alignItems: 'center', gap: 16, pointerEvents: 'none' }}>
    <Img src={src('brand/flayel-mark.png')} style={{ width: 56, filter: tone === 'dark' ? 'drop-shadow(0 4px 14px rgba(0,0,0,0.5))' : 'drop-shadow(0 3px 8px rgba(19,35,59,0.18))' }} />
    <div style={{ fontFamily: MONO, fontWeight: 500, fontSize: 21, letterSpacing: '0.42em', color: tone === 'dark' ? C.silver : C.ink }}>FLAYEL</div>
  </div>
);

/**
 * The shiny-bird sting (once per film, at the problem → Flayel turn): the big silver bird sweeps in,
 * a light passes over its wings, then it flies up into the badge. ~1.9 s from `at`.
 */
export const BirdSting: React.FC<{ t: number; at: number; dark?: boolean }> = ({ t, at, dark = true }) => {
  const r = t - at;
  if (r < 0 || r > 2.1) return null;
  const inP = lerp(r, 0, 0.6, 0, 1, EXPO);
  const outP = lerp(r, 1.25, 1.9, 0, 1, INQ);
  const x = interpolate(inP, [0, 1], [-520, 960]) + (68 + 28 - 960) * outP;
  const y = interpolate(inP, [0, 1], [760, 520]) + (78 - 520) * outP;
  const size = 560 * (1 - outP) + 56 * outP;
  const shine = lerp(r, 0.45, 1.15, -40, 140, INOUT);
  const halo = (1 - outP) * Math.min(1, inP * 1.4);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <div style={{ position: 'absolute', left: x - size * 1.1, top: y - size * 1.1, width: size * 2.2, height: size * 2.2, borderRadius: '50%', background: `radial-gradient(circle, ${dark ? 'rgba(160,190,240,0.35)' : 'rgba(29,111,224,0.18)'} 0%, transparent 60%)`, opacity: halo }} />
      <div style={{ position: 'absolute', left: x - size / 2, top: y - size / 2, width: size, height: size, transform: `rotate(${(1 - inP) * -14 + outP * -8}deg)`, opacity: Math.min(1, inP * 2) }}>
        <Img src={src('brand/flayel-mark.png')} style={{ width: size, height: size, objectFit: 'contain', filter: 'drop-shadow(0 30px 60px rgba(0,0,0,0.45))' }} />
        <div style={{ position: 'absolute', inset: 0, WebkitMaskImage: `url(${src('brand/flayel-mark.png')})`, WebkitMaskSize: 'contain', WebkitMaskRepeat: 'no-repeat', WebkitMaskPosition: 'center', background: `linear-gradient(115deg, transparent ${shine - 18}%, rgba(255,255,255,0.95) ${shine}%, transparent ${shine + 18}%)`, mixBlendMode: 'screen' }} />
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ type

type Tok = { w: string; kind: 'plain' | 'accent' | 'grey' | 'hl' | 'light' | 'orange' };
const MARK: Record<string, Tok['kind']> = { '*': 'accent', '~': 'grey', '^': 'hl', _: 'light', '%': 'orange' };
const parse = (line: string): Tok[] => {
  let open: Tok['kind'] | null = null;
  return line.split(' ').filter(Boolean).map((raw) => {
    let w = raw;
    let kind: Tok['kind'] = open ?? 'plain';
    const lead = w.match(/^([“"‘(]*)([*~^_%])/);
    if (!open && lead && MARK[lead[2]]) {
      kind = MARK[lead[2]];
      w = lead[1] + w.slice(lead[0].length);
      open = kind;
    }
    const m = w.match(/^(.*?)([*~^_%])([.,!?’'”":)]*)$/);
    if (open && m && MARK[m[2]] === open) {
      w = m[1] + m[3];
      open = null;
    }
    return { w, kind };
  });
};

/**
 * A headline that blurs in word by word. Lines split on "\n".
 * Markup: *accent* (blue), %orange%, ~grey~ (shimmering grey, the "bad" word), ^marker^ (blue marker sweep), _light_ (weight 300).
 */
export const Head: React.FC<{
  t: number;
  at: number;
  text: string;
  size: number;
  color?: string;
  accent?: string;
  step?: number;
  align?: 'left' | 'center';
  out?: number;
  hlAt?: number;
  weight?: number;
  lh?: number;
  style?: React.CSSProperties;
}> = ({ t, at, text, size, color = C.white, accent, step = 0.09, align = 'left', out, hlAt, weight = 700, lh = 1.04, style }) => {
  const lines = text.split('\n').map(parse);
  const dark = color === C.white || color === C.silver;
  const acc = accent ?? (dark ? C.blueSoft : C.blue);
  let k = 0;
  const q = out === undefined ? 0 : lerp(t, out, out + 0.32, 0, 1, INOUT);
  if (q >= 1) return null;
  return (
    <div style={{ fontFamily: OUTFIT, fontWeight: weight, fontSize: size, lineHeight: lh, letterSpacing: '-0.035em', color, textAlign: align, opacity: 1 - q, filter: q ? `blur(${q * 18}px)` : undefined, ...style }}>
      {lines.map((ln, li) => (
        <div key={li} style={{ display: 'flex', justifyContent: align === 'center' ? 'center' : 'flex-start', flexWrap: 'nowrap', gap: '0.24em', whiteSpace: 'nowrap' }}>
          {ln.map((tok) => {
            const i = k++;
            const p = lerp(t, at + i * step, at + i * step + 0.5, 0, 1, EXPO);
            const base: React.CSSProperties = { display: 'inline-block', opacity: p, filter: p < 1 ? `blur(${(1 - p) * 16}px)` : undefined, transform: `translateY(${(1 - p) * 0.28}em)` };
            if (tok.kind === 'accent') return <span key={i} style={{ ...base, color: acc }}>{tok.w}</span>;
            if (tok.kind === 'orange') return <span key={i} style={{ ...base, color: C.orange }}>{tok.w}</span>;
            if (tok.kind === 'light') return <span key={i} style={{ ...base, fontWeight: 300 }}>{tok.w}</span>;
            if (tok.kind === 'grey')
              return (
                <span key={i} style={{ ...base, color: 'transparent', backgroundImage: `linear-gradient(100deg, ${dark ? '#56627A' : '#B3ADA0'} 20%, ${dark ? '#C3CCDB' : '#E4DED2'} 50%, ${dark ? '#56627A' : '#B3ADA0'} 80%)`, backgroundSize: '250% 100%', backgroundPosition: `${(-t * 60) % 250}% 0`, WebkitBackgroundClip: 'text', backgroundClip: 'text', filter: `blur(${(1 - p) * 16 + 1.2}px)` }}>
                  {tok.w}
                </span>
              );
            if (tok.kind === 'hl') {
              const h = hlAt === undefined ? 0 : lerp(t, hlAt, hlAt + 0.45, 0, 1, EXPO);
              return (
                <span key={i} style={{ ...base, backgroundImage: `linear-gradient(${C.blue}, ${C.blue})`, backgroundRepeat: 'no-repeat', backgroundSize: `${h * 100}% 92%`, backgroundPosition: '0 60%', padding: '0 0.08em', margin: '0 -0.08em', color: h > 0.5 ? C.white : color }}>
                  {tok.w}
                </span>
              );
            }
            return <span key={i} style={base}>{tok.w}</span>;
          })}
        </div>
      ))}
    </div>
  );
};

/** One headline blurs away as the next blurs in. */
export const Swap: React.FC<{ t: number; at: number; swapAt: number; from: string; to: string; size: number; color?: string; accent?: string; align?: 'left' | 'center'; out?: number; hlAt?: number; style?: React.CSSProperties }> = ({ t, at, swapAt, from, to, size, color, accent, align, out, hlAt, style }) => (
  <div style={{ position: 'relative', ...style }}>
    <div style={{ position: 'absolute', left: 0, top: 0, width: '100%' }}>
      <Head t={t} at={at} text={from} size={size} color={color} accent={accent} align={align} out={swapAt} />
    </div>
    <div style={{ position: 'absolute', left: 0, top: 0, width: '100%' }}>
      <Head t={t} at={swapAt + 0.08} step={0.06} text={to} size={size} color={color} accent={accent} align={align} out={out} hlAt={hlAt} />
    </div>
  </div>
);

/** Typed text with a caret (UI-like text). */
export const Typed: React.FC<{ t: number; at: number; text: string; cps?: number; caret?: boolean; style?: React.CSSProperties }> = ({ t, at, text, cps = 30, caret = true, style }) => {
  const n = Math.max(0, Math.min(text.length, Math.floor((t - at) * cps)));
  return (
    <span style={{ whiteSpace: 'pre-wrap', ...style }}>
      {text.slice(0, n)}
      {caret && t >= at && n < text.length + 8 ? <span style={{ opacity: Math.floor(t * 2.4) % 2 ? 0 : 1, borderRight: '0.06em solid currentColor', marginLeft: '0.03em' }} /> : null}
    </span>
  );
};

/** A small mono eyebrow label. */
export const Eyebrow: React.FC<{ children: React.ReactNode; color?: string; size?: number; style?: React.CSSProperties }> = ({ children, color = C.grey, size = 1, style }) => (
  <div style={{ fontFamily: MONO, fontWeight: 500, fontSize: 19 * size, letterSpacing: '0.2em', textTransform: 'uppercase', color, ...style }}>{children}</div>
);

// ------------------------------------------------------------------ camera

export type CamKey = { t: number; x?: number; y?: number; s?: number; rx?: number; ry?: number; rz?: number; ease?: 'expo' | 'inout' | 'in' | 'linear' };
const easeOf = (e?: CamKey['ease']) => (e === 'inout' ? INOUT : e === 'in' ? INQ : e === 'linear' ? (x: number) => x : EXPO);

export const camAt = (t: number, keys: CamKey[]) => {
  const v = { x: 0, y: 0, s: 1, rx: 0, ry: 0, rz: 0 };
  const props: (keyof typeof v)[] = ['x', 'y', 's', 'rx', 'ry', 'rz'];
  const t0 = Math.min(...keys.map((k) => k.t));
  for (const p of props) {
    let ks = keys.filter((k) => k[p] !== undefined);
    if (!ks.length) continue;
    if (ks[0].t > t0) ks = [{ t: t0, [p]: v[p] } as CamKey, ...ks];
    if (t <= ks[0].t) v[p] = ks[0][p] as number;
    else if (t >= ks[ks.length - 1].t) v[p] = ks[ks.length - 1][p] as number;
    else
      for (let i = 0; i < ks.length - 1; i++)
        if (t >= ks[i].t && t <= ks[i + 1].t) {
          const e = easeOf(ks[i + 1].ease);
          v[p] = interpolate(t, [ks[i].t, ks[i + 1].t], [ks[i][p] as number, ks[i + 1][p] as number], { ...clamp, easing: e });
        }
  }
  return v;
};

/** Camera values that put screen point (px, py) at the centre, zoomed by s. */
export const focus = (px: number, py: number, s: number) => ({ x: -(px - W / 2) * s, y: -(py - H / 2) * s, s });

export const Cam: React.FC<{ t: number; keys: CamKey[]; children: React.ReactNode; blur?: number; perspective?: number }> = ({ t, keys, children, blur = 0, perspective = 2400 }) => {
  const c = camAt(t, keys);
  return (
    <AbsoluteFill style={{ perspective, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translate(${c.x}px, ${c.y}px) scale(${c.s}) rotateX(${c.rx}deg) rotateY(${c.ry}deg) rotateZ(${c.rz}deg)`, transformOrigin: '50% 50%', filter: blur > 0.05 ? `blur(${blur}px)` : undefined }}>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ real media

export const Media: React.FC<{ file: string; w: number; h: number; fit?: 'cover' | 'contain' | 'fill'; pos?: string; from?: number; rate?: number; style?: React.CSSProperties }> = ({ file, w, h, fit = 'cover', pos = '50% 50%', from = 0, rate = 1, style }) => {
  const st: React.CSSProperties = { width: w, height: h, objectFit: fit, objectPosition: pos, display: 'block', ...style };
  return /\.(mp4|webm|mov)$/i.test(file) ? <OffthreadVideo src={src(file)} muted trimBefore={Math.round(from * FPS)} playbackRate={rate} style={st} /> : <Img src={src(file)} style={st} />;
};

export type Rect = [number, number, number, number];
export const mixRect = (a: Rect, b: Rect, p: number): Rect => a.map((v, i) => v + (b[i] - v) * p) as Rect;

/** A rectangle `rect` of a source (sw x sh px) shown in screen box `box`; animate with toRect/toBox and p. */
export const Region: React.FC<{ file: string; sw: number; sh: number; rect: Rect; box: Rect; toRect?: Rect; toBox?: Rect; p?: number; from?: number; rate?: number; radius?: number; shadow?: string; filter?: string; style?: React.CSSProperties; children?: React.ReactNode }> = ({ file, sw, sh, rect, box, toRect, toBox, p = 0, from, rate, radius = 0, shadow, filter, style, children }) => {
  const r = toRect ? mixRect(rect, toRect, p) : rect;
  const b = toBox ? mixRect(box, toBox, p) : box;
  const kx = b[2] / r[2];
  const ky = b[3] / r[3];
  return (
    <div style={{ position: 'absolute', left: b[0], top: b[1], width: b[2], height: b[3], overflow: 'hidden', borderRadius: radius, boxShadow: shadow, ...style }}>
      <div style={{ position: 'absolute', left: -r[0] * kx, top: -r[1] * ky, width: sw * kx, height: sh * ky, filter }}>
        <Media file={file} w={sw * kx} h={sh * ky} fit="fill" from={from} rate={rate} />
      </div>
      {children}
    </div>
  );
};

export const SHADOW = '0 2px 6px rgba(19,35,59,0.06), 0 30px 80px rgba(19,35,59,0.18)';
export const SHADOW_DEEP = '0 4px 10px rgba(0,0,0,0.25), 0 50px 120px rgba(0,0,0,0.45)';

/** Depth of field: the whole still in `box`, soft and dim, while `el` (page px) lifts off it, sharp. Stills are 2x captures. */
export const Lift: React.FC<{ file: string; box: Rect; el: Rect; p: number; scale?: number; dx?: number; dy?: number; blur?: number; dim?: number; radius?: number; sw?: number; sh?: number }> = ({ file, box, el, p, scale = 1.25, dx = 0, dy = 0, blur = 6, dim = 0.12, radius = 16, sw = 2880, sh = 1800 }) => {
  const k = box[2] / (sw / 2);
  const eb: Rect = [box[0] + el[0] * k, box[1] + el[1] * k, el[2] * k, el[3] * k];
  const cx = eb[0] + eb[2] / 2;
  const cy = eb[1] + eb[3] / 2;
  const s = 1 + (scale - 1) * p;
  const elPx: Rect = [el[0] * 2, el[1] * 2, el[2] * 2, el[3] * 2];
  return (
    <>
      <Region file={file} sw={sw} sh={sh} rect={[0, 0, sw, sh]} box={box} radius={18} filter={`blur(${blur * p}px) brightness(${1 - dim * p})`} shadow={SHADOW} />
      <div style={{ position: 'absolute', left: 0, top: 0, width: W, height: H, transform: `translate(${dx * p}px, ${dy * p}px)` }}>
        <div style={{ position: 'absolute', left: cx - (eb[2] * s) / 2, top: cy - (eb[3] * s) / 2, width: eb[2] * s, height: eb[3] * s }}>
          <Region file={file} sw={sw} sh={sh} rect={elPx} box={[0, 0, eb[2] * s, eb[3] * s]} radius={radius} shadow={p > 0.02 ? `0 ${6 * p}px ${14 * p}px rgba(19,35,59,${0.08 * p}), 0 ${50 * p}px ${110 * p}px rgba(19,35,59,${0.28 * p})` : undefined} />
        </div>
      </div>
    </>
  );
};

/** A circle that opens from (cx, cy). */
export const Iris: React.FC<{ cx: number; cy: number; r: number; children: React.ReactNode }> = ({ cx, cy, r, children }) => (
  <AbsoluteFill style={{ clipPath: `circle(${Math.max(0, r)}px at ${cx}px ${cy}px)` }}>{children}</AbsoluteFill>
);

/** A framed card in 3D. */
export const Card: React.FC<{ x: number; y: number; w: number; h: number; rx?: number; ry?: number; rz?: number; s?: number; radius?: number; shadow?: string; children: React.ReactNode; style?: React.CSSProperties }> = ({ x, y, w, h, rx = 0, ry = 0, rz = 0, s = 1, radius = 18, shadow = SHADOW_DEEP, children, style }) => (
  <div style={{ position: 'absolute', left: x, top: y, width: w, height: h, perspective: 2000 }}>
    <div style={{ width: w, height: h, borderRadius: radius, overflow: 'hidden', boxShadow: shadow, transform: `scale(${s}) rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg)`, transformOrigin: '50% 50%', ...style }}>{children}</div>
  </div>
);

// ------------------------------------------------------------------ real recordings (Rec) + the cursor

type Ev = { t: number; type: 'move' | 'click' | 'mark' | 'type'; x?: number; y?: number; label?: string; text?: string };

/** Cursor position (page px) at take time tt, from the logged moves (each glides in ~0.3 s, with a slight arc). */
const cursorAt = (tt: number, evs: Ev[]) => {
  const moves = evs.filter((e) => e.type === 'move' || e.type === 'click');
  if (!moves.length) return null;
  let prev = { x: moves[0].x! + 160, y: moves[0].y! + 120 };
  for (const e of moves) {
    if (e.type !== 'move') {
      prev = { x: e.x!, y: e.y! };
      continue;
    }
    const k = (tt - e.t) / 0.32;
    if (k < 0) return prev;
    if (k < 1) {
      const kk = INOUT(k);
      const arc = Math.sin(Math.PI * kk) * Math.min(40, Math.hypot(e.x! - prev.x, e.y! - prev.y) * 0.08);
      return { x: prev.x + (e.x! - prev.x) * kk, y: prev.y + (e.y! - prev.y) * kk - arc };
    }
    prev = { x: e.x!, y: e.y! };
  }
  return prev;
};

/**
 * A real recording (motion/public/rec/<take>.mp4, a 2x screencast of a 1440 x 900 page) cropped to `rect`
 * (page px) and shown in `box`; crop → uncrop with toRect/toBox/p. The take plays from `from` (take seconds)
 * at `rate` from the start of the shot. After the take ends, its last frame holds. The cursor is drawn
 * from the take's logged moves and clicks.
 */
export const Rec: React.FC<{
  take: string;
  t: number;
  rect?: Rect;
  box: Rect;
  toRect?: Rect;
  toBox?: Rect;
  p?: number;
  from?: number;
  rate?: number;
  radius?: number;
  shadow?: string;
  filter?: string;
  cursor?: boolean;
  cursorScale?: number;
  style?: React.CSSProperties;
  children?: React.ReactNode;
}> = ({ take, t, rect = [0, 0, 1440, 900], box, toRect, toBox, p = 0, from = 0, rate = 1, radius = 16, shadow = SHADOW, filter, cursor = true, cursorScale, style, children }) => {
  const meta = TAKES[take];
  const tt = from + t * rate;
  const ended = tt >= meta.seconds - 0.05;
  const r = toRect ? mixRect(rect, toRect, p) : rect;
  const b = toBox ? mixRect(box, toBox, p) : box;
  const k = b[2] / r[2];
  const scaled: Rect = [r[0] * 2, r[1] * 2, r[2] * 2, r[3] * 2];
  const cur = cursor ? cursorAt(tt, meta.events as Ev[]) : null;
  const clicks = (meta.events as Ev[]).filter((e) => e.type === 'click');
  const squash = clicks.reduce((s, c) => (tt >= c.t - 0.06 && tt < c.t + 0.14 ? Math.min(s, 0.82 + 0.18 * Math.abs((tt - c.t - 0.04) / 0.1)) : s), 1);
  const cs = cursorScale ?? Math.max(1.1, Math.min(2.6, k * 1.3));
  return (
    <div style={{ position: 'absolute', left: b[0], top: b[1], width: b[2], height: b[3], overflow: 'hidden', borderRadius: radius, boxShadow: shadow, background: C.cream, ...style }}>
      <div style={{ position: 'absolute', left: -scaled[0] * (k / 2), top: -scaled[1] * (k / 2), width: 2880 * (k / 2), height: 1800 * (k / 2), filter }}>
        {ended ? (
          <Img src={src(`rec/${take}-end.jpg`)} style={{ width: '100%', height: '100%', display: 'block' }} />
        ) : (
          <OffthreadVideo src={src(`rec/${take}.mp4`)} muted trimBefore={Math.round(from * FPS)} playbackRate={rate} style={{ width: '100%', height: '100%', display: 'block' }} />
        )}
      </div>
      {cur
        ? (() => {
            const x = (cur.x - r[0]) * k;
            const y = (cur.y - r[1]) * k;
            return (
              <>
                {clicks.map((c, i) => {
                  const q = (tt - c.t) / 0.55;
                  if (q < 0 || q >= 1) return null;
                  const e = EXPO(q);
                  const rr = (18 + 60 * e) * (cs / 2);
                  const cx = (c.x! - r[0]) * k;
                  const cy = (c.y! - r[1]) * k;
                  return <div key={i} style={{ position: 'absolute', left: cx - rr, top: cy - rr, width: rr * 2, height: rr * 2, borderRadius: '50%', border: `${4 * (1 - e) + 1}px solid rgba(29,111,224,0.55)`, background: `rgba(29,111,224,${0.16 * (1 - e)})` }} />;
                })}
                <div style={{ position: 'absolute', left: x, top: y, transform: `scale(${cs * squash})`, transformOrigin: '0 0', filter: 'drop-shadow(0 6px 10px rgba(0,0,0,0.25))' }}>
                  <MacOSCursor cursor="pointer" />
                </div>
              </>
            );
          })()
        : null}
      {children}
    </div>
  );
};

/** A still (motion/public/shots/<name>.png, 2x of a 1440 x 900 page) cropped to rect (page px) in box. */
export const Shot: React.FC<{ name: string; rect?: Rect; box: Rect; toRect?: Rect; toBox?: Rect; p?: number; radius?: number; shadow?: string; filter?: string; style?: React.CSSProperties; ext?: string }> = ({ name, rect = [0, 0, 1440, 900], box, toRect, toBox, p, radius = 16, shadow = SHADOW, filter, style, ext = 'png' }) => {
  const s2 = (q: Rect): Rect => [q[0] * 2, q[1] * 2, q[2] * 2, q[3] * 2];
  return <Region file={`shots/${name}.${ext}`} sw={2880} sh={1800} rect={s2(rect)} toRect={toRect ? s2(toRect) : undefined} box={box} toBox={toBox} p={p} radius={radius} shadow={shadow} filter={filter} style={style} />;
};

// ------------------------------------------------------------------ pills and badges

export const Pill: React.FC<{ children: React.ReactNode; size?: number; bg?: string; color?: string; style?: React.CSSProperties }> = ({ children, size = 1, bg = 'rgba(255,255,255,0.92)', color = C.ink, style }) => (
  <div style={{ display: 'inline-flex', alignItems: 'center', gap: 14 * size, background: bg, color, borderRadius: 999, padding: `${16 * size}px ${34 * size}px`, fontFamily: OUTFIT, fontWeight: 600, fontSize: 46 * size, letterSpacing: '-0.01em', boxShadow: '0 10px 40px rgba(19,35,59,0.15)', whiteSpace: 'nowrap', ...style }}>{children}</div>
);

export const Chip: React.FC<{ children: React.ReactNode; tone?: 'blue' | 'grey' | 'green' | 'orange' | 'dark'; size?: number; style?: React.CSSProperties }> = ({ children, tone = 'grey', size = 1, style }) => {
  const tones = { blue: [C.blue50, C.blue], grey: ['#EAE4D7', C.ink2], green: [C.green50, C.green], orange: ['#FBE9DF', C.orange], dark: ['rgba(255,255,255,0.1)', C.silver] };
  const [bg, fg] = tones[tone];
  return <div style={{ display: 'inline-flex', alignItems: 'center', gap: 8 * size, background: bg, color: fg, borderRadius: 999, padding: `${8 * size}px ${18 * size}px`, fontFamily: OUTFIT, fontWeight: 600, fontSize: 26 * size, letterSpacing: '0.02em', whiteSpace: 'nowrap', border: tone === 'dark' ? '1px solid rgba(255,255,255,0.14)' : undefined, ...style }}>{children}</div>;
};

export const Check: React.FC<{ size: number; color?: string }> = ({ size, color = 'currentColor' }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={2.8} strokeLinecap="round" strokeLinejoin="round">
    <path d="M20 6 9 17l-5-5" />
  </svg>
);

/** Pops in (scale + blur) at `at`. */
export const Pop: React.FC<{ t: number; at: number; children: React.ReactNode; out?: number; from?: number; style?: React.CSSProperties }> = ({ t, at, children, out, from = 0.6, style }) => {
  const p = spr(t, at, 13, 0.7, 170);
  const q = out === undefined ? 0 : lerp(t, out, out + 0.25, 0, 1, INOUT);
  if (t < at - 0.01 || q >= 1) return null;
  return <div style={{ opacity: Math.min(1, p * 1.6) * (1 - q), transform: `scale(${from + (1 - from) * p - q * 0.08})`, filter: p < 0.98 || q ? `blur(${(1 - Math.min(1, p)) * 10 + q * 10}px)` : undefined, ...style }}>{children}</div>;
};

/** A count-up number. */
export const Count: React.FC<{ t: number; at: number; dur?: number; from?: number; to: number; style?: React.CSSProperties; suffix?: string }> = ({ t, at, dur = 1.2, from = 0, to, style, suffix = '' }) => (
  <span style={{ fontVariantNumeric: 'tabular-nums', ...style }}>
    {Math.round(lerp(t, at, at + dur, from, to, OUTQ))}
    {suffix}
  </span>
);

// ------------------------------------------------------------------ end card

/** Navy end card: the silver bird, FLAYEL, one line, the CTA and FLAYEL.COM. */
export const EndCard: React.FC<{ t: number; line?: string; cta?: string }> = ({ t, line, cta = 'Start your Project Brain' }) => {
  const p = lerp(t, 0, 0.7, 0, 1, EXPO);
  const q = lerp(t, 0.35, 0.95);
  const r = lerp(t, 0.7, 1.3);
  const shine = lerp(t, 0.3, 1.4, -40, 140, INOUT);
  return (
    <AbsoluteFill>
      <Night t={t} glow={1.3} />
      <AbsoluteFill style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 34, opacity: p, transform: `scale(${0.92 + 0.08 * p})`, filter: `blur(${(1 - p) * 14}px)`, marginTop: -30 }}>
          <div style={{ position: 'relative', width: 230, height: 230 }}>
            <Img src={src('brand/flayel-mark.png')} style={{ width: 230, height: 230, objectFit: 'contain', filter: 'drop-shadow(0 26px 50px rgba(0,0,0,0.5))' }} />
            <div style={{ position: 'absolute', inset: 0, WebkitMaskImage: `url(${src('brand/flayel-mark.png')})`, WebkitMaskSize: 'contain', WebkitMaskRepeat: 'no-repeat', WebkitMaskPosition: 'center', background: `linear-gradient(115deg, transparent ${shine - 18}%, rgba(255,255,255,0.9) ${shine}%, transparent ${shine + 18}%)`, mixBlendMode: 'screen' }} />
          </div>
          <div style={{ fontFamily: MONO, fontWeight: 500, fontSize: 104, letterSpacing: '0.2em', color: '#F1F4F9' }}>FLAYEL</div>
        </div>
        {line ? <div style={{ marginTop: 56, fontFamily: OUTFIT, fontWeight: 500, fontSize: 46, color: '#fff', opacity: q, transform: `translateY(${(1 - q) * 16}px)`, letterSpacing: '-0.015em' }}>{line}</div> : null}
        <div style={{ marginTop: line ? 50 : 90, display: 'flex', alignItems: 'center', gap: 40, opacity: r, transform: `translateY(${(1 - r) * 16}px)` }}>
          <div style={{ background: C.blue, color: '#fff', borderRadius: 16, padding: '20px 40px', fontFamily: OUTFIT, fontWeight: 700, fontSize: 34, boxShadow: '0 16px 40px rgba(29,111,224,0.35)' }}>{cta} →</div>
          <div style={{ fontFamily: MONO, fontWeight: 500, fontSize: 28, letterSpacing: '0.3em', color: C.silver }}>FLAYEL.COM</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
