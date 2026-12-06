/* The beat-film engine: one composition per song, driven entirely by its plan (plans/<id>.json).
 *
 * Per frame: find the block (scene) under the playhead on the real beat grid, build its Ctx, render the
 * scene, then the global layer that makes it feel edited rather than generated:
 *   - transitions that land ON the block's downbeat (flash / whip / zoom / slice / iris / wipe / cut),
 *     each starting a fraction of a beat early so the hit is the arrival, not the start
 *   - kick punch: the whole frame breathes on every beat, harder in louder sections
 *   - impact shake on the song's real kick peaks (tier 2+), flash on every drop's first beat
 *   - blackouts on the beats where the mix drops out (pre-drop silences)
 *   - letterbox on teaser intros/breaks, grain (pre-rendered noise frames) + vignette on top
 */
import React, { useEffect, useMemo, useState } from 'react';
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame } from 'remotion';
import { Block, Ctx, EIO, EXPO, FPS, H, INX, Plan, W, beatPos, beatTime, clamp01, envAfter, mix, prog, rnd, unpack } from './core';
import { font, fontsLoaded } from './fonts';
import { SCENES } from './scenes';

const KICK_AMT = [0.004, 0.01, 0.018, 0.03];

const findBlock = (blocks: Block[], x: number) => {
  let lo = 0, hi = blocks.length - 1;
  while (hi > lo) {
    const m = (lo + hi + 1) >> 1;
    if (blocks[m].a <= x) lo = m; else hi = m - 1;
  }
  return lo;
};

export const makeCtx = (plan: Plan, bi: number, t: number, f: number): Ctx => {
  const b = plan.blocks[bi];
  const beats = plan.beats;
  const t0 = beatTime(beats, b.a);
  const t1 = bi === plan.blocks.length - 1 ? plan.duration : beatTime(beats, b.b);
  const x = beatPos(beats, t);
  const k = x - b.a;
  const n = Math.max(1, Math.ceil((b.b - b.a) / b.rate - 1e-6));
  const steps = Array.from({ length: n }, (_, s) => beatTime(beats, b.a + s * b.rate) - t0);
  const lt = t - t0;
  const step = Math.max(0, Math.min(n - 1, Math.floor(k / b.rate + 1e-6)));
  const i = Math.floor(k);
  const sch = plan.look.schemes[b.sch % plan.look.schemes.length];
  const e = (band: 'rms' | 'low' | 'mid' | 'high' | 'onset') => unpack(plan.env[band], f);
  return {
    f, t, lt, dur: t1 - t0, spb: (t1 - t0) / Math.max(1, b.b - b.a),
    k, i, ph: k - i, step, nSteps: n, stepT: lt - steps[step], steps,
    bar: Math.floor(Math.max(0, k) / 4), barK: Math.max(0, k) % 4,
    kick: (() => { const d = t - beatTime(beats, Math.floor(x)); return d < 0.3 ? (1 - d / 0.3) ** 2 : 0; })(),
    hit: envAfter(plan.hits, t, 0.25), imp: envAfter(plan.impacts, t, 0.35),
    e, spec: (j: number) => unpack(plan.env.spec[Math.max(0, Math.min(11, j))], f),
    specF: (j: number, fr: number) => unpack(plan.env.spec[Math.max(0, Math.min(11, j))], Math.max(0, fr)),
    tier: b.tier, kind: b.kind, rate: b.rate, copy: b.copy, seed: b.seed, P: sch,
    F: { d: font(plan.look.display), t: font(plan.look.text), m: font(plan.look.mono) }, dk: plan.look.display,
    template: plan.template, title: plan.title, brand: plan.brand, upper: plan.look.upper ?? true,
    first: bi === 0, last: bi === plan.blocks.length - 1,
    at: (bx: number) => beatTime(beats, b.a + bx) - t0,
  };
};

const SceneView: React.FC<{ c: Ctx; scene: string }> = ({ c, scene }) => {
  const S = SCENES[scene] ?? SCENES.slam;
  return <S c={c} />;
};

/** incoming transition: returns wrapper style + optional overlay for the first moments of a block */
const transitionIn = (tin: string, c: Ctx, seed: number): { style: React.CSSProperties; overlay?: React.ReactNode; slices?: boolean } => {
  const lt = c.lt;
  const beat = c.spb;
  if (tin === 'flash') {
    const s = mix(1.14, 1, prog(lt, 0, 0.22, EXPO));
    const o = lt < 0.2 ? (1 - lt / 0.2) ** 2 : 0;
    return { style: { transform: `scale(${s})` }, overlay: o > 0 ? <AbsoluteFill style={{ background: c.P.ink, opacity: o * 0.9 }} /> : undefined };
  }
  if (tin === 'whip') {
    const p = prog(lt, 0, Math.min(0.32, beat * 0.6), EXPO);
    const dir = rnd(seed) > 0.5 ? 1 : -1;
    const blur = (1 - p) * 40;
    return { style: { transform: `translateX(${(1 - p) * W * 0.55 * dir}px) skewX(${(1 - p) * -8 * dir}deg)`, filter: blur > 1 ? `blur(${blur}px)` : undefined } };
  }
  if (tin === 'zoom') {
    const p = prog(lt, 0, Math.min(0.4, beat * 0.75), EXPO);
    const blur = (1 - p) * 26;
    return { style: { transform: `scale(${mix(0.55, 1, p)}) rotate(${(1 - p) * -6}deg)`, opacity: Math.min(1, p * 3), filter: blur > 1 ? `blur(${blur}px)` : undefined } };
  }
  if (tin === 'iris') {
    const p = prog(lt, 0, Math.min(0.5, beat), EIO);
    return { style: p < 1 ? { clipPath: `circle(${p * 120}% at 50% 50%)` } : {} };
  }
  if (tin === 'slice') {
    return { style: {}, slices: lt < 0.3 };
  }
  if (tin === 'wipe') {
    const p = prog(lt, 0, Math.min(0.35, beat * 0.7), EIO);
    return { style: p < 1 ? { clipPath: `inset(0 0 0 ${(1 - p) * 100}%)` } : {}, overlay: p < 1 ? <div style={{ position: 'absolute', top: 0, bottom: 0, left: (1 - p) * W - 60, width: 60, background: c.P.acc }} /> : undefined };
  }
  if (tin === 'fade') {
    const p = prog(lt, 0, Math.min(0.6, beat), (x) => x);
    return { style: { opacity: p } };
  }
  // cut: a short zoom punch so even a hard cut lands
  return { style: { transform: `scale(${mix(1.06, 1, prog(lt, 0, 0.15, EXPO))})` } };
};

