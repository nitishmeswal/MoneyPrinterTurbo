/* The Flayel layer on top of every beat-film world.
 *
 * Shared modes any world can use (plan block `scene`):
 *   screen  real flayel.com / app footage (rec/*.mp4 or shots/*.png) in a world-styled frame, a crop that pushes in,
 *           the recorded clicks drawn as a synced cursor, and the word-by-word caption pill under it
 *   vox     a Vox-style paper insert: paper ground, a halftone cut-out prop with a sticker edge, typed label tape,
 *           tags taped on one per state with marker arrows, a rubber stamp to finish
 *   broll   a faceless MPT2 (LTX-2.5) shot, full frame, graded to the world, caption pill
 *   sting   the shiny bird (once per film): pops in with a light sweep, then flies into the badge on the next downbeat
 *   fend    the navy flayel.com end card
 * plus <Badge>: the small bird badge, on screen the whole film (hidden while the sting bird flies, and on the end card).
 */
import React from 'react';
import { AbsoluteFill, Freeze, Img, OffthreadVideo, Sequence, staticFile } from 'remotion';
import { BACK, BOUNCE, Ctx, EIO, EXPO, FPS, H, INOUT, Plan, SLAM, W, beatPos, beatTime, clamp01, mix, prog, rnd, sp } from './core';
import { font } from './fonts';
import { fitW, rgba } from './kit';

export const BLUE = '#1D6FE0';
export const NAVY = '#0A1530';
const fl = (p: string) => staticFile(`flayel/${p}`);
type MP = React.FC<{ c: Ctx }>;

// ------------------------------------------------------------------ badge (top-left, whole film)
const BADGE = { x: 48, y: 150, h: 76, bird: 58 };
export const BADGE_BIRD = { x: BADGE.x + 16 + BADGE.bird / 2, y: BADGE.y + BADGE.h / 2 };

const blockAt = (plan: Plan, t: number) => {
  const x = beatPos(plan.beats, t);
  let k = 0;
  for (let i = 0; i < plan.blocks.length; i++) if (plan.blocks[i].a <= x) k = i;
  return k;
};
const blockT0 = (plan: Plan, k: number) => beatTime(plan.beats, plan.blocks[k].a);

export const Badge: React.FC<{ plan: Plan; t: number }> = ({ plan, t }) => {
  const k = blockAt(plan, t);
  const b = plan.blocks[k];
  // during the sting the pill is drawn by the sting itself, UNDER the flying bird (which lands in it)
  if (b.scene === 'sting') return null;
  let op = 1, s = 1;
  const birdOn = true;
  if (b.scene === 'fend') op = 1 - prog(t - blockT0(plan, k), 0, 0.3);
  if (k > 0 && plan.blocks[k - 1].scene === 'sting') {
    const d = t - blockT0(plan, k);
    s = 1 + 0.35 * Math.exp(-d * 6) * Math.cos(d * 22);   // the bird lands: the badge rings
  }
  if (op <= 0) return null;
  return <BadgePill op={op} s={s} birdOn={birdOn} />;
};

const BadgePill: React.FC<{ op: number; s: number; birdOn: boolean }> = ({ op, s, birdOn }) => {
  return (
    <div style={{ position: 'absolute', left: BADGE.x, top: BADGE.y, height: BADGE.h, display: 'flex', alignItems: 'center', gap: 12, padding: '0 26px 0 16px', background: 'rgba(255,255,255,0.96)', borderRadius: BADGE.h / 2, boxShadow: '0 6px 18px rgba(0,0,0,0.28)', opacity: op, transform: `scale(${s})`, transformOrigin: `${16 + BADGE.bird / 2}px 50%` }}>
      <Img src={fl('bird.png')} style={{ width: BADGE.bird, height: BADGE.bird, objectFit: 'contain', opacity: birdOn ? 1 : 0 }} />
      <div style={{ fontFamily: font('jbmono'), fontWeight: 700, fontSize: 28, letterSpacing: '0.28em', color: '#14161a' }}>FLAYEL</div>
    </div>
  );
};

