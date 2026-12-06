/* Shot parts shared by the films: the standard product frame, the top headline, chips, chapter labels. */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { BirdSting, C, Chip, Cream, EndCard, Eyebrow, Flash, Head, INOUT, Lift, MONO, Night, OUTFIT, Pop, Rec, Rect, Swap, W, lerp, spr } from './kit';

const INOUT_ = INOUT;

/** The standard product frame: a 1440 x 900 page shown at 0.9x, centred under a headline. */
export const STD: Rect = [312, 220, 1296, 810];
/** Full bleed (no headline): the page fills the frame. */
export const FULL: Rect = [0, 0, 1920, 1200];
/** Big: the page a little larger, headline-free top. */
export const BIG: Rect = [192, 130, 1536, 960];

/** A centred headline at the top of a product shot. */
export const TopHead: React.FC<{ t: number; at: number; text: string; out?: number; size?: number; dark?: boolean; hlAt?: number; top?: number }> = ({ t, at, text, out, size = 64, dark = false, hlAt, top = 74 }) => (
  <div style={{ position: 'absolute', left: 0, width: W, top, display: 'flex', justifyContent: 'center' }}>
    <Head t={t} at={at} text={text} size={size} color={dark ? C.white : C.ink} align="center" out={out} hlAt={hlAt} />
  </div>
);

/** Left-aligned hook type on the night stage. */
export const HookLines: React.FC<{ t: number; lines: { text: string; at: number; out?: number; size?: number; gap?: number; hlAt?: number }[]; left?: number; top?: number }> = ({ t, lines, left = 140, top = 330 }) => (
  <div style={{ position: 'absolute', left, top, width: 1700 }}>
    {lines.map((l, i) => (
      <div key={i} style={{ marginTop: i ? l.gap ?? 18 : 0 }}>
        <Head t={t} at={l.at} text={l.text} size={l.size ?? 118} out={l.out} hlAt={l.hlAt} />
      </div>
    ))}
  </div>
);

/** A column of chips that pop in on beats. */
export const ChipStack: React.FC<{ t: number; x: number; y: number; items: { at: number; tone?: 'blue' | 'grey' | 'green' | 'orange' | 'dark'; node: React.ReactNode }[]; out?: number; size?: number }> = ({ t, x, y, items, out, size = 1.25 }) => {
  const q = out === undefined ? 0 : lerp(t, out, out + 0.3);
  return (
    <div style={{ position: 'absolute', left: x, top: y, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 16, opacity: 1 - q }}>
      {items.map((it, i) => (
        <Pop key={i} t={t} at={it.at}>
          <Chip tone={it.tone ?? 'grey'} size={size}>{it.node}</Chip>
        </Pop>
      ))}
    </div>
  );
};

/** "01 — Capture" chapter label (mono number + word), bottom left over footage. */
export const Chapter: React.FC<{ t: number; at: number; n: string; title: string; out?: number; dark?: boolean }> = ({ t, at, n, title, out, dark }) => {
  const p = spr(t, at, 15);
  const q = out === undefined ? 0 : lerp(t, out, out + 0.3);
  return (
    <div style={{ position: 'absolute', left: 120, bottom: 70, display: 'flex', alignItems: 'baseline', gap: 22, opacity: Math.min(1, p * 1.5) * (1 - q), transform: `translateY(${(1 - p) * 30}px)` }}>
      <span style={{ fontFamily: MONO, fontSize: 30, color: C.blue, letterSpacing: '0.1em' }}>{n}</span>
      <span style={{ fontFamily: OUTFIT, fontWeight: 700, fontSize: 64, color: dark ? C.white : C.ink, letterSpacing: '-0.03em' }}>{title}</span>
    </div>
  );
};

/** A plain stage behind a shot. */
export const Stage: React.FC<{ t: number; dark?: boolean }> = ({ t, dark }) => (dark ? <Night t={t} /> : <Cream t={t} />);

/** A mono caption strip at the bottom: "flayel.com · live" style provenance tags. */
export const Tag: React.FC<{ t: number; at: number; text: string; dark?: boolean }> = ({ t, at, text, dark }) => (
  <div style={{ position: 'absolute', right: 70, bottom: 44, opacity: lerp(t, at, at + 0.4) }}>
    <Eyebrow color={dark ? 'rgba(220,226,236,0.6)' : 'rgba(19,35,59,0.45)'} size={0.85}>{text}</Eyebrow>
  </div>
);

/**
 * The workhorse product shot: cream stage, a headline on top, a real recording in the standard frame.
 * `crop` (page px) shows a detail first, then uncrops to the whole page over `uncrop` (seconds).
 * `push` zooms the camera slowly toward `focus` (screen px). Extra children draw on top.
 */
