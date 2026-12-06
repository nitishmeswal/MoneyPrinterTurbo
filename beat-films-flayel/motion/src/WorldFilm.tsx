/* v2 engine: one composition per song, rendered by that song's own WORLD (worlds/*.tsx).
 *
 * v1 put every film through the same scene pool, so all 20 looked like one template. Here each film has a world:
 * its own renderer (canvas particles, 3D projection, SVG illustration, photo/VHS, op-art...), its own modes, its
 * own transitions and its own persistent layers. The engine only keeps the beat clock and the edit grammar:
 *   - the block (mode) under the playhead, its Ctx on the real beat grid (shared with v1, which synced well)
 *   - REAL two-sided transitions: the outgoing mode keeps running under the incoming one, and every transition is
 *     timed so its hit (cover peak or arrival) lands exactly on the block's downbeat
 *   - kick punch / impact shake scaled per world, pre-drop blackouts, grain + vignette
 */
import React, { useEffect, useMemo, useState } from 'react';
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame } from 'remotion';
import { BACK, Block, Ctx, EIO, EXPO, FPS, H, INOUT, Plan, W, beatPos, beatTime, clamp01, envAfter, mix, prog, rnd, sp, unpack } from './core';
import { font, fontsLoaded } from './fonts';
import { rgba } from './kit';
import { WORLDS } from './worlds';
import { Badge, SHARED } from './flayel';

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
  // the hook block is pre-rolled so its copy is already readable on frame 0
  const pre = bi === 0 ? 0.6 : 0;
  const k = x - b.a;
  const n = Math.max(1, Math.ceil((b.b - b.a) / b.rate - 1e-6));
  const steps = Array.from({ length: n }, (_, s) => beatTime(beats, b.a + s * b.rate) - t0);
  const lt = t - t0 + pre;
  const step = Math.max(0, Math.min(n - 1, Math.floor(k / b.rate + 1e-6)));
  const sch = plan.look.schemes[b.sch % plan.look.schemes.length];
  const e = (band: 'rms' | 'low' | 'mid' | 'high' | 'onset') => unpack(plan.env[band], f);
  return {
    f, t, lt, dur: t1 - t0, spb: (t1 - t0) / Math.max(1, b.b - b.a),
    k, i: Math.floor(k), ph: k - Math.floor(k), step, nSteps: n, stepT: t - t0 - steps[step] + (step === 0 ? pre : 0), steps,
    bar: Math.floor(Math.max(0, k) / 4), barK: Math.max(0, k) % 4,
    kick: (() => { const d = t - beatTime(beats, Math.floor(x)); return d < 0.3 ? (1 - d / 0.3) ** 2 : 0; })(),
    hit: envAfter(plan.hits, t, 0.25), imp: envAfter(plan.impacts, t, 0.35),
    e, spec: (j: number) => unpack(plan.env.spec[Math.max(0, Math.min(11, j))], f),
    specF: (j: number, fr: number) => unpack(plan.env.spec[Math.max(0, Math.min(11, j))], Math.max(0, fr)),
    tier: b.tier, kind: b.kind, rate: b.rate, copy: b.copy, seed: b.seed, P: sch,
    F: { d: font(plan.look.display), t: font(plan.look.text), m: font(plan.look.mono), x: font(plan.look.extra ?? plan.look.display) }, dk: plan.look.display,
    template: plan.template, title: plan.title, brand: plan.brand, upper: plan.look.upper ?? true,
    first: bi === 0, last: bi === plan.blocks.length - 1, uses: b.uses, bi, beats,
    at: (bx: number) => beatTime(beats, b.a + bx) - t0,
    x: b.x ?? {},
  };
};

// ------------------------------------------------------------------ transitions (two-sided)
type TR = { out?: React.CSSProperties; inn?: React.CSSProperties; showOut: boolean; showIn: boolean; over?: React.ReactNode };
/** fraction of the transition at which it HITS (lands on the downbeat): covers peak mid-way, moves arrive at the end */
const LAND: Record<string, number> = { cut: 0, flash: 0, ink: 0.5, tiles: 0.5, blinds: 0.5, static: 0.5, tracking: 0.5, shutter: 0.5, dissolve: 0.6, burn: 0.5 };
const TDUR: Record<string, number> = { cut: 0.01, flash: 0.01, slash: 0.8, iris: 1, ink: 1.2, tiles: 1.2, blinds: 1, push: 0.8, whip: 0.6, zoom: 0.8, static: 0.6, tracking: 0.8, tear: 1, goo: 1, panel: 0.8, drop: 0.9, shutter: 0.7, dissolve: 1.5, burn: 0.8 };

