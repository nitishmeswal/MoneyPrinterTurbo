/* Typography scenes. Every one advances one state per step (c.step), landing ON the beat.
 *  slam     one word per step, slammed from 160% with a stiff spring, background inverts each step
 *  stack    editorial lines stack up the Swiss grid, one per step; a panel wipe turns the page every 4
 *  quote    caption-style: one word per step, the live word boxed in the accent (viral captions)
 *  jelly    letters fall and land one per step (squash + stretch, sympathetic wobble), then the word jumps
 *  flip     split-flap page: the top half flips down and lands exactly on the step
 *  marquee  giant rows scroll in alternate directions and JUMP on every beat; one row fills per step
 *  glitch   the word tears into slices + colour offsets on each step, scanlines, block noise
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { BOUNCE, Ctx, EXPO, H, INX, SLAM, SNAPPY, W, accent, clamp01, isIndic, mix, prog, ring, rnd, sp, textW } from '../core';
import { Hud, Lines, Reveal, SceneFC, asp, fitD, pick, tf, up } from './ui';

const enter = (c: Ctx, s: typeof SLAM = SLAM) => (c.first && c.step === 0 ? 1 : sp(c.stepT, s));

export const Slam: SceneFC = ({ c }) => {
  const { text, acc } = accent(pick(c, c.step));
  const inv = (c.step + c.seed) % 2 === 1;
  const bg = inv ? c.P.ink : c.P.bg;
  const fg = inv ? c.P.bg : c.P.ink;
  const p = enter(c);
  const dir = c.step % 2 ? 1 : -1;
  const T = up(c, text);
  const size = fitD(c, T, 960, 460);
  const blur = Math.max(0, (1 - Math.min(1, p)) * 22);
  const prev = c.step > 0 ? up(c, accent(pick(c, c.step - 1)).text) : '';
  const g = prog(c.stepT, 0, 0.5);
  return (
    <AbsoluteFill style={{ background: bg, alignItems: 'center', justifyContent: 'center' }}>
      {c.tier >= 2 && prev && g < 1 ? (
        <div style={{ position: 'absolute', fontFamily: c.F.d, fontSize: fitD(c, prev, 960, 460), lineHeight: 0.88, color: 'transparent', WebkitTextStroke: `3px ${fg}`, opacity: 0.35 * (1 - g), transform: `scale(${1 + g * 0.6})`, textAlign: 'center' }}>
          <Lines s={prev} />
        </div>
      ) : null}
      <div style={{ fontFamily: c.F.d, fontSize: size, lineHeight: 0.88, color: acc ? c.P.acc : fg, textAlign: 'center', transform: `scale(${mix(1.6, 1, p)}) rotate(${(1 - p) * 5 * dir}deg)`, filter: blur > 0.5 ? `blur(${blur}px)` : undefined, letterSpacing: -1 }}>
        <Lines s={T} />
      </div>
      <div style={{ position: 'absolute', left: 72, right: 72, top: 1560, height: 4, background: fg, opacity: 0.15 }} />
      <div style={{ position: 'absolute', left: 72, top: 1560, height: 4, width: 936 * clamp01(c.lt / c.dur), background: c.P.acc }} />
      <Hud c={c} color={fg} />
    </AbsoluteFill>
  );
};

export const Stack: SceneFC = ({ c }) => {
  const per = 4;
  const page = Math.floor(c.step / per);
  const first = page * per;
  const pageT = c.steps[first];
  const wipe = page > 0 ? prog(c.lt, pageT - 0.18, pageT + 0.12, INX) : 1;
  const items: React.ReactNode[] = [];
  let y = 330;
  for (let s = first; s <= c.step && s < first + per; s++) {
    const j = s - first;
    const { text, acc } = accent(pick(c, s));
    const T = up(c, text);
    const big = j % 2 === 0;
    const size = big ? fitD(c, T, 940, 250, 90) : 64;
    items.push(
      <div key={s} style={{ position: 'absolute', left: 72, top: y, width: 940, display: 'flex', alignItems: 'baseline', gap: 26 }}>
        {!big ? <span style={{ fontFamily: c.F.m, fontSize: 30, color: c.P.acc, letterSpacing: 3 }}>{String(s + 1).padStart(2, '0')}</span> : null}
        <Reveal lt={c.lt} at={c.steps[s]} text={T} step={big ? 0.03 : 0.012} style={{ fontFamily: big ? c.F.d : c.F.t, fontSize: size, lineHeight: 0.95, color: acc ? c.P.acc : c.P.ink, fontWeight: big ? undefined : 700 }} />
      </div>,
    );
    y += big ? size * 1.02 + 30 : 120;
  }
  const circ = sp(c.lt - pageT, BOUNCE);
  const cx = [760, 220, 860, 400][page % 4];
  const cy = [1450, 1520, 1380, 1560][page % 4];
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      {[0, 1, 2, 3, 4, 5, 6].map((k) => (
        <div key={k} style={{ position: 'absolute', left: 72 + k * 156, top: 0, width: 1, height: H * prog(c.lt, k * 0.04, 0.6 + k * 0.04), background: c.P.ink, opacity: 0.1 }} />
      ))}
      <div style={{ position: 'absolute', left: cx - 110, top: cy - 110, width: 220, height: 220, borderRadius: '50%', background: c.P.acc, transform: `scale(${circ * (1 + 0.08 * c.kick)})` }} />
      {items}
      {wipe < 1 ? <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: H * (1 - Math.abs(wipe * 2 - 1)), top: wipe < 0.5 ? undefined : 0, background: c.P.ink }} /> : null}
      <Hud c={c} color={c.P.ink} />
    </AbsoluteFill>
  );
};

/** caption-style words. copy = sentences; each word takes a step, plus one rest step per sentence */
export const Quote: SceneFC = ({ c }) => {
  let s = c.step;
  let si = 0;
  let words = pick(c, 0).split(' ');
  for (let guard = 0; guard < 400; guard++) {
    words = pick(c, si).split(' ');
    if (s < words.length + 1) break;
    s -= words.length + 1;
    si++;
  }
  const start = c.step - s; // step index where this sentence began
  const shown = Math.min(words.length, s + 1);
  const lines: { w: string; idx: number }[][] = [[]];
  let len = 0;
  words.forEach((w, idx) => {
    if (len + w.length > 11 && lines[lines.length - 1].length) { lines.push([]); len = 0; }
    lines[lines.length - 1].push({ w, idx });
    len += w.length + 1;
  });
  const widest = Math.max(1, ...lines.map((l) => textW(up(c, l.map((x) => x.w.replace(/\*/g, '')).join(' ')), c.F.d)));
  const size = Math.min(c.upper ? 150 : 190, (900 * 100) / (widest * 1.12));
  const top = 960 - (lines.length * size * 1.12) / 2;
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <div style={{ position: 'absolute', left: 60, top: 300, fontFamily: c.F.d, fontSize: 420, lineHeight: 1, color: c.P.acc, opacity: 0.18 }}>“</div>
      {lines.map((l, li) => (
        <div key={li} style={{ position: 'absolute', left: 0, right: 0, top: top + li * size * 1.12, display: 'flex', justifyContent: 'center', gap: size * 0.28 }}>
          {l.map(({ w, idx }) => {
            if (idx >= shown) return <span key={idx} style={{ fontFamily: c.F.d, fontSize: size, opacity: 0 }}>{up(c, w)}</span>;
            const at = c.steps[start + idx] ?? 0;
            const p = c.first && start + idx === 0 ? 1 : sp(c.lt - at, SNAPPY);
            const live = idx === shown - 1 && s < words.length;
            const { text, acc } = accent(w);
            return (
              <span key={idx} style={{ position: 'relative', display: 'inline-block', fontFamily: c.F.d, fontSize: size, lineHeight: 1, color: live ? c.P.bg : acc ? c.P.acc : c.P.ink, transform: `translateY(${(1 - p) * 40}px) scale(${mix(0.7, 1, p)})`, opacity: clamp01(p * 2), textShadow: live ? 'none' : '0 6px 0 rgba(0,0,0,0.18)' }}>
                {live ? <span style={{ position: 'absolute', left: -14, right: -14, top: -4, bottom: -2, background: c.P.acc, borderRadius: 14, zIndex: -1, transform: `scaleX(${sp(c.lt - at, BOUNCE)})` }} /> : null}
                {up(c, text)}
              </span>
            );
          })}
        </div>
      ))}
      <div style={{ position: 'absolute', left: 72, top: 1580, fontFamily: c.F.m, fontSize: 28, color: c.P.ink, opacity: 0.55, letterSpacing: 4 }}>{c.brand.toUpperCase()}</div>
    </AbsoluteFill>
  );
};

