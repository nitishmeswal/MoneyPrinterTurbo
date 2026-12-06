/* Information scenes (numbers, UI, product) — each still changes state per step.
 *  count      odometer: real carry (a digit only rolls when everything below it rolls over); slams per bar
 *  countdown  N..1, one numeral per step, a draining tick ring; the last step shows the reveal word
 *  redact     dossier: one line declassified per step (bar peels, highlighter sweeps), stamp on the last bar
 *  flap       split-flap board: one row re-flips per step, characters cascade before they settle
 *  cards      notifications drop in per step and push the stack down; "+N more" counter
 *  phone      phone UI: chart bars morph, toggles switch, metric climbs per step; feature callouts pop
 *  product    a 3D package turns to a new angle per step (bouncy), spec callouts, light sweep per bar
 *  speedo     gauge needle jumps per step, road dashes rush in perspective at the shown speed
 *  route      route map: the line draws to the next pin and arrives ON the step; city cards
 *  endcard    brand, line, CTA arriving one beat apart; fades out with the song
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { BOUNCE, Ctx, EIO, EXPO, H, INX, JELLY, SLAM, SNAPPY, SOFT, W, accent, clamp01, fit, mix, morphNum, prog, ring, rnd, sp, wave } from '../core';
import { Hud, Lines, Reveal, SceneFC, asp, fitD, pick, up } from './ui';

// ------------------------------------------------------------------ count
const parseNum = (s: string) => {
  const m = s.match(/^([^0-9]*)([0-9][0-9,\.]*)(.*)$/);
  if (!m) return { pre: '', n: 1000000, digits: 7, post: '', commas: true };
  const raw = m[2].replace(/,/g, '');
  return { pre: m[1], n: Math.round(parseFloat(raw)), digits: raw.split('.')[0].length, post: m[3], commas: m[2].includes(',') };
};
export const Count: SceneFC = ({ c }) => {
  const { pre, n, digits, post, commas } = parseNum(pick(c, 0));
  const N = c.nSteps;
  const v = Math.max(0, Math.min(n, morphNum(c.lt, c.steps, (s) => n * Math.pow((s + 1) / N, 1.6), SNAPPY)));
  const size = Math.min(300, 920 / ((digits + (commas ? Math.floor((digits - 1) / 3) * 0.45 : 0)) * 0.6 + (pre.length + post.length) * 0.4));
  const cols: React.ReactNode[] = [];
  for (let p = digits - 1; p >= 0; p--) {
    const P = Math.pow(10, p);
    const carry = p === 0 ? 0 : clamp01((v % P) - (P - 1));
    const d = p === 0 ? v % 10 : (Math.floor(v / P) % 10) + carry;
    const lead = v < P && p > 0;
    cols.push(
      <div key={p} style={{ height: size, overflow: 'hidden', width: size * 0.6, opacity: lead ? 0.16 : 1 }}>
        <div style={{ transform: `translateY(${-d * size}px)`, filter: p === 0 && c.stepT < 0.25 ? 'blur(1.5px)' : undefined }}>
          {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0].map((x, i) => <div key={i} style={{ height: size, lineHeight: `${size}px`, textAlign: 'center' }}>{x}</div>)}
        </div>
      </div>,
    );
    if (commas && p > 0 && p % 3 === 0) cols.push(<div key={`c${p}`} style={{ width: size * 0.27, opacity: lead ? 0.16 : 1 }}>,</div>);
  }
  const down = c.barK < 1;
  const slam = down ? 1 + 0.07 * ring(c.barK * c.spb, 2.5, 7) : 1;
  const label = up(c, accent(pick(c, 1 + c.bar)).text);
  const barT = c.at(c.bar * 4);
  return (
    <AbsoluteFill style={{ background: c.P.bg, alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ display: 'flex', alignItems: 'center', fontFamily: c.F.d, fontSize: size, color: c.P.ink, transform: `scale(${slam})`, fontVariantNumeric: 'tabular-nums', marginTop: -120 }}>
        {pre ? <span style={{ fontSize: size * 0.6, color: c.P.acc, marginRight: 10 }}>{pre}</span> : null}
        {cols}
        {post ? <span style={{ fontSize: size * 0.6, color: c.P.acc, marginLeft: 10 }}>{post}</span> : null}
      </div>
      <div style={{ width: 860 * prog(c.lt, barT, barT + 0.5), height: 12, background: c.P.acc, marginTop: 30 }} />
      <div style={{ marginTop: 50, height: 120, display: 'flex', justifyContent: 'center' }}>
        <Reveal key={c.bar} lt={c.lt} at={barT} text={label} style={{ fontFamily: c.F.t, fontWeight: 700, fontSize: Math.min(84, 900 / (label.length * 0.6)), color: c.P.ink, justifyContent: 'center' }} />
      </div>
      <Hud c={c} color={c.P.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ countdown
export const Countdown: SceneFC = ({ c }) => {
  const n = c.nSteps;
  const last = c.step === n - 1;
  const num = n - c.step;
  const p = c.first && c.step === 0 ? 1 : sp(c.stepT, SLAM);
  const left = 1 - c.lt / c.dur;
  const R = 400;
  const word = last ? up(c, accent(pick(c, 0)).text) : String(num);
  const size = last ? fitD(c, word, 900, 360) : fitD(c, String(Math.max(10, num)), 620, 560);
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        {Array.from({ length: 60 }, (_, j) => {
          const a = (j / 60) * Math.PI * 2 - Math.PI / 2;
          const lit = j / 60 < left;
          const r0 = R + 40, r1 = R + (j % 5 === 0 ? 100 : 70);
          return <line key={j} x1={540 + Math.cos(a) * r0} y1={900 + Math.sin(a) * r0} x2={540 + Math.cos(a) * r1} y2={900 + Math.sin(a) * r1} stroke={lit ? c.P.ink : c.P.ink} strokeOpacity={lit ? 0.9 : 0.12} strokeWidth={j % 5 === 0 ? 8 : 4} strokeLinecap="round" />;
        })}
        <circle cx={540} cy={900} r={R} fill="none" stroke={c.P.ink} strokeOpacity={0.12} strokeWidth={14} />
        <circle cx={540} cy={900} r={R} fill="none" stroke={c.P.acc} strokeWidth={14} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - left} transform="rotate(-90 540 900)" strokeLinecap="round" />
      </svg>
      {!last && c.step > 0 ? (
        <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', marginTop: -120 }}>
          <div style={{ fontFamily: c.F.d, fontSize: size, lineHeight: 1, color: 'transparent', WebkitTextStroke: `4px ${c.P.ink}`, opacity: 0.4 * (1 - prog(c.stepT, 0, 0.4)), transform: `scale(${1 + prog(c.stepT, 0, 0.4) * 0.5})` }}>{num + 1}</div>
        </AbsoluteFill>
      ) : null}
      <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', marginTop: -120 }}>
        <div style={{ fontFamily: c.F.d, fontSize: size, lineHeight: 1, color: last ? c.P.acc : c.P.ink, transform: `scale(${mix(1.5, 1, p)})`, opacity: clamp01(p * 3), fontVariantNumeric: 'tabular-nums' }}>{word}</div>
      </AbsoluteFill>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1420, textAlign: 'center', fontFamily: c.F.m, fontSize: 34, letterSpacing: 10, color: c.P.ink, opacity: 0.75 }}>{up(c, pick(c, 1))}</div>
      <Hud c={c} color={c.P.ink} right={`T-${String(Math.max(0, Math.ceil(c.dur - c.lt))).padStart(2, '0')}s`} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ redact
export const Redact: SceneFC = ({ c }) => {
  const header = up(c, pick(c, 0));
  const lines = c.copy.slice(1).filter((s) => !s.startsWith('!'));
  const stamp = (c.copy.find((s) => s.startsWith('!')) ?? '!CLASSIFIED').slice(1);
  const nbars = Math.max(1, Math.ceil(c.nSteps * c.rate / 4));
  const stampAt = c.at((nbars - 1) * 4);
  const sp1 = sp(c.lt - stampAt, SLAM);
  const paper = '#ece6d8';
  const inkc = '#151515';
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <div style={{ position: 'absolute', left: 80, top: 300, width: 920, height: 1240, background: paper, transform: `rotate(${-1.4 + wave(c.lt * 0.4) * 0.3}deg) translateY(${wave(c.lt * 0.3, 2) * 8}px)`, boxShadow: '0 40px 80px rgba(0,0,0,0.45)', padding: 70, boxSizing: 'border-box' }}>
        <div style={{ fontFamily: c.F.m, fontWeight: 700, fontSize: 34, color: inkc, letterSpacing: 4 }}>{header}</div>
        <div style={{ height: 4, background: inkc, margin: '26px 0 46px', width: 780 * prog(c.lt, 0, 0.6) }} />
        {lines.slice(0, 7).map((l, j) => {
          const T = up(c, l);
          const at = c.steps[j % c.nSteps] ?? 0;
          const shown = j < c.nSteps;
          const peel = shown ? prog(c.lt, at, at + 0.28, EIO) : 0;
          const hl = shown ? prog(c.lt, at + 0.15, at + 0.55, EXPO) : 0;
          const wpx = Math.min(780, T.length * 0.6 * 46);
          return (
            <div key={j} style={{ position: 'relative', height: 110, fontFamily: c.F.m, fontWeight: 500, fontSize: 46, color: inkc, lineHeight: '64px' }}>
              <div style={{ position: 'absolute', left: -8, top: 6, height: 54, width: (wpx + 16) * hl, background: c.P.acc, opacity: 0.55 }} />
              <span style={{ position: 'relative' }}>{T}</span>
              <div style={{ position: 'absolute', left: -6, top: 4, height: 60, width: wpx + 12, background: inkc, transformOrigin: '100% 50%', transform: `scaleX(${1 - peel})` }} />
            </div>
          );
        })}
      </div>
      {c.lt >= stampAt ? (
        <div style={{ position: 'absolute', left: 140, top: 1140, padding: '18px 40px', border: `10px solid ${c.P.acc}`, color: c.P.acc, fontFamily: c.F.d, fontSize: 130, letterSpacing: 6, transform: `rotate(-13deg) scale(${mix(2.6, 1, sp1)})`, opacity: clamp01(sp1 * 2) * 0.92, mixBlendMode: 'multiply' }}>
          {up(c, stamp)}
        </div>
      ) : null}
      <Hud c={c} color={c.P.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ flap
const GLYPHS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
export const Flap: SceneFC = ({ c }) => {
  const rows = Math.min(6, Math.max(3, c.copy.length));
  const cols = 10;
  const tw = 92, th = 132, gap = 8;
  const bw = cols * (tw + gap) - gap;
  const top = 960 - (rows * (th + gap)) / 2;
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <div style={{ position: 'absolute', left: (W - bw) / 2, top: top - 90, fontFamily: c.F.m, fontSize: 30, letterSpacing: 8, color: c.P.ink, opacity: 0.7 }}>{up(c, c.brand)} — {String(c.step + 1).padStart(2, '0')}</div>
      {Array.from({ length: rows }, (_, r) => {
        let s = -1;
        for (let x = r; x <= c.step; x += rows) s = x;
        const txt = s >= 0 ? up(c, accent(pick(c, s)).text).replace(/\|/g, ' ').padEnd(cols).slice(0, cols) : ''.padEnd(cols);
        const acc = s >= 0 && accent(pick(c, s)).acc;
        const at = s >= 0 ? c.steps[s] : 1e9;
        return Array.from({ length: cols }, (_, k) => {
          const settle = at + 0.06 + k * 0.035 + rnd(r, k) * 0.12;
          const spinning = c.lt >= at && c.lt < settle;
          const ch = spinning ? GLYPHS[Math.floor(rnd(c.f, r * 31 + k) * GLYPHS.length)] : txt[k];
          const sq = spinning ? Math.abs(Math.cos(c.f * 1.3 + k)) : 1;
          return (
            <div key={`${r}-${k}`} style={{ position: 'absolute', left: (W - bw) / 2 + k * (tw + gap), top: top + r * (th + gap), width: tw, height: th, background: c.P.ink, borderRadius: 8, overflow: 'hidden' }}>
              <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: c.F.d, fontSize: 104, color: acc && !spinning ? c.P.acc : c.P.bg, transform: `scaleY(${sq})` }}>{ch === ' ' ? '' : ch}</div>
              <div style={{ position: 'absolute', left: 0, right: 0, top: th / 2 - 1, height: 3, background: c.P.bg, opacity: 0.6 }} />
            </div>
          );
        });
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ cards
export const Cards: SceneFC = ({ c }) => {
  const shownN = c.step + 1;
  const items = Array.from({ length: shownN }, (_, s) => s).slice(-6);
  const time = `${(9 + Math.floor(c.lt / 60)) % 24}:${String(41 + Math.floor(c.lt) % 19).padStart(2, '0')}`;
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 120% 80% at 30% 20%, ${c.P.acc} 0%, ${c.P.bg} 62%)` }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 190, textAlign: 'center', fontFamily: c.F.d, fontSize: 190, color: c.P.ink, opacity: 0.92 }}>{time}</div>
      {items.map((s) => {
        const level = c.step - s;
        const at = c.steps[s];
        const pin = c.first && s === 0 ? 1 : sp(c.lt - at, SNAPPY);
        const pushT = level > 0 ? sp(c.lt - c.steps[s + 1], BOUNCE) : 0;
        const lv = level - 1 + pushT;
        const y = 520 + Math.max(0, lv) * 196 - (1 - pin) * 420;
        const sc = 1 - Math.max(0, lv) * 0.035;
        const parts = pick(c, s).split('|');
        const [app, title, body] = parts.length >= 3 ? parts : [c.brand, parts[0], parts[1] ?? ''];
        const shake = level === 0 ? (1 - clamp01(c.stepT / 0.25)) * Math.sin(c.lt * 90) * 8 : 0;
        return (
          <div key={s} style={{ position: 'absolute', left: 80, top: y, width: 920, height: 176, borderRadius: 40, background: 'rgba(250,248,244,0.94)', boxShadow: '0 20px 50px rgba(0,0,0,0.25)', transform: `translateX(${shake}px) scale(${sc})`, opacity: clamp01(pin * 2) * (level > 4 ? 1 - prog(c.lt, c.steps[s + 5] ?? 1e9, (c.steps[s + 5] ?? 1e9) + 0.3) : 1), display: 'flex', alignItems: 'center', padding: '0 36px', boxSizing: 'border-box', gap: 28, zIndex: 100 - level }}>
            <div style={{ width: 92, height: 92, borderRadius: 24, background: c.P.acc, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: c.F.d, fontSize: 52, color: c.P.bg }}>{app.trim()[0]?.toUpperCase()}</div>
            <div style={{ flex: 1, fontFamily: c.F.t, color: '#141414' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 26, opacity: 0.55, fontWeight: 500 }}><span>{app.toUpperCase()}</span><span>now</span></div>
              <div style={{ fontSize: 40, fontWeight: 800, marginTop: 4 }}>{title}</div>
              <div style={{ fontSize: 32, opacity: 0.75, fontWeight: 500 }}>{body}</div>
            </div>
          </div>
        );
      })}
      {shownN > 5 ? <div style={{ position: 'absolute', right: 80, top: 450, fontFamily: c.F.m, fontWeight: 700, fontSize: 32, color: c.P.ink, background: 'rgba(0,0,0,0.25)', padding: '8px 20px', borderRadius: 30 }}>+{shownN - 5} more</div> : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ phone
export const Phone: SceneFC = ({ c }) => {
  const ry = morphNum(c.lt, c.steps.filter((_, s) => s % Math.max(1, Math.round(4 / c.rate)) === 0), (s) => (s % 2 ? 14 : -14), BOUNCE);
  const px = 260, py = 400, pw = 560, ph = 1120;
  const bars = Array.from({ length: 7 }, (_, j) => morphNum(c.lt, c.steps, (s) => 0.2 + 0.8 * rnd(s * 7 + j, c.seed), BOUNCE));
  const metric = Math.round(morphNum(c.lt, c.steps, (s) => 1200 + s * 380 + rnd(s, 3) * 200, SNAPPY));
  const callouts = Array.from({ length: c.step + 1 }, (_, s) => s).slice(-3);
  const screen = '#fbfaf6';
  const ink = '#151515';
  return (
    <AbsoluteFill style={{ background: c.P.bg, perspective: 2000 }}>
      <div style={{ position: 'absolute', left: -200, top: 300, width: 1480, textAlign: 'center', fontFamily: c.F.d, fontSize: 340, color: c.P.ink, opacity: 0.07, whiteSpace: 'nowrap', transform: `translateX(${-c.lt * 40}px)` }}>{up(c, c.brand)} {up(c, c.brand)}</div>
      <div style={{ position: 'absolute', left: px, top: py + Math.sin(c.lt * 1.3) * 14, width: pw, height: ph, borderRadius: 86, background: '#0e0e0e', padding: 18, boxSizing: 'border-box', transform: `rotateY(${ry}deg) rotateX(6deg) scale(${1 + 0.012 * c.kick})`, boxShadow: '0 60px 120px rgba(0,0,0,0.45)' }}>
        <div style={{ width: '100%', height: '100%', borderRadius: 70, background: screen, overflow: 'hidden', position: 'relative', fontFamily: c.F.t, color: ink }}>
          <div style={{ position: 'absolute', left: 190, top: 18, width: 150, height: 40, borderRadius: 20, background: '#0e0e0e' }} />
          <div style={{ position: 'absolute', left: 40, top: 100, fontSize: 44, fontWeight: 800 }}>{c.brand}</div>
          <div style={{ position: 'absolute', right: 40, top: 96, width: 60, height: 60, borderRadius: 30, background: c.P.acc }} />
          <div style={{ position: 'absolute', left: 40, top: 200, fontSize: 26, opacity: 0.5, fontWeight: 500 }}>THIS WEEK</div>
          <div style={{ position: 'absolute', left: 40, top: 236, fontSize: 96, fontWeight: 800, fontVariantNumeric: 'tabular-nums' }}>{metric.toLocaleString('en-US')}</div>
          <div style={{ position: 'absolute', left: 40, top: 370, width: 444, height: 260, display: 'flex', alignItems: 'flex-end', gap: 16 }}>
            {bars.map((v, j) => <div key={j} style={{ flex: 1, height: `${Math.max(4, v * 100)}%`, borderRadius: 12, background: j === (c.step % 7) ? c.P.acc : '#d9d5cc' }} />)}
          </div>
          {[0, 1, 2].map((r) => {
            const on = (c.step + r) % 3 !== 0;
            const tg = sp(c.lt - c.steps[Math.max(0, c.step)], SNAPPY);
            const k = on ? (r === c.step % 3 ? tg : 1) : 0;
            return (
              <div key={r} style={{ position: 'absolute', left: 40, right: 40, top: 680 + r * 110, height: 90, borderRadius: 24, background: '#efece5', display: 'flex', alignItems: 'center', padding: '0 26px', justifyContent: 'space-between', fontSize: 30, fontWeight: 700 }}>
                <span>{up(c, accent(pick(c, r + 1)).text).replace(/\|/g, ' ').slice(0, 16)}</span>
                <div style={{ width: 84, height: 48, borderRadius: 24, background: k > 0.5 ? c.P.acc : '#cfcac0', position: 'relative' }}>
                  <div style={{ position: 'absolute', top: 5, left: 5 + 36 * k, width: 38, height: 38, borderRadius: 19, background: '#fff' }} />
                </div>
              </div>
            );
          })}
          <div style={{ position: 'absolute', left: 40, right: 40, bottom: 46, height: 100, borderRadius: 50, background: ink, color: screen, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 34, fontWeight: 800, transform: `scale(${1 + 0.04 * c.kick})` }}>{up(c, pick(c, 0)).replace(/\|/g, ' ').slice(0, 18)}</div>
        </div>
      </div>
      {callouts.map((s, j) => {
        const at = c.steps[s];
        const p = sp(c.lt - at, BOUNCE);
        const side = s % 2;
        const y = [560, 900, 1240, 760, 1100][s % 5];
        const { text } = accent(pick(c, s + 1));
        const label = up(c, text).replace(/\|/g, ' ');
        const x = side ? 640 : 60;
        return (
          <div key={s} style={{ position: 'absolute', left: x, top: y, width: 380, display: 'flex', justifyContent: side ? 'flex-end' : 'flex-start', opacity: clamp01(p * 2) * (j === 0 && callouts.length === 3 ? 1 - prog(c.lt, c.steps[s + 3] ?? 1e9, (c.steps[s + 3] ?? 1e9) + 0.25) : 1), transform: `scale(${mix(0.5, 1, p)})`, transformOrigin: side ? '100% 50%' : '0% 50%' }}>
            <div style={{ background: c.P.acc, color: c.P.bg, fontFamily: c.F.t, fontWeight: 800, fontSize: 34, padding: '18px 28px', borderRadius: 999, boxShadow: '0 16px 30px rgba(0,0,0,0.25)', whiteSpace: 'nowrap' }}>{label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ product
export const Product: SceneFC = ({ c }) => {
  const rot = morphNum(c.lt, c.steps, (s) => -28 + s * 72 + (s % 2 ? -10 : 10), BOUNCE);
  const tilt = -14 + wave(c.lt * 0.6) * 4;
  const bob = Math.sin(c.lt * 1.5) * 22 - c.kick * 12;
  const w = 500, h = 760, d = 250;
  const face = (bg: string, extra: React.CSSProperties, children?: React.ReactNode) => (
    <div style={{ position: 'absolute', left: '50%', top: '50%', background: bg, display: 'flex', alignItems: 'center', justifyContent: 'center', backfaceVisibility: 'hidden', ...extra }}>{children}</div>
  );
  const barT = c.at(c.bar * 4);
  const sweep = prog(c.lt, barT, barT + 0.6, EIO);
  const callouts = Array.from({ length: c.step + 1 }, (_, s) => s).slice(-2);
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 220, textAlign: 'center', fontFamily: c.F.d, fontSize: fitD(c, up(c, c.brand), 1000, 360), color: 'transparent', WebkitTextStroke: `3px ${c.P.ink}`, opacity: 0.35 }}>{up(c, c.brand)}</div>
      <div style={{ position: 'absolute', left: 540 - 260 * (1 - bob / 400), top: 1440, width: 520 * (1 - bob / 400), height: 70, borderRadius: '50%', background: 'rgba(0,0,0,0.35)', filter: 'blur(22px)' }} />
      <div style={{ position: 'absolute', left: 540, top: 960 + bob, perspective: 2200 }}>
        <div style={{ position: 'absolute', transformStyle: 'preserve-3d', transform: `rotateX(${tilt}deg) rotateY(${rot}deg)` }}>
          {face(c.P.acc, { width: w, height: h, marginLeft: -w / 2, marginTop: -h / 2, transform: `translateZ(${d / 2}px)` }, (
            <div style={{ position: 'relative', width: '100%', height: '100%', overflow: 'hidden' }}>
              <div style={{ position: 'absolute', left: 40, top: 40, fontFamily: c.F.m, fontSize: 24, letterSpacing: 4, color: c.P.bg }}>{up(c, pick(c, 0)).replace(/\|/g, ' ').slice(0, 20)}</div>
              <div style={{ position: 'absolute', left: 0, right: 0, top: 220, textAlign: 'center', fontFamily: c.F.d, fontSize: fitD(c, up(c, c.brand), 360, 160), color: c.P.bg, lineHeight: 1 }}>{up(c, c.brand)}</div>
              <div style={{ position: 'absolute', left: 40, right: 40, bottom: 50, height: 6, background: c.P.bg, opacity: 0.6 }} />
              <div style={{ position: 'absolute', top: 0, bottom: 0, width: 160, left: -200 + sweep * 800, background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.45), transparent)', transform: 'skewX(-18deg)' }} />
            </div>
          ))}
          {face(c.P.acc, { width: w, height: h, marginLeft: -w / 2, marginTop: -h / 2, transform: `rotateY(180deg) translateZ(${d / 2}px)`, filter: 'brightness(0.7)' })}
          {face(c.P.acc, { width: d, height: h, marginLeft: -d / 2, marginTop: -h / 2, transform: `rotateY(90deg) translateZ(${w / 2}px)`, filter: 'brightness(0.62)' }, <div style={{ transform: 'rotate(90deg)', fontFamily: c.F.d, fontSize: 70, color: c.P.bg, whiteSpace: 'nowrap' }}>{up(c, c.brand)}</div>)}
          {face(c.P.acc, { width: d, height: h, marginLeft: -d / 2, marginTop: -h / 2, transform: `rotateY(-90deg) translateZ(${w / 2}px)`, filter: 'brightness(0.8)' })}
          {face(c.P.acc, { width: w, height: d, marginLeft: -w / 2, marginTop: -d / 2, transform: `rotateX(90deg) translateZ(${h / 2}px)`, filter: 'brightness(1.12)' })}
          {face(c.P.acc, { width: w, height: d, marginLeft: -w / 2, marginTop: -d / 2, transform: `rotateX(-90deg) translateZ(${h / 2}px)`, filter: 'brightness(0.5)' })}
        </div>
      </div>
      {callouts.map((s) => {
        const p = sp(c.lt - c.steps[s], BOUNCE);
        const side = s % 2;
        const y = [620, 1180, 860, 1320][s % 4];
        const label = up(c, accent(pick(c, s + 1)).text).replace(/\|/g, ' ');
        const lineP = prog(c.lt, c.steps[s], c.steps[s] + 0.3);
        return (
          <React.Fragment key={s}>
            <div style={{ position: 'absolute', top: y + 34, left: side ? 700 : 260, width: 120 * lineP, height: 4, background: c.P.ink, transformOrigin: side ? '0 50%' : '100% 50%', transform: side ? undefined : 'scaleX(-1)' }} />
            <div style={{ position: 'absolute', top: y, left: side ? 600 : 60, width: 420, textAlign: side ? 'right' : 'left', opacity: clamp01(p * 2), transform: `translateY(${(1 - p) * 30}px)` }}>
              <span style={{ display: 'inline-block', fontFamily: c.F.t, fontWeight: 800, fontSize: 40, color: c.P.ink, background: c.P.bg, padding: '10px 4px' }}>{label}</span>
            </div>
          </React.Fragment>
        );
      })}
      <Hud c={c} color={c.P.ink} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ speedo
export const Speedo: SceneFC = ({ c }) => {
  const max = 240;
  const target = (s: number) => max * Math.min(0.98, 0.3 + 0.68 * Math.pow((s + 1) / c.nSteps, 0.8));
  const v = Math.max(0, morphNum(c.lt, c.steps, target, BOUNCE) + (c.e('low') - 0.5) * 6);
  const a0 = -210, a1 = 30;
  const ang = mix(a0, a1, clamp01(v / max));
  const cx = 540, cy = 840, R = 370;
  const pt = (a: number, r: number) => [cx + Math.cos((a * Math.PI) / 180) * r, cy + Math.sin((a * Math.PI) / 180) * r];
  const red = v > max * 0.82;
  const roadSpeed = v * 0.06;
  const label = up(c, accent(pick(c, c.bar)).text);
  const barT = c.at(c.bar * 4);
  return (
    <AbsoluteFill style={{ background: c.P.bg }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <polygon points={`470,1240 610,1240 1300,1920 -220,1920`} fill={c.P.ink} opacity={0.08} />
        {Array.from({ length: 9 }, (_, j) => {
          const z = ((j + c.lt * roadSpeed) % 9) / 9;
          const z2 = Math.min(1, z + 0.05);
          const y1 = 1240 + Math.pow(z, 2.2) * 680, y2 = 1240 + Math.pow(z2, 2.2) * 680;
          const w1 = 6 + z * 60, w2 = 6 + z2 * 60;
          return <polygon key={j} points={`${540 - w1 / 2},${y1} ${540 + w1 / 2},${y1} ${540 + w2 / 2},${y2} ${540 - w2 / 2},${y2}`} fill={c.P.acc} opacity={0.3 + z * 0.7} />;
        })}
        <line x1={0} y1={1240} x2={W} y2={1240} stroke={c.P.acc} strokeWidth={3} opacity={0.6} />
        {Array.from({ length: 25 }, (_, j) => {
          const a = mix(a0, a1, j / 24);
          const [x1, y1] = pt(a, R - (j % 2 ? 26 : 50));
          const [x2, y2] = pt(a, R);
          return <line key={j} x1={x1} y1={y1} x2={x2} y2={y2} stroke={j >= 20 ? c.P.acc : c.P.ink} strokeWidth={j % 2 ? 4 : 8} />;
        })}
        {Array.from({ length: 13 }, (_, j) => {
          const a = mix(a0, a1, j / 12);
          const [x, y] = pt(a, R - 96);
          return <text key={j} x={x} y={y + 12} textAnchor="middle" fontFamily={c.F.m} fontSize={30} fill={c.P.ink} opacity={0.6}>{j * 20}</text>;
        })}
        <path d={`M ${pt(a0, R + 30).join(' ')} A ${R + 30} ${R + 30} 0 ${ang - a0 > 180 ? 1 : 0} 1 ${pt(ang, R + 30).join(' ')}`} stroke={red && c.kick > 0.3 ? c.P.ink : c.P.acc} strokeWidth={18} fill="none" strokeLinecap="round" />
        <line x1={cx} y1={cy} x2={pt(ang, R - 30)[0]} y2={pt(ang, R - 30)[1]} stroke={c.P.acc} strokeWidth={10} strokeLinecap="round" />
        <circle cx={cx} cy={cy} r={34} fill={c.P.ink} />
      </svg>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 930, textAlign: 'center', fontFamily: c.F.d, fontSize: 200, color: c.P.ink, lineHeight: 1, fontVariantNumeric: 'tabular-nums' }}>{Math.round(v)}</div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1150, textAlign: 'center', fontFamily: c.F.m, fontSize: 32, letterSpacing: 10, color: c.P.ink, opacity: 0.65 }}>KM/H</div>
      <div style={{ position: 'absolute', left: 72, right: 72, top: 180, display: 'flex', justifyContent: 'center' }}>
        <Reveal key={c.bar} lt={c.lt} at={barT} text={label} style={{ fontFamily: c.F.d, fontSize: fitD(c, label, 900, 125), color: c.P.ink, justifyContent: 'center' }} />
      </div>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ route
export const Route: SceneFC = ({ c }) => {
  const n = c.nSteps;
  const pins = Array.from({ length: n + 1 }, (_, j) => ({ x: (j + c.seed) % 2 ? 760 + rnd(j, c.seed) * 110 : 210 + rnd(j, c.seed) * 110, y: 1300 - j * 430 }));
  const draw = (s: number) => {
    const at = c.steps[s];
    return prog(c.lt, at - c.spb * c.rate * 0.7, at, EIO);
  };
  const focus = morphNum(c.lt, c.steps, (s) => pins[s + 1].y, SOFT);
  const camY = 1050 - focus;
  return (
    <AbsoluteFill style={{ background: c.P.bg, overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translateY(${camY}px) rotate(-4deg) scale(1.08)` }}>
        {Array.from({ length: 30 }, (_, j) => (
          <div key={j} style={{ position: 'absolute', left: -200, right: -200, top: 1700 - j * 140, height: 2, background: c.P.ink, opacity: 0.07 }} />
        ))}
        {Array.from({ length: 10 }, (_, j) => (
          <div key={`v${j}`} style={{ position: 'absolute', top: -n * 500, bottom: -600, left: j * 140 - 60, width: 2, background: c.P.ink, opacity: 0.07 }} />
        ))}
        {Array.from({ length: n * 3 }, (_, j) => (
          <div key={`b${j}`} style={{ position: 'absolute', left: rnd(j, 7) * 900, top: 1500 - rnd(j, 8) * (n * 430 + 300), width: 120 + rnd(j, 9) * 260, height: 80 + rnd(j, 10) * 200, borderRadius: 30, background: c.P.ink, opacity: 0.05 }} />
        ))}
        <svg width={W} height={H} style={{ position: 'absolute', overflow: 'visible' }}>
          {pins.slice(1).map((p1, s) => {
            const p0 = pins[s];
            const q = draw(s);
            if (q <= 0) return null;
            return <line key={s} x1={p0.x} y1={p0.y} x2={mix(p0.x, p1.x, q)} y2={mix(p0.y, p1.y, q)} stroke={c.P.acc} strokeWidth={12} strokeLinecap="round" strokeDasharray="2 26" />;
          })}
        </svg>
        {pins.map((p, j) => {
          const at = j === 0 ? -1 : c.steps[j - 1];
          const s = j === 0 ? 1 : sp(c.lt - at, BOUNCE);
          if (c.lt < at) return null;
          const rip = j === 0 ? 1 : prog(c.lt, at, at + 0.7, EXPO);
          const city = up(c, accent(pick(c, j)).text).replace(/\|/g, ' ');
          const left = p.x > 540;
          return (
            <React.Fragment key={j}>
              <div style={{ position: 'absolute', left: p.x - 80 * rip, top: p.y - 80 * rip, width: 160 * rip, height: 160 * rip, borderRadius: '50%', border: `4px solid ${c.P.acc}`, opacity: 1 - rip }} />
              <div style={{ position: 'absolute', left: p.x - 26, top: p.y - 26, width: 52, height: 52, borderRadius: '50%', background: c.P.acc, border: `8px solid ${c.P.ink}`, boxSizing: 'border-box', transform: `scale(${s})` }} />
              <div style={{ position: 'absolute', top: p.y - 60, left: left ? 90 : p.x + 50, width: left ? p.x - 140 : 990 - p.x - 50, textAlign: left ? 'right' : 'left', opacity: clamp01(s * 2), transform: `translateX(${(1 - s) * (left ? 40 : -40)}px)` }}>
                <div style={{ fontFamily: c.F.m, fontSize: 26, letterSpacing: 5, color: c.P.ink, opacity: 0.6 }}>STOP {String(j + 1).padStart(2, '0')}</div>
                <div style={{ fontFamily: c.F.d, fontSize: fitD(c, city, left ? p.x - 140 : 940 - p.x, 120), color: c.P.ink, lineHeight: 1, whiteSpace: 'nowrap' }}>{city}</div>
              </div>
            </React.Fragment>
          );
        })}
      </AbsoluteFill>
      <Hud c={c} color={c.P.ink} right={`DAY ${String(c.step + 1).padStart(2, '0')}`} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ endcard
export const Endcard: SceneFC = ({ c }) => {
  const B = (x: number) => c.at(x);
  const fadeOut = 1 - prog(c.lt, c.dur - 2.2, c.dur - 0.2, (x) => x);
  const brand = up(c, c.brand);
  const ringR = 150;
  const ringText = `${brand} • `.repeat(Math.max(2, Math.ceil(40 / (brand.length + 3))));
  const p0 = sp(c.lt - B(0), JELLY);
  const cta = pick(c, 1);
  return (
    <AbsoluteFill style={{ background: c.P.bg, opacity: fadeOut }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <defs><path id={`rp${c.seed}`} d={`M ${540 - ringR} 620 a ${ringR} ${ringR} 0 1 1 ${ringR * 2} 0 a ${ringR} ${ringR} 0 1 1 ${-ringR * 2} 0`} /></defs>
        <g style={{ transformOrigin: '540px 620px', transform: `rotate(${c.lt * 24}deg) scale(${p0})` }}>
          <text fontFamily={c.F.m} fontSize={30} letterSpacing={6} fill={c.P.ink}><textPath href={`#rp${c.seed}`}>{ringText}</textPath></text>
        </g>
        <circle cx={540} cy={620} r={70 * p0 * (1 + 0.12 * c.kick)} fill={c.P.acc} />
      </svg>
      <div style={{ position: 'absolute', left: 60, right: 60, top: 860, display: 'flex', justifyContent: 'center' }}>
        <Reveal lt={c.lt} at={B(1)} text={brand} step={0.04} style={{ fontFamily: c.F.d, fontSize: fitD(c, brand, 880, 260), color: c.P.ink, lineHeight: 1, justifyContent: 'center' }} />
      </div>
      <div style={{ position: 'absolute', left: 80, right: 80, top: 1140, display: 'flex', justifyContent: 'center', textAlign: 'center' }}>
        <Reveal lt={c.lt} at={B(2)} by="word" step={0.07} text={up(c, accent(pick(c, 0)).text).replace(/\|/g, ' ')} style={{ fontFamily: c.F.t, fontWeight: 700, fontSize: 50, color: c.P.ink, opacity: 0.85, justifyContent: 'center' }} />
      </div>
      {cta ? (
        <div style={{ position: 'absolute', left: 0, right: 0, top: 1290, display: 'flex', justifyContent: 'center' }}>
          <div style={{ background: c.P.acc, color: c.P.bg, fontFamily: c.F.t, fontWeight: 800, fontSize: 44, padding: '26px 60px', borderRadius: 999, transform: `scale(${sp(c.lt - B(3), BOUNCE) * (1 + 0.03 * c.kick)})` }}>{up(c, cta)}</div>
        </div>
      ) : null}
      {c.copy[2] ? <div style={{ position: 'absolute', left: 0, right: 0, top: 1460, textAlign: 'center', fontFamily: c.F.m, fontSize: 32, letterSpacing: 4, color: c.P.ink, opacity: 0.65 * prog(c.lt, B(4), B(5)) }}>{c.copy[2]}</div> : null}
    </AbsoluteFill>
  );
};

export { EXPO, INX, SLAM, Lines };