// ------------------------------------------------------------------ caption pill: words land one by one, the newest on a blue chip
export const Pill: React.FC<{ line: string; tau: number; per: number; y: number; width?: number; size?: number; dark?: boolean }> = ({ line, tau, per, y, width = 960, size = 62, dark }) => {
  const words = line.split(' ').filter(Boolean);
  const n = Math.min(words.length, Math.floor(tau / per) + 1);
  if (tau < 0) return null;
  const accent = words.findIndex((w) => w.startsWith('*'));
  const hi = n < words.length ? n - 1 : accent >= 0 ? accent : words.length - 1;
  const pop = sp(tau, { z: 0.55, f: 3.2 });
  return (
    <div style={{ position: 'absolute', left: (W - width) / 2, width, top: y, display: 'flex', justifyContent: 'center' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '6px 4px', padding: '16px 22px', background: dark ? '#0d0f14' : '#ffffff', borderRadius: 30, boxShadow: '0 14px 34px rgba(0,0,0,0.35)', transform: `scale(${mix(0.85, 1, pop)})` }}>
        {words.slice(0, n).map((w0, i) => {
          // only landed words are laid out, so the pill grows word by word (no empty white tail)
          const w = w0.replace(/^\*/, '');
          const on = i < n;
          const isHi = i === hi;
          const ws = sp(tau - i * per, { z: 0.5, f: 4.5 });
          return (
            <span key={i} style={{ fontFamily: font('archivo'), fontSize: size, lineHeight: 1.12, padding: '2px 12px', borderRadius: 14, color: isHi ? '#fff' : dark ? '#f4f1ea' : '#121318', background: isHi ? BLUE : 'transparent', opacity: on ? 1 : 0, transform: `translateY(${on ? (1 - ws) * 18 : 18}px)`, display: 'inline-block' }}>{w}</span>
          );
        })}
      </div>
    </div>
  );
};
const stepLine = (c: Ctx) => (c.copy.length ? c.copy[Math.min(c.step, c.copy.length - 1)] : '');
const wordPer = (c: Ctx, line: string) => Math.max(0.07, Math.min(0.2, (c.spb * c.rate * 0.55) / Math.max(1, line.split(' ').length)));

// ------------------------------------------------------------------ media that starts at a given source time when its block starts
const Media: React.FC<{ c: Ctx; src: string; from?: number; until?: number; style: React.CSSProperties }> = ({ c, src, from = 0, until, style }) => {
  if (!/\.mp4$/.test(src)) return <Img src={fl(src)} style={style} />;
  // until = last video second to show: a recording that scrolls before a long scene ends holds its still frame instead
  // (2026-12-03: the Overview page scrolled a card's text off the box edge late in the long pulse scenes)
  if (until != null && from + c.lt >= until) {
    return (
      <Freeze frame={Math.round(until * FPS)}>
        <OffthreadVideo src={fl(src)} muted style={style} />
      </Freeze>
    );
  }
  const pre = 24; // mount 0.8 s early so two-sided transitions that open before the downbeat already show the video
  const blockStart = Math.round((c.t - c.lt) * FPS);
  const startFrom = Math.max(0, Math.round(from * FPS) - pre);
  return (
    <Sequence from={blockStart - (Math.round(from * FPS) - startFrom)} layout="none">
      <OffthreadVideo src={fl(src)} startFrom={startFrom} muted style={style} />
    </Sequence>
  );
};

// ------------------------------------------------------------------ the recorded mouse, drawn in source pixels
type Ev = { t: number; type: string; x?: number; y?: number };
const cursorAt = (evs: Ev[], vt: number) => {
  const pts = evs.filter((e) => e.x !== undefined);
  if (!pts.length) return null;
  let i = 0;
  while (i < pts.length - 1 && pts[i + 1].t <= vt) i++;
  const a = pts[i], b = pts[Math.min(i + 1, pts.length - 1)];
  // move toward the next point over the 0.45 s before it
  const p = b === a ? 0 : EIO(clamp01((vt - (b.t - 0.45)) / 0.45));
  const lastClick = [...evs].reverse().find((e) => e.type === 'click' && e.t <= vt);
  return { x: mix(a.x!, b.x!, p), y: mix(a.y!, b.y!, p), click: lastClick ? vt - lastClick.t : 99 };
};
const Pointer: React.FC<{ x: number; y: number; click: number; s: number }> = ({ x, y, click, s }) => {
  const r = click < 0.45 ? click / 0.45 : 1;
  const press = click < 0.12 ? 0.86 : 1;
  return (
    <>
      {click < 0.45 ? <div style={{ position: 'absolute', left: x - 70 * r, top: y - 70 * r, width: 140 * r, height: 140 * r, borderRadius: '50%', border: `${6 * (1 - r) + 1}px solid ${BLUE}`, opacity: 1 - r }} /> : null}
      <svg width={44 * s} height={64 * s} viewBox="0 0 22 32" style={{ position: 'absolute', left: x - 2, top: y - 2, transform: `scale(${press})`, transformOrigin: '0 0', filter: 'drop-shadow(0 3px 4px rgba(0,0,0,0.45))' }}>
        <path d="M1 1 L1 25 L7 19.5 L11 29 L15 27.3 L11 18 L19 18 Z" fill="#111" stroke="#fff" strokeWidth={1.6} strokeLinejoin="round" />
      </svg>
    </>
  );
};