/** letters land one per step; after each word, one step where the whole word crouches + jumps */
export const Jelly: SceneFC = ({ c }) => {
  let s = c.step;
  let wi = 0;
  let word = up(c, pick(c, 0)).replace(/\|/g, ' ');
  for (let guard = 0; guard < 200; guard++) {
    word = up(c, accent(pick(c, wi)).text).replace(/\|/g, ' ');
    if (s < word.length + 1) break;
    s -= word.length + 1;
    wi++;
  }
  const start = c.step - s;
  const chars = isIndic(word) ? word.split(' ') : [...word];
  const n = chars.length;
  const size = fitD(c, word, 940, 300, 80);
  const cw = (textW(word, c.F.d) / Math.max(1, n) / 100) * size * 1.04;
  const base = 1180;
  const fall = Math.min(0.42, c.spb * c.rate * 0.7);
  const landT = (j: number) => c.steps[start + j] ?? 1e9;
  const jumpAt = c.steps[start + n] ?? 1e9;
  const jumpEnd = c.steps[start + n + 1] ?? jumpAt + c.spb * c.rate;
  const jp = prog(c.lt, jumpAt, jumpEnd, (x) => x);
  const jumpY = c.lt >= jumpAt ? -Math.sin(Math.PI * jp) * 320 : 0;
  const crouch = c.lt >= jumpAt ? Math.max(0, 1 - jp * 6) * 0.25 : 0;
  let lastLand = -1;
  for (let j = 0; j < n; j++) if (landT(j) <= c.lt) lastLand = j;
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {(() => {
          const lx = lastLand >= 0 ? 540 + (lastLand - (n - 1) / 2) * cw : 540;
          const dip = lastLand >= 0 ? 26 * Math.max(0, ring(c.lt - landT(lastLand), 3, 6)) : 0;
          return <path d={`M60 ${base + 14} Q ${lx} ${base + 14 + dip * 2} 1020 ${base + 14}`} stroke={c.P.ink} strokeWidth={5} fill="none" opacity={0.6} />;
        })()}
      </svg>
      {chars.map((ch, j) => {
        const lt = landT(j);
        if (c.lt < lt - fall) return null;
        const x = 540 + (j - (n - 1) / 2) * cw;
        let y = 0, sx = 1, sy = 1, sk = 0;
        if (c.lt < lt) {
          const p = (c.lt - (lt - fall)) / fall;
          y = -1100 * (1 - INX(p));
          sy = 1.28; sx = 0.82;
        } else {
          const tau = c.lt - lt;
          const sq = 0.38 * ring(tau, 2.6, 4.2);
          let sym = 0;
          for (let m = j + 1; m < n; m++) if (landT(m) <= c.lt) sym += 0.08 * ring(c.lt - landT(m), 3, 6) * Math.exp(-0.6 * (m - j));
          sy = 1 - sq - sym - crouch;
          sx = 1 / Math.max(0.4, sy);
          sk = 8 * ring(tau, 1.8, 3.5) * (j % 2 ? 1 : -1);
          y = jumpY;
        }
        const hot = c.lt >= lt && c.lt - lt < 0.22;
        return (
          <div key={j} style={{ position: 'absolute', left: x - cw / 2, width: cw, top: base - size * 0.86, textAlign: 'center', fontFamily: c.F.d, fontSize: size, lineHeight: 1, color: hot ? c.P.acc : c.P.ink, transformOrigin: '50% 100%', transform: `translateY(${y}px) scale(${sx}, ${sy}) skewX(${sk}deg)` }}>
            {ch}
          </div>
        );
      })}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1330, textAlign: 'center', fontFamily: c.F.m, fontSize: 30, letterSpacing: 8, color: c.P.ink, opacity: 0.55 }}>{c.brand.toUpperCase()}</div>
    </AbsoluteFill>
  );
};