export const RecShot: React.FC<{
  t: number;
  dur: number;
  take: string;
  from?: number;
  rate?: number;
  head?: string;
  headAt?: number;
  headOut?: number;
  hlAt?: number;
  crop?: Rect;
  uncrop?: [number, number];
  box?: Rect;
  cropBox?: Rect;
  push?: number;
  focus?: [number, number];
  dark?: boolean;
  cursor?: boolean;
  children?: React.ReactNode;
}> = ({ t, dur, take, from = 0, rate = 1, head, headAt = 0.05, headOut, hlAt, crop, uncrop, box = STD, cropBox, push = 1.04, focus, dark, cursor = true, children }) => {
  const u = crop && uncrop ? lerp(t, uncrop[0], uncrop[1], 0, 1, INOUT_) : crop ? 0 : 1;
  const s = lerp(t, 0, dur, 1, push, (x) => x);
  const [fx, fy] = focus ?? [box[0] + box[2] / 2, box[1] + box[3] / 2];
  return (
    <AbsoluteFill>
      <Stage t={t} dark={dark} />
      <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: `${fx}px ${fy}px` }}>
        <Rec take={take} t={t} from={from} rate={rate} cursor={cursor} rect={crop ?? [0, 0, 1440, 900]} toRect={crop ? [0, 0, 1440, 900] : undefined} box={crop ? cropBox ?? box : box} toBox={crop ? box : undefined} p={u} radius={18} />
      </AbsoluteFill>
      {head ? <TopHead t={t} at={headAt} text={head} out={headOut} dark={dark} hlAt={hlAt} /> : null}
      {children}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ shot factories (render functions for FilmDef.shots)

type R = (c: { t: number; B: (n: number) => number; dur: number }) => React.ReactNode;

/** Night hook: big left-aligned lines, each at a beat; all blur out just before the cut. */
export const nightHook = (lines: { text: string; beat: number; size?: number; gap?: number }[], outBeat: number, top = 320): R => ({ t, B }) => (
  <AbsoluteFill>
    <Night t={t} />
    <HookLines t={t} top={top} lines={lines.map((l) => ({ text: l.text, at: B(l.beat) + (l.beat === 0 ? 0.1 : 0), out: B(outBeat), size: l.size, gap: l.gap }))} />
  </AbsoluteFill>
);

/** The turn: the shiny-bird sting with one centred line under it. */
export const stingShot = (line: string): R => ({ t }) => (
  <AbsoluteFill>
    <Night t={t} glow={1.4} />
    <div style={{ position: 'absolute', left: 0, width: W, top: 820, display: 'flex', justifyContent: 'center' }}>
      <Head t={t} at={0.35} text={line} size={78} align="center" />
    </div>
    <BirdSting t={t} at={0} />
  </AbsoluteFill>
);

/** A centred night line (or a swap from one line to another). */
export const nightLine = (a: string, b?: string, swapBeat = 3, size = 104, sub?: string): R => ({ t, B }) => (
  <AbsoluteFill>
    <Night t={t} />
    <Flash t={t} at={0} />
    <div style={{ position: 'absolute', left: 0, width: W, top: sub ? 380 : 440 }}>
      {b ? <Swap t={t} at={0.1} swapAt={B(swapBeat)} from={a} to={b} size={size} align="center" /> : <Head t={t} at={0.1} text={a} size={size} align="center" />}
      {sub ? <div style={{ position: 'absolute', top: size * 1.35 + 40, left: 0, width: W }}><Head t={t} at={B(swapBeat + 2)} text={sub} size={42} weight={500} align="center" color={C.silver} /></div> : null}
    </div>
  </AbsoluteFill>
);

/** Depth of field on a real still: the screen goes soft, one element lifts off it, a headline on top. */
export const liftShot = (still: string, el: Rect, head: string, opts: { scale?: number; dx?: number; dy?: number; box?: Rect } = {}): R => ({ t }) => {
  const p = lerp(t, 0.15, 0.95, 0, 1, INOUT_);
  return (
    <AbsoluteFill>
      <Cream t={t} />
      <Lift file={`shots/${still}.png`} box={opts.box ?? STD} el={el} p={p} scale={opts.scale ?? 1.5} dx={opts.dx ?? 0} dy={opts.dy ?? 0} />
      <TopHead t={t} at={0.05} text={head} />
    </AbsoluteFill>
  );
};

export const endShot = (line: string, cta?: string): R => ({ t }) => <EndCard t={t} line={line} cta={cta} />;

export const Fill: React.FC<{ children: React.ReactNode }> = ({ children }) => <AbsoluteFill>{children}</AbsoluteFill>;