const Grain: React.FC<{ f: number; amount: number }> = ({ f, amount }) =>
  amount > 0 ? (
    <AbsoluteFill style={{ mixBlendMode: 'overlay', opacity: amount, pointerEvents: 'none' }}>
      <Img src={staticFile(`grain/g${f % 8}.png`)} style={{ width: W, height: H, imageRendering: 'auto' }} />
    </AbsoluteFill>
  ) : null;

export const BeatFilm: React.FC<{ plan: Plan }> = ({ plan }) => {
  // text is sized by measuring glyphs, so hold the frame until every face is loaded, then re-render
  const [handle] = useState(() => delayRender('fonts'));
  const [ready, setReady] = useState(false);
  useEffect(() => {
    fontsLoaded
      .then(() => document.fonts.ready)
      .then(() => {
        setReady(true);
        requestAnimationFrame(() => continueRender(handle));
      });
  }, [handle]);
  const f = useCurrentFrame();
  const t = f / FPS;
  const x = beatPos(plan.beats, t);
  const bi = findBlock(plan.blocks, x);
  const b = plan.blocks[bi];
  const c = makeCtx(plan, bi, t, f);
  const mutes = useMemo(() => new Set(plan.mutes), [plan.mutes]);

  const tr = transitionIn(b.tin, c, b.seed);
  const body = <SceneView key={ready ? 'r' : 'w'} c={c} scene={b.scene} />;

  // global punch + shake
  const punch = 1 + KICK_AMT[b.tier] * c.kick + (b.tier >= 2 ? 0.012 * c.hit : 0);
  const shakeAmp = b.tier >= 2 ? 22 * c.imp * (b.tier === 3 ? 1.3 : 0.8) : 0;
  const sx = shakeAmp ? (rnd(f, 1) - 0.5) * 2 * shakeAmp : 0;
  const sy = shakeAmp ? (rnd(f, 2) - 0.5) * 2 * shakeAmp : 0;
  const muted = mutes.has(Math.floor(x)) && b.tier >= 1;
  const dropFlash = b.kind === 'drop' && b.tin === 'flash' && c.lt < 0.3 ? (1 - c.lt / 0.3) ** 2 : 0;

  // teaser letterbox on calm / intro / break blocks
  const lbOn = plan.look.letterbox && (b.kind === 'intro' || b.kind === 'break' || b.kind === 'calm' || b.kind === 'outro');
  const lb = lbOn ? 170 * prog(c.lt, 0, 0.8, EIO) : 0;

  return (
    <AbsoluteFill style={{ background: c.P.bg, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translate(${sx}px, ${sy}px) scale(${punch})` }}>
        {tr.slices ? (
          [0, 1, 2, 3, 4, 5].map((k) => {
            const off = (1 - prog(c.lt, 0, 0.3, EXPO)) * (rnd(b.seed, k) - 0.5) * 520;
            return (
              <AbsoluteFill key={k} style={{ clipPath: `inset(${(k * H) / 6}px 0 ${H - ((k + 1) * H) / 6}px 0)`, transform: `translateX(${off}px)` }}>
                {body}
              </AbsoluteFill>
            );
          })
        ) : (
          <AbsoluteFill style={tr.style}>{body}</AbsoluteFill>
        )}
        {tr.overlay}
      </AbsoluteFill>
      {muted ? <AbsoluteFill style={{ background: '#000', opacity: 0.82 }} /> : null}
      {dropFlash > 0 ? <AbsoluteFill style={{ background: c.P.acc, opacity: dropFlash * 0.75, mixBlendMode: 'screen' }} /> : null}
      {lb > 0.5 ? (
        <>
          <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: lb, background: '#000' }} />
          <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: lb, background: '#000' }} />
        </>
      ) : null}
      <AbsoluteFill style={{ pointerEvents: 'none', background: `radial-gradient(ellipse 80% 62% at 50% 50%, transparent 52%, rgba(0,0,0,${0.7 * plan.look.vignette}) 100%)` }} />
      <Grain f={f} amount={plan.look.grain} />
      <Audio src={staticFile(plan.song)} />
    </AbsoluteFill>
  );
};

export const clampFrames = (p: Plan) => Math.max(1, p.frames);
export { clamp01, INX };