const transition = (kind: string, p: number, c: Ctx, seed: number): TR => {
  const P = c.P;
  const q = clamp01(p);
  const cover = (node: React.ReactNode): TR => ({ showOut: q < 0.5, showIn: q >= 0.5, over: node });
  const s = Math.sin(Math.PI * q);
  switch (kind) {
    case 'slash': {
      // a diagonal blade sweeps left -> right; the new mode is revealed behind its edge
      const e = EIO(q);
      const d = mix(-40, W + 0.7 * H + 40, e);
      const clip = `polygon(-10px -10px, ${d}px -10px, ${d - 0.7 * H}px ${H + 10}px, -10px ${H + 10}px)`;
      return { showOut: true, showIn: true, inn: { clipPath: clip }, over: q < 1 ? <div style={{ position: 'absolute', left: d, top: 0, width: 7, height: H * 1.23, background: P.acc, transformOrigin: '0 0', transform: 'rotate(35deg)', boxShadow: `0 0 34px 6px ${P.acc}` }} /> : undefined };
    }
    case 'iris': return { showOut: true, showIn: true, inn: { clipPath: `circle(${EIO(q) * 1200}px at 50% 50%)` } };
    case 'push': { const e = EIO(q); return { showOut: true, showIn: true, out: { transform: `translateY(${-e * H}px)` }, inn: { transform: `translateY(${(1 - e) * H}px)` } }; }
    case 'whip': {
      const e = EIO(q), dir = rnd(seed) > 0.5 ? 1 : -1, bl = s * 30;
      return { showOut: true, showIn: true, out: { transform: `translateX(${-e * W * dir}px)`, filter: `blur(${bl}px)` }, inn: { transform: `translateX(${(1 - e) * W * dir}px)`, filter: `blur(${bl}px)` } };
    }
    case 'zoom': { const e = EXPO(q); return { showOut: q < 0.9, showIn: true, out: { transform: `scale(${1 + e * 0.8})`, opacity: 1 - e }, inn: { transform: `scale(${mix(0.7, 1, e)})`, opacity: Math.min(1, e * 2) } }; }
    case 'tear': {
      const y = mix(H + 80, -80, INOUT(q));
      const pts = Array.from({ length: 23 }, (_, i) => `${(i / 22) * W}px ${y + (rnd(seed, i) - 0.5) * 70}px`);
      return { showOut: true, showIn: true, inn: { clipPath: `polygon(0px ${H}px, ${pts.join(', ')}, ${W}px ${H}px)`, filter: 'drop-shadow(0 -8px 10px rgba(0,0,0,0.35))' } };
    }
    case 'goo': {
      const y = mix(H + 140, -140, INOUT(q));
      const pts = Array.from({ length: 41 }, (_, i) => `${(i / 40) * W}px ${y + Math.sin(i * 0.6 + q * 9) * 60 * s}px`);
      return { showOut: true, showIn: true, inn: { clipPath: `polygon(0px ${H}px, ${pts.join(', ')}, ${W}px ${H}px)` } };
    }
    case 'panel': {
      const e = EXPO(q);
      return { showOut: true, showIn: true, out: { transform: `translateX(${-e * W * 0.35}px) rotate(${-e * 3}deg)`, filter: `brightness(${1 - e * 0.5})` }, inn: { transform: `translateX(${(1 - e) * W * 1.05}px) rotate(${(1 - e) * 6}deg)`, boxShadow: '-24px 0 0 #000' } };
    }
    case 'drop': { const v = sp(q * TDUR.drop * c.spb, { z: 0.45, f: 2.4 }); return { showOut: true, showIn: true, inn: { transform: `translateY(${(v - 1) * H}px)` } }; }
    case 'dissolve': return { showOut: true, showIn: true, inn: { opacity: INOUT(q) } };
    case 'ink': {
      const r = s * 1500;
      return cover(<svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}><defs><filter id={`ink${seed}`}><feTurbulence baseFrequency="0.012" numOctaves={3} seed={seed % 50} /><feDisplacementMap in="SourceGraphic" scale={160} /></filter></defs><circle cx={W * (0.3 + rnd(seed) * 0.4)} cy={H * (0.3 + rnd(seed, 1) * 0.4)} r={r} fill={P.ink === '#000000' ? P.acc : P.sub} filter={`url(#ink${seed})`} /></svg>);
    }
    case 'burn': {
      const r = s * 1500;
      return cover(<svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}><defs><filter id={`bn${seed}`}><feTurbulence baseFrequency="0.02" numOctaves={4} seed={seed % 50} /><feDisplacementMap in="SourceGraphic" scale={220} /></filter><radialGradient id={`bg${seed}`}><stop offset="0.86" stopColor="#000" /><stop offset="0.94" stopColor={P.acc} /><stop offset="1" stopColor="#ffd27a" /></radialGradient></defs><circle cx={W / 2} cy={H * 0.55} r={r} fill={`url(#bg${seed})`} filter={`url(#bn${seed})`} /></svg>);
    }
    case 'tiles': {
      const cols = 6, rows = 11, sz = W / cols;
      return cover(<>{Array.from({ length: cols * rows }, (_, i) => {
        const x = i % cols, y = Math.floor(i / cols);
        const d = (x + y) / (cols + rows);
        const v = clamp01(Math.sin(Math.PI * clamp01((q - d * 0.35) / 0.65)));
        return <div key={i} style={{ position: 'absolute', left: x * sz, top: y * sz * 0.98, width: sz, height: sz, background: (x + y) % 2 ? P.acc : P.ink, transform: `scale(${v * 1.02})` }} />;
      })}</>);
    }
    case 'blinds': {
      const n = 12, hh = H / n;
      return cover(<>{Array.from({ length: n }, (_, i) => {
        const v = clamp01(Math.sin(Math.PI * clamp01((q - (i / n) * 0.3) / 0.7)));
        return <div key={i} style={{ position: 'absolute', left: 0, top: i * hh, width: W, height: hh + 1, background: i % 2 ? P.acc : P.ink, transform: `scaleY(${v})` }} />;
      })}</>);
    }
    case 'shutter': return cover(<><div style={{ position: 'absolute', left: 0, top: 0, width: W, height: (H / 2) * s, background: '#050505' }} /><div style={{ position: 'absolute', left: 0, bottom: 0, width: W, height: (H / 2) * s, background: '#050505' }} /></>);
    case 'static':
    case 'tracking': {
      const fr = Math.floor(c.f);
      return cover(<AbsoluteFill style={{ opacity: s }}>
        <Img src={staticFile(`grain/g${fr % 8}.png`)} style={{ width: W, height: H, filter: 'contrast(3) grayscale(1)' }} />
        {Array.from({ length: 7 }, (_, i) => <div key={i} style={{ position: 'absolute', left: 0, top: rnd(fr, i) * H, width: W, height: 10 + rnd(fr, i + 9) * 90, background: i % 3 ? 'rgba(255,255,255,0.55)' : rgba(P.acc, 0.6), transform: `translateX(${(rnd(fr, i + 3) - 0.5) * 300}px)` }} />)}
      </AbsoluteFill>);
    }
    case 'flash': return { showOut: false, showIn: true };
    default: return { showOut: false, showIn: true };
  }
};