const FlipPage: React.FC<{ c: Ctx; p: number }> = ({ c, p }) => {
  const combos = [[c.P.bg, c.P.ink], [c.P.acc, c.P.bg], [c.P.ink, c.P.bg], [c.P.sub, c.P.ink]];
  const [bg, fg] = combos[(p + c.seed) % combos.length];
  const { text, acc } = accent(pick(c, p));
  const T = up(c, text);
  return (
    <AbsoluteFill style={{ background: bg, alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ fontFamily: c.F.d, fontSize: fitD(c, T, 940, 520), lineHeight: 0.86, color: acc && bg !== c.P.acc ? c.P.acc : fg, textAlign: 'center' }}>
        <Lines s={T} />
      </div>
      <div style={{ position: 'absolute', left: 72, top: 1580, fontFamily: c.F.m, fontSize: 28, letterSpacing: 5, color: fg, opacity: 0.6 }}>{String(p + 1).padStart(2, '0')}</div>
    </AbsoluteFill>
  );
};
const half = (top: boolean): React.CSSProperties => ({ clipPath: top ? 'inset(0 0 50% 0)' : 'inset(50% 0 0 0)' });

export const Flip: SceneFC = ({ c }) => {
  const flipDur = Math.min(0.34, c.spb * c.rate * 0.6);
  const next = c.step + 1;
  const flipping = next < c.nSteps && c.lt > c.steps[next] - flipDur;
  const cur = c.step;
  const bounce = 7 * ring(c.stepT, 3.2, 6);
  if (!flipping) {
    return (
      <AbsoluteFill style={{ perspective: 2400, background: '#000' }}>
        <AbsoluteFill style={half(true)}><FlipPage c={c} p={cur} /></AbsoluteFill>
        <AbsoluteFill style={{ ...half(false), transformOrigin: '50% 50%', transform: `rotateX(${c.step > 0 ? bounce : 0}deg)` }}><FlipPage c={c} p={cur} /></AbsoluteFill>
        <div style={{ position: 'absolute', left: 0, right: 0, top: H / 2 - 2, height: 4, background: 'rgba(0,0,0,0.35)' }} />
      </AbsoluteFill>
    );
  }
  const p = INX(clamp01((c.lt - (c.steps[next] - flipDur)) / flipDur));
  const a = p * 180;
  const shade = Math.sin((a * Math.PI) / 180) * 0.45;
  return (
    <AbsoluteFill style={{ perspective: 2400, background: '#000' }}>
      <AbsoluteFill style={half(true)}><FlipPage c={c} p={next} /></AbsoluteFill>
      <AbsoluteFill style={half(false)}><FlipPage c={c} p={cur} /></AbsoluteFill>
      <AbsoluteFill style={{ background: '#000', opacity: shade * 0.6, clipPath: 'inset(50% 0 0 0)' }} />
      {a <= 90 ? (
        <AbsoluteFill style={{ ...half(true), transformOrigin: '50% 50%', transform: `rotateX(${-a}deg)` }}>
          <FlipPage c={c} p={cur} />
          <AbsoluteFill style={{ background: '#000', opacity: shade }} />
        </AbsoluteFill>
      ) : (
        <AbsoluteFill style={{ ...half(false), transformOrigin: '50% 50%', transform: `rotateX(${180 - a}deg)` }}>
          <FlipPage c={c} p={next} />
          <AbsoluteFill style={{ background: '#fff', opacity: shade * 0.25 }} />
        </AbsoluteFill>
      )}
      <div style={{ position: 'absolute', left: 0, right: 0, top: H / 2 - 2, height: 4, background: 'rgba(0,0,0,0.35)' }} />
    </AbsoluteFill>
  );
};