// ------------------------------------------------------------------ screen: real product footage
const FRAMES: Record<string, { pad: number; padB: number; bg: string; radius: number; inner: number }> = {
  evidence: { pad: 22, padB: 96, bg: '#efe7d6', radius: 3, inner: 0 },
  monitor: { pad: 18, padB: 18, bg: '#15171c', radius: 22, inner: 8 },
  card: { pad: 0, padB: 0, bg: '#ffffff', radius: 28, inner: 28 },
  phone: { pad: 22, padB: 22, bg: '#0f1013', radius: 70, inner: 50 },
};
const screen: MP = ({ c }) => {
  const x = c.x;
  const srcW: number = x.srcW ?? (/\.mp4$/.test(x.src) ? 1440 : 2880);
  // crop = start box, crop2 = end box (slow push over the block), or keys = [[localSec, box], ...] eased between keys
  const keys: [number, number[]][] = x.keys ?? [[0, x.crop], [Math.max(0.5, c.dur), x.crop2 ?? x.crop]];
  const [, [ax, ay, aw, ah]] = keys[0];
  let ki = 0;
  while (ki < keys.length - 2 && keys[ki + 1][0] <= c.lt) ki++;
  const [ka, A] = keys[ki], [kb, B] = keys[Math.min(ki + 1, keys.length - 1)];
  const pk = kb > ka ? INOUT(clamp01((c.lt - ka) / (kb - ka))) : 1;
  const cx = mix(A[0], B[0], pk), cy = mix(A[1], B[1], pk), cw = mix(A[2], B[2], pk);
  const DW: number = x.w ?? 940;
  const DH = (DW * ah) / aw; // the box keeps the first crop's aspect; the push changes zoom only
  const s = DW / cw;
  const fr = FRAMES[x.frame ?? 'card'];
  const top: number = x.top ?? Math.max(300, 860 - DH / 2);
  const inn = sp(c.lt, { z: 0.62, f: 2.1 });
  const vt = Math.min((x.from ?? 0) + c.lt, x.until ?? 1e9);
  const cur = x.events ? cursorAt(x.events as Ev[], vt) : null;
  const line = stepLine(c);
  const rot = (x.rot ?? -1.5) * (1 - 0.3 * inn);
  return (
    <AbsoluteFill style={{ background: x.bg ?? `radial-gradient(circle at 50% 40%, ${c.P.sub}, ${c.P.bg} 72%)` }}>
      {x.bgImg ? <><Img src={fl(x.bgImg)} style={{ position: 'absolute', inset: 0, width: W, height: H, objectFit: 'cover' }} /><AbsoluteFill style={{ background: 'rgba(0,0,0,0.38)' }} /></> : null}
      <div style={{ position: 'absolute', left: (W - DW) / 2 - fr.pad, top: top - fr.pad, width: DW + fr.pad * 2, height: DH + fr.pad + fr.padB, background: fr.bg, borderRadius: fr.radius, boxShadow: '0 40px 90px rgba(0,0,0,0.55)', transform: `translateY(${(1 - inn) * 260}px) rotate(${rot + (1 - inn) * 7}deg) scale(${mix(0.9, 1, inn)})`, opacity: Math.min(1, c.lt * 8 + 0.001) }}>
        <div style={{ position: 'absolute', left: fr.pad, top: fr.pad, width: DW, height: DH, overflow: 'hidden', borderRadius: fr.inner, background: '#fff' }}>
          <div style={{ position: 'absolute', left: -cx * s, top: -cy * s, width: srcW * s, height: srcW * s * (x.srcH ?? srcW * 0.625) / srcW }}>
            <Media c={c} src={x.src} from={x.from} until={x.until} style={{ width: '100%', height: '100%' }} />
            {cur ? <Pointer x={cur.x * (srcW * s) / srcW} y={cur.y * (srcW * s) / srcW} click={cur.click} s={Math.max(0.8, Math.min(1.4, s))} /> : null}
          </div>
        </div>
        {x.frame === 'evidence' && x.tag ? (
          <div style={{ position: 'absolute', left: 26, bottom: 18, fontFamily: font('marker'), fontSize: 50, color: x.tagColor ?? BLUE, transform: 'rotate(-1.5deg)' }}>{x.tag}</div>
        ) : null}
        {x.frame === 'evidence' ? <div style={{ position: 'absolute', top: -16, left: (DW + fr.pad * 2) / 2 - 16, width: 32, height: 32, borderRadius: '50%', background: x.tagColor ?? BLUE, boxShadow: '0 4px 0 rgba(0,0,0,0.6)' }} /> : null}
      </div>
      {x.tag && x.frame !== 'evidence' ? (
        // frames without a paper margin carry the tag as a chip above the screen
        <div style={{ position: 'absolute', left: 0, right: 0, top: top - 100 - fr.pad, display: 'flex', justifyContent: 'center', opacity: prog(c.lt, 0.1, 0.4) }}>
          <div style={{ background: x.tagColor ?? BLUE, color: '#fff', fontFamily: font('jbmono'), fontWeight: 700, fontSize: 32, letterSpacing: '0.18em', padding: '10px 22px', borderRadius: 10 }}>{x.tag}</div>
        </div>
      ) : null}
      {line ? <Pill line={line} tau={c.stepT - 0.12} per={wordPer(c, line)} y={x.pillY ?? Math.min(1560, top + DH + fr.padB + 70)} /> : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ vox: the explainer insert, themed per world
// The Vox technique (a cut-out prop, labels arriving one per beat with arrows into it, a stamp to finish) stays; its
// MATERIAL follows the film's world (user, 2026-12-02: "make a theme for the vox style videos so they don't seem paper
// craft"). The prop is generated per topic x world in that world's style (props.py vox).
type VT = {
  bg: string; bgImg?: string; dim?: number; scan?: boolean;
  titleBg: string; titleInk: string; titleFont: string; titleSize?: number;
  tagBg: string; tagImg?: string; tagInk: string; tagFont: string; tagBorder?: string; tagRadius?: number; tagSize?: number;
  accBg: string; accInk: string; fix: 'tape' | 'pin' | 'none'; tapeCol?: string; tagGlow?: string; tagRot?: number;
  arrow: string; arrowW?: number; arrowDash?: string; stampInk: string; stampFont: string; stampBg?: string; stampRadius?: number;
  sticker: boolean; propGlow?: string;
};
const PAPERISH = { tagRadius: 0, fix: 'tape' as const, sticker: true };
export const VOX_THEMES: Record<string, VT> = {
  paper: { bg: '#efe8d8', bgImg: 'paper.png', titleBg: '#16171b', titleInk: '#fff', titleFont: 'archivo', tagBg: '#fffdf6', tagInk: '#121318', tagFont: 'archivo', accBg: BLUE, accInk: '#fff', tapeCol: 'rgba(29,111,224,0.45)', arrow: BLUE, stampInk: BLUE, stampFont: 'archivo', ...PAPERISH },
  noir: { bg: '#3b2c1c', bgImg: 'props/cork.jpg', dim: 0.35, titleBg: '#0b0a09', titleInk: '#e9e1cf', titleFont: 'specialelite', tagBg: '#fff', tagImg: 'props/indexcard.png', tagInk: '#111', tagFont: 'specialelite', accBg: BLUE, accInk: '#fff', fix: 'pin', arrow: '#c4161c', arrowW: 7, stampInk: '#b3121b', stampFont: 'abril', stampBg: '#e9e1cf', tagRadius: 0, sticker: false },
  track: { bg: 'linear-gradient(180deg, #a83620 0%, #c8432b 55%, #b23a24 100%)', titleBg: '#0b0b0b', titleInk: '#ffdd00', titleFont: 'teko', titleSize: 64, tagBg: '#ffffff', tagInk: '#0b0b0b', tagFont: 'teko', tagSize: 70, tagBorder: '6px solid #0b0b0b', tagRadius: 10, accBg: '#ffdd00', accInk: '#0b0b0b', fix: 'pin', arrow: '#ffffff', arrowW: 10, arrowDash: '28 18', stampInk: '#ffdd00', stampFont: 'teko', stampBg: '#0b0b0b', sticker: false },
  pulse: { bg: 'radial-gradient(circle at 50% 45%, #2a2a2a, #0f0f0f 75%)', titleBg: '#ff5a00', titleInk: '#111', titleFont: 'anton', tagBg: '#1a1a1a', tagInk: '#f5f1ea', tagFont: 'anton', tagBorder: '4px solid #ff5a00', tagRadius: 26, accBg: '#ff5a00', accInk: '#111', fix: 'none', arrow: '#ff5a00', arrowW: 7, stampInk: '#ff5a00', stampFont: 'anton', stampRadius: 60, sticker: false, propGlow: 'rgba(255,90,0,0.35)' },
  cctv: { bg: '#050806', scan: true, titleBg: 'transparent', titleInk: '#4cff7a', titleFont: 'mono', tagBg: 'rgba(10,30,14,0.7)', tagInk: '#4cff7a', tagFont: 'mono', tagBorder: '3px solid #4cff7a', tagRadius: 0, accBg: 'rgba(255,42,42,0.2)', accInk: '#ff2a2a', fix: 'none', arrow: '#4cff7a', arrowW: 4, arrowDash: '10 10', stampInk: '#ff2a2a', stampFont: 'staatliches', sticker: false, propGlow: 'rgba(76,255,122,0.25)' },
  scrapbook: { bg: '#cfae84', bgImg: 'props/kraft.jpg', titleBg: '#1e1a16', titleInk: '#efe3c4', titleFont: 'specialelite', tagBg: '#f6e7b0', tagImg: 'props/ticket.png', tagInk: '#1e1a16', tagFont: 'rye', accBg: '#b5312a', accInk: '#f3ecdc', fix: 'tape', arrow: '#b5312a', arrowW: 8, arrowDash: '4 18', stampInk: '#1f5fa8', stampFont: 'rye', stampRadius: 999, tagRadius: 0, sticker: true },
  truck: { bg: '#0f3d3a', bgImg: 'props/truckart.jpg', dim: 0.55, titleBg: '#7a1020', titleInk: '#ffb703', titleFont: 'shrikhand', tagBg: '#0f7c6e', tagInk: '#fff4d6', tagFont: 'shrikhand', tagBorder: '6px solid #ffb703', tagRadius: 30, accBg: '#ffb703', accInk: '#7a1020', fix: 'none', arrow: '#ffb703', arrowW: 9, stampInk: '#ffb703', stampFont: 'shrikhand', stampBg: '#7a1020', stampRadius: 40, sticker: false },
  ember: { bg: 'radial-gradient(circle at 50% 65%, #4a1c10 0%, #140806 55%, #050303 100%)', titleBg: 'transparent', titleInk: '#e8c27a', titleFont: 'cinzel', titleSize: 60, tagBg: '#3a120d', tagInk: '#f1e4cf', tagFont: 'cinzel', tagBorder: '3px solid #e8c27a', tagRadius: 4, accBg: '#d4291c', accInk: '#fff2c4', fix: 'none', tagGlow: '0 0 30px rgba(255,122,26,0.45)', arrow: '#ff7a1a', arrowW: 6, stampInk: '#e8c27a', stampFont: 'cinzel', stampBg: '#5a120c', stampRadius: 999, sticker: false, propGlow: 'rgba(255,120,30,0.45)' },
  vhs: { bg: 'linear-gradient(170deg, #3b1f2a, #120c14)', scan: true, titleBg: 'transparent', titleInk: '#f3f3f3', titleFont: 'vt323', titleSize: 76, tagBg: '#f4efe6', tagInk: '#2a1f1d', tagFont: 'instrument', tagSize: 66, tagRadius: 2, accBg: '#ffd36b', accInk: '#2a1f1d', fix: 'none', tagRot: 8, arrow: '#ffd36b', arrowW: 5, stampInk: '#ff4a3a', stampFont: 'vt323', stampBg: 'rgba(0,0,0,0.6)', sticker: false },
  particles: { bg: 'radial-gradient(circle at 50% 55%, #2a1408, #060403 70%)', titleBg: 'transparent', titleInk: '#ffb000', titleFont: 'blackops', tagBg: 'rgba(20,8,2,0.75)', tagInk: '#fff3e0', tagFont: 'rajdhani', tagBorder: '2px solid #ff4d00', tagRadius: 8, accBg: '#ff4d00', accInk: '#fff3e0', fix: 'none', tagGlow: '0 0 34px rgba(255,77,0,0.55)', arrow: '#ff8a00', arrowW: 6, stampInk: '#ffb000', stampFont: 'blackops', sticker: false, propGlow: 'rgba(255,110,0,0.6)' },
  doodle: { bg: '#f7f3e8', bgImg: 'props/notebook.jpg', titleBg: 'rgba(255,216,77,0.75)', titleInk: '#1d2a5b', titleFont: 'kalam', titleSize: 64, tagBg: '#ffe680', tagInk: '#1d2a5b', tagFont: 'kalam', tagSize: 64, tagRadius: 0, accBg: '#ffb3c7', accInk: '#c2410c', fix: 'tape', tapeCol: 'rgba(255,255,255,0.6)', arrow: '#1d2a5b', arrowW: 6, stampInk: '#c2410c', stampFont: 'kalam', stampRadius: 999, sticker: false },
};
const SLOTS: [number, number][] = [[255, 640], [825, 610], [235, 1250], [845, 1230], [540, 1400], [540, 520]];
const STICKER = 'drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 22px 22px rgba(0,0,0,0.35))';
const vox: MP = ({ c }) => {
  const x = c.x;
  const T = VOX_THEMES[x.theme ?? 'paper'] ?? VOX_THEMES.paper;
  const items = c.copy;
  const boil = Math.floor(c.t * 10);
  const j = (k: number, a = 1) => `translate(${(rnd(boil, k) - 0.5) * 3 * a}px, ${(rnd(boil, k + 50) - 0.5) * 3 * a}px) rotate(${(rnd(boil, k + 99) - 0.5) * 0.8 * a}deg)`;
  const title: string = x.title ?? '';
  const tn = Math.floor(clamp01(c.lt / 0.45) * title.length);
  const pp = sp(c.lt, BOUNCE);
  const [px, py] = x.propAt ?? [540, 930];
  const pw: number = x.propW ?? 520;
  const stampOn = x.stamp ? c.at(items.length * c.rate) : 1e9;
  const sts = sp(c.lt - stampOn, SLAM);
  const light = T.sticker || T.bgImg === 'paper.png';
  const propSrc: string = x.propSrc ?? `cut/${x.prop}.png`;
  return (
    <AbsoluteFill style={{ background: T.bg }}>
      {T.bgImg ? <Img src={fl(T.bgImg)} style={{ position: 'absolute', inset: 0, width: W, height: H, objectFit: 'cover', transform: 'scale(1.06)' }} /> : null}
      {T.dim ? <AbsoluteFill style={{ background: `rgba(0,0,0,${T.dim})` }} /> : null}
      {T.scan ? <AbsoluteFill style={{ background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.25) 0 3px, transparent 3px 6px)' }} /> : null}
      {/* the title, typed on in the world's own label */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 330, display: 'flex', justifyContent: 'center', transform: j(1) }}>
        <div style={{ background: T.titleBg, color: T.titleInk, fontFamily: font(T.titleFont), fontSize: T.titleSize ?? 52, padding: '12px 26px', letterSpacing: '0.04em', transform: 'rotate(-1.2deg)', boxShadow: T.titleBg === 'transparent' ? undefined : '0 8px 16px rgba(0,0,0,0.3)', minHeight: 64, textShadow: T.titleBg === 'transparent' ? `0 0 18px ${T.titleInk}` : undefined }}>
          {title.slice(0, tn)}<span style={{ opacity: tn < title.length ? 1 : 0 }}>|</span>
        </div>
      </div>
      {/* the cut-out prop, generated in this world's style */}
      {x.prop || x.propSrc ? (
        <Img src={fl(propSrc)} style={{ position: 'absolute', left: px - pw / 2, top: py - pw * 0.45, width: pw, height: pw * 0.9, objectFit: 'contain', filter: `${T.sticker ? STICKER : `drop-shadow(0 24px 30px rgba(0,0,0,0.55))`} ${T.propGlow ? `drop-shadow(0 0 40px ${T.propGlow})` : ''}`, transform: `${j(2)} scale(${mix(0.3, 1, pp)}) rotate(${(1 - pp) * -12}deg)`, opacity: Math.min(1, c.lt * 10) }} />
      ) : null}
      {/* arrows (red string, lane lines, ECG orange, HUD dashes, ballpoint...) from each tag into the prop */}
      <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
        {items.map((_, k) => {
          const t0 = c.at(k * c.rate) + 0.12;
          const d = prog(c.lt, t0, t0 + 0.35, EXPO);
          if (d <= 0) return null;
          const [sx, sy] = SLOTS[k % SLOTS.length];
          const ex = mix(sx, px, 0.55), ey = mix(sy, py, 0.55);
          const len = Math.hypot(ex - sx, ey - sy) * 1.2;
          const path = `M${sx},${sy + (sy < py ? 60 : -60)} Q${(sx + ex) / 2 + 60},${(sy + ey) / 2} ${ex},${ey}`;
          return T.arrowDash
            ? <g key={k} style={{ clipPath: `inset(0 0 0 0)` }} opacity={d}><path d={path} stroke={T.arrow} strokeWidth={T.arrowW ?? 8} strokeLinecap="round" fill="none" strokeDasharray={T.arrowDash} /></g>
            : <path key={k} d={path} stroke={T.arrow} strokeWidth={T.arrowW ?? 8} strokeLinecap="round" fill="none" strokeDasharray={len} strokeDashoffset={len * (1 - d)} style={{ filter: light ? undefined : `drop-shadow(0 0 8px ${T.arrow})` }} />;
        })}
      </svg>
      {/* tags, one per state, in the world's material */}
      {items.map((it, k) => {
        const t0 = c.at(k * c.rate);
        const s = sp(c.lt - t0, SLAM);
        if (c.lt < t0) return null;
        const [sx, sy] = SLOTS[k % SLOTS.length];
        const acc = it.startsWith('*');
        return (
          <div key={k} style={{ position: 'absolute', left: sx - 230, top: sy - 60, width: 460, display: 'flex', justifyContent: 'center', transform: `${j(10 + k)} rotate(${(rnd(k, 3) - 0.5) * (T.tagRot ?? 9)}deg) scale(${mix(1.6, 1, s)})`, opacity: Math.min(1, (c.lt - t0) * 14) }}>
            <div style={{ position: 'relative', background: acc ? T.accBg : T.tagImg ? `url(${fl(T.tagImg)}) center / 100% 100% no-repeat` : T.tagBg, color: acc ? T.accInk : T.tagInk, fontFamily: font(T.tagFont), fontSize: T.tagSize ?? 58, padding: T.tagImg ? '22px 34px' : '14px 26px', border: T.tagBorder, borderRadius: T.tagRadius ?? 0, boxShadow: T.tagGlow ?? '0 10px 18px rgba(0,0,0,0.3)', whiteSpace: 'nowrap' }}>
              {it.replace(/^\*/, '')}
              {T.fix === 'tape' ? <div style={{ position: 'absolute', left: '50%', top: -18, width: 120, height: 36, marginLeft: -60, background: T.tapeCol ?? 'rgba(240,230,190,0.8)', transform: `rotate(${(rnd(k, 5) - 0.5) * 14}deg)` }} /> : null}
              {T.fix === 'pin' ? <Img src={fl('props/pushpin.png')} style={{ position: 'absolute', left: '50%', top: -46, width: 56, height: 56, marginLeft: -28, objectFit: 'contain', filter: 'drop-shadow(0 4px 3px rgba(0,0,0,0.5))' }} /> : null}
            </div>
          </div>
        );
      })}
      {/* the stamp, in the world's ink */}
      {x.stamp && c.lt >= stampOn ? (
        <div style={{ position: 'absolute', left: 0, right: 0, top: x.stampY ?? 1530, display: 'flex', justifyContent: 'center' }}>
          <div style={{ border: `10px solid ${T.stampInk}`, color: T.stampInk, background: T.stampBg, fontFamily: font(T.stampFont), fontSize: 88, padding: '6px 38px', borderRadius: T.stampRadius ?? 14, transform: `rotate(-7deg) scale(${mix(2.2, 1, sts)})`, opacity: Math.min(1, (c.lt - stampOn) * 12) * 0.95, mixBlendMode: light ? 'multiply' : undefined, WebkitMaskImage: light ? `url(${staticFile('grain/g3.png')})` : undefined, maskSize: '400px', boxShadow: light ? undefined : `0 0 40px ${T.stampInk}55`, whiteSpace: 'nowrap' }}>{x.stamp}</div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ broll: a faceless MPT2 shot
const broll: MP = ({ c }) => {
  const x = c.x;
  const z = mix(1.0, 1.07, clamp01(c.lt / Math.max(0.5, c.dur)));
  const line = stepLine(c);
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <AbsoluteFill style={{ transform: `scale(${z})` }}>
        <Media c={c} src={x.src} from={x.from ?? 0} style={{ width: W, height: H, objectFit: 'cover', filter: x.filter ?? 'contrast(1.12) saturate(0.65) brightness(0.95)' }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, transparent 22%, transparent 62%, rgba(0,0,0,0.55) 100%)' }} />
      {line ? <Pill line={line} tau={c.stepT - 0.1} per={wordPer(c, line)} y={x.pillY ?? 1420} /> : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ sting: the shiny bird, once, then into the badge
const sting: MP = ({ c }) => {
  const x = c.x;
  const D = c.dur;
  const fly0 = D * (x.fly ?? 0.7);
  const f = EIO(clamp01((c.lt - fly0) / (D - fly0)));
  const pop = sp(c.lt, { z: 0.5, f: 2.4 });
  const big = 620;
  const cx = mix(540, BADGE_BIRD.x, f), cy = mix(760, BADGE_BIRD.y, f) - Math.sin(Math.PI * f) * 160;
  const size = mix(big * mix(0.25, 1, pop), BADGE.bird, f);
  const sweep = prog(c.lt, 0.15, 0.85, INOUT);
  const txt = 1 - prog(c.lt, fly0 - 0.1, fly0 + 0.15);
  const line = c.copy[0] ?? '';
  const ws = sp(c.lt - (x.wordAt ?? c.at(1)), BOUNCE);
  return (
    <AbsoluteFill style={{ background: x.bg ?? `radial-gradient(circle at 50% 40%, #2a3448 0%, ${NAVY} 45%, #04060c 100%)` }}>
      <BadgePill op={prog(c.lt, fly0 + (D - fly0) * 0.35, D - 0.08)} s={1} birdOn={false} />
      {[3, 2, 1].map((g) => {
        const fg = EIO(clamp01((c.lt - 0.05 * g - fly0) / (D - fly0)));
        if (f <= 0 || f >= 1) return null;
        const gx = mix(540, BADGE_BIRD.x, fg), gy = mix(760, BADGE_BIRD.y, fg) - Math.sin(Math.PI * fg) * 160, gs = mix(big, BADGE.bird, fg);
        return <Img key={g} src={fl('bird.png')} style={{ position: 'absolute', left: gx - gs / 2, top: gy - gs / 2, width: gs, height: gs, objectFit: 'contain', opacity: 0.18 / g }} />;
      })}
      <div style={{ position: 'absolute', left: cx - size / 2, top: cy - size / 2, width: size, height: size, transform: `rotate(${(1 - pop) * -18 + f * -8}deg)` }}>
        <Img src={fl('bird.png')} style={{ width: '100%', height: '100%', objectFit: 'contain', filter: 'drop-shadow(0 30px 40px rgba(0,0,0,0.55))' }} />
        <div style={{ position: 'absolute', inset: 0, WebkitMaskImage: `url(${fl('bird.png')})`, WebkitMaskSize: 'contain', WebkitMaskRepeat: 'no-repeat', WebkitMaskPosition: 'center', background: `linear-gradient(115deg, transparent ${mix(-40, 110, sweep)}%, rgba(255,255,255,0.95) ${mix(-30, 120, sweep)}%, transparent ${mix(-20, 130, sweep)}%)`, mixBlendMode: 'screen' }} />
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1140, textAlign: 'center', opacity: txt * prog(c.lt, 0.1, 0.35), fontFamily: font('outfit'), fontWeight: 800, fontSize: 132, letterSpacing: '0.3em', paddingLeft: '0.3em', color: '#f4f6fb' }}>FLAYEL</div>
      {line ? (
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1320, display: 'flex', justifyContent: 'center', opacity: txt * clamp01(ws * 3) }}>
          <div style={{ background: BLUE, color: '#fff', fontFamily: font('instrument'), fontStyle: 'italic', fontSize: 104, padding: '4px 34px 10px', borderRadius: 22, transform: `scale(${mix(0.6, 1, ws)})` }}>{line}</div>
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ fend: the navy flayel.com end card
const fend: MP = ({ c }) => {
  const [l1 = '', l2 = '', l3 = ''] = c.copy;
  const on = (k: number) => sp(c.lt - c.at(k), BOUNCE);
  const fade = (k: number) => clamp01((c.lt - c.at(k)) * 8);
  const bob = Math.sin(c.t * 2.2) * 10;
  const btn = 1 + 0.04 * c.kick;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 30%, #1a2b55 0%, ${NAVY} 55%, #050a17 100%)` }}>
      <Img src={fl('bird.png')} style={{ position: 'absolute', left: 540 - 170, top: 330 + bob, width: 340, height: 340, objectFit: 'contain', transform: `scale(${mix(0.3, 1, on(0))})`, opacity: fade(0), filter: 'drop-shadow(0 24px 30px rgba(0,0,0,0.6))' }} />
      <div style={{ position: 'absolute', left: 60, right: 60, top: 760, textAlign: 'center', whiteSpace: 'nowrap', fontFamily: font('outfit'), fontWeight: 600, fontSize: fitW(l1, font('outfit'), 940, 76, 30, 600), color: '#e9eef9', opacity: fade(1), transform: `translateY(${(1 - on(1)) * 40}px)` }}>{l1}</div>
      <div style={{ position: 'absolute', left: 40, right: 40, top: 860, textAlign: 'center', whiteSpace: 'nowrap', fontFamily: font('instrument'), fontStyle: 'italic', fontSize: fitW(l2, font('instrument'), 980, 132, 40), color: '#9cc2ff', opacity: fade(1.5), transform: `scale(${mix(0.8, 1, on(1.5))})` }}>{l2}</div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1110, display: 'flex', justifyContent: 'center', opacity: fade(2) }}>
        <div style={{ background: BLUE, color: '#fff', fontFamily: font('outfit'), fontWeight: 800, fontSize: 92, padding: '18px 64px', borderRadius: 999, boxShadow: `0 18px 40px ${rgba(BLUE, 0.45)}`, transform: `scale(${mix(0.5, 1, on(2)) * btn})` }}>flayel.com</div>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1310, textAlign: 'center', fontFamily: font('jbmono'), fontWeight: 700, fontSize: 32, letterSpacing: '0.24em', color: '#8fa3c8', opacity: fade(3) }}>{l3}</div>
    </AbsoluteFill>
  );
};

export const SHARED: Record<string, MP> = { screen, vox, broll, sting, fend };
void H; void blockT0;