export const WorldFilm: React.FC<{ plan: Plan }> = ({ plan }) => {
  const [handle] = useState(() => delayRender('fonts'));
  const [ready, setReady] = useState(false);
  useEffect(() => {
    fontsLoaded.then(() => document.fonts.ready).then(() => {
      setReady(true);
      requestAnimationFrame(() => continueRender(handle));
    });
  }, [handle]);
  const f = useCurrentFrame();
  const t = f / FPS;
  const world = WORLDS[plan.world];
  const beats = plan.beats;
  const x = beatPos(beats, t);
  const bi = findBlock(plan.blocks, x);
  const mutes = useMemo(() => new Set(plan.mutes), [plan.mutes]);
  const b = plan.blocks[bi];
  const c = makeCtx(plan, bi, t, f);

  // which pair is transitioning: (bi -> bi+1) just before the next downbeat, or (bi-1 -> bi) just after this one
  let pair: [number, number] | null = null, p = 1;
  const span = (j: number) => {
    const bb = plan.blocks[j];
    const d = bb.tin === 'cut' || bb.tin === 'flash' ? 0 : Math.max(0.18, Math.min(0.8, (TDUR[bb.tin] ?? 0.8) * c.spb));
    return { d, land: LAND[bb.tin] ?? 1, t0: beatTime(beats, bb.a) };
  };
  if (bi + 1 < plan.blocks.length) {
    const s = span(bi + 1);
    if (s.d > 0 && t >= s.t0 - s.land * s.d) { pair = [bi, bi + 1]; p = (t - (s.t0 - s.land * s.d)) / s.d; }
  }
  if (!pair && bi > 0) {
    const s = span(bi);
    if (s.d > 0 && t < s.t0 + (1 - s.land) * s.d) { pair = [bi - 1, bi]; p = (t - (s.t0 - s.land * s.d)) / s.d; }
  }
  const view = (j: number) => {
    const bb = plan.blocks[j];
    const cc = j === bi ? c : makeCtx(plan, j, t, f);
    const S = world.modes[bb.scene] ?? SHARED[bb.scene] ?? Object.values(world.modes)[0];
    // Flayel: scenes mount only once fonts are ready (a remount aborted the first OffthreadVideo request)
    return <S key={`${j}`} c={cc} />;
  };
  let layer: React.ReactNode;
  if (pair) {
    const inc = plan.blocks[pair[1]];
    const ci = pair[1] === bi ? c : makeCtx(plan, pair[1], t, f);
    const tr = transition(inc.tin, p, ci, inc.seed);
    layer = (
      <>
        {tr.showOut ? <AbsoluteFill style={tr.out}>{view(pair[0])}</AbsoluteFill> : null}
        {tr.showIn ? <AbsoluteFill style={tr.inn}>{view(pair[1])}</AbsoluteFill> : null}
        {tr.over}
      </>
    );
  } else {
    // hard cuts still land: a short scale punch on the first frames
    const lt = c.lt;
    const pun = b.tin === 'cut' || b.tin === 'flash' ? mix(1.05, 1, prog(lt, 0, 0.16, EXPO)) : 1;
    layer = <AbsoluteFill style={{ transform: `scale(${pun})` }}>{view(bi)}</AbsoluteFill>;
  }

  const punchK = world.punch ?? 1;
  const punch = 1 + punchK * (KICK_AMT[b.tier] * c.kick + (b.tier >= 2 ? 0.01 * c.hit : 0));
  const shakeAmp = b.tier >= 2 ? (world.shake ?? 1) * 20 * c.imp * (b.tier === 3 ? 1.3 : 0.8) : 0;
  const sx = shakeAmp ? (rnd(f, 1) - 0.5) * 2 * shakeAmp : 0;
  const sy = shakeAmp ? (rnd(f, 2) - 0.5) * 2 * shakeAmp : 0;
  const muted = mutes.has(Math.floor(x)) && b.tier >= 1 && !c.last;
  const flash = b.tin === 'flash' && c.lt >= 0 && c.lt < 0.3 ? (1 - c.lt / 0.3) ** 2 : 0;
  const Back = world.Back, Front = world.Front;
  if (!ready) return <AbsoluteFill style={{ background: c.P.bg }} />;
  return (
    <AbsoluteFill style={{ background: c.P.bg, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translate(${sx}px, ${sy}px) scale(${punch})` }}>
        {Back ? <Back c={c} /> : null}
        {layer}
        {Front ? <Front c={c} /> : null}
      </AbsoluteFill>
      {muted ? <AbsoluteFill style={{ background: '#000', opacity: 0.8 }} /> : null}
      {flash > 0 ? <AbsoluteFill style={{ background: world.flash ?? c.P.acc, opacity: flash * 0.8, mixBlendMode: 'screen' }} /> : null}
      <AbsoluteFill style={{ pointerEvents: 'none', background: `radial-gradient(ellipse 80% 62% at 50% 50%, transparent 52%, rgba(0,0,0,${0.7 * plan.look.vignette}) 100%)` }} />
      {plan.look.grain > 0 ? (
        <AbsoluteFill style={{ mixBlendMode: 'overlay', opacity: plan.look.grain, pointerEvents: 'none' }}>
          <Img src={staticFile(`grain/g${f % 8}.png`)} style={{ width: W, height: H }} />
        </AbsoluteFill>
      ) : null}
      <Badge plan={plan} t={t} />
      <Audio src={staticFile(plan.song)} />
    </AbsoluteFill>
  );
};
void BACK; void H;