export const Marquee: SceneFC = ({ c }) => {
  const rows = 7;
  const words = c.copy.length ? c.copy.map((s) => up(c, accent(s).text).replace(/\|/g, ' ')) : [c.title];
  const size = 236;
  const tilt = c.seed % 2 ? -9 : 7;
  const v = 120 + 70 * c.tier;
  const jump = 150 + 40 * c.tier;
  const beatsPassed = Math.floor(Math.max(0, c.k));
  const stepPos = beatsPassed + sp(c.ph * c.spb, SNAPPY);
  return (
    <AbsoluteFill style={{ background: c.P.bg, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `rotate(${tilt}deg) scale(1.32)` }}>
        {Array.from({ length: rows }, (_, r) => {
          const dir = r % 2 ? 1 : -1;
          const x = dir * (v * c.lt + jump * stepPos) - (dir > 0 ? 9000 : 600);
          const filled = r === c.step % rows;
          const s = Array.from({ length: 16 }, (_, k) => words[(k + r) % words.length]).join('  •  ');
          return (
            <div key={r} style={{ position: 'absolute', top: r * (H / rows) - 10, left: 0, whiteSpace: 'nowrap', transform: `translateX(${x}px)`, fontFamily: c.F.d, fontSize: size, lineHeight: 1, color: filled ? c.P.acc : 'transparent', WebkitTextStroke: filled ? undefined : `3px ${c.P.ink}`, opacity: filled ? 1 : 0.85 }}>
              {s}
            </div>
          );
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Glitch: SceneFC = ({ c }) => {
  const { text } = accent(pick(c, c.step));
  const T = up(c, text);
  const size = fitD(c, T, 960, 420);
  const p = c.first && c.step === 0 ? 1 : prog(c.stepT, 0, 0.22, EXPO);
  const micro = c.tier >= 3 && c.ph > 0.5 && c.ph < 0.58 ? 0.6 : 0;
  const amt = Math.max(1 - p, micro);
  const word = (color: string, dx: number, extra?: React.CSSProperties) => (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', transform: `translateX(${dx}px)`, ...extra }}>
      <div style={{ fontFamily: c.F.d, fontSize: size, lineHeight: 0.88, color, textAlign: 'center' }}><Lines s={T} /></div>
    </AbsoluteFill>
  );
  const bands = 9;
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      {[0, 1, 2, 3, 4, 5, 6, 7].map((r) => (
        <div key={r} style={{ position: 'absolute', top: r * 250 - 40, left: -400, whiteSpace: 'nowrap', fontFamily: c.F.d, fontSize: 230, lineHeight: 1, color: 'transparent', WebkitTextStroke: `2px ${c.P.ink}`, opacity: 0.07, transform: `translateX(${((r % 2 ? 1 : -1) * (c.lt * 50 + c.step * 90)) % 800}px)` }}>
          {Array.from({ length: 8 }, () => T.replace(/\|/g, ' ')).join('  ')}
        </div>
      ))}
      <div style={{ position: 'absolute', left: 0, top: 300 + rnd(c.step, c.seed) * 1300, width: W * (0.3 + 0.7 * rnd(c.step, 3)), height: 18, background: c.P.acc, opacity: 0.9 }} />
      {amt > 0.02 ? word(c.P.acc, -26 * amt, { mixBlendMode: 'screen', opacity: 0.9 }) : null}
      {amt > 0.02 ? word(c.P.sub, 22 * amt, { mixBlendMode: 'screen', opacity: 0.9 }) : null}
      {amt > 0.02
        ? Array.from({ length: bands }, (_, k) => (
            <AbsoluteFill key={k} style={{ clipPath: `inset(${(k * H) / bands}px 0 ${H - ((k + 1) * H) / bands}px 0)` }}>
              {word(c.P.ink, (rnd(c.step * 13 + k, c.seed) - 0.5) * 260 * amt)}
            </AbsoluteFill>
          ))
        : word(c.P.ink, 0)}
      {amt > 0.05
        ? Array.from({ length: 6 }, (_, k) => (
            <div key={k} style={{ position: 'absolute', left: rnd(k, c.f) * 900, top: rnd(k + 9, c.f) * 1700, width: 60 + rnd(k + 3, c.step) * 300, height: 10 + rnd(k + 5, c.step) * 50, background: k % 2 ? c.P.acc : c.P.ink, opacity: 0.85 }} />
          ))
        : null}
      <AbsoluteFill style={{ background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.16) 0 2px, transparent 2px 6px)', opacity: 0.6 + 0.4 * c.kick }} />
      <div style={{ position: 'absolute', left: 72, top: 1580, fontFamily: c.F.m, fontSize: 28, letterSpacing: 4, color: c.P.ink, opacity: 0.6 }}>
        ERR_0x{((c.step * 2654435761 + c.seed) >>> 0).toString(16).slice(0, 4).toUpperCase()} · {c.brand.toUpperCase()}
      </div>
    </AbsoluteFill>
  );
};
