/* 01 · EMBER — Blood Sweat & Tears. A war-epic world: drifting smoke and rising embers that never stop (they live
 * under every mode), Cinzel carved out of the dark, blade cuts, war banners, a marching spear line, fire on the drops. */
import React from 'react';
import { Ctx, EIO, EXPO, SLAM, SNAPPY, SOFT, mix, prog, sp } from '../core';
import { AbsoluteFill, Cv, H, Img, N3, Txt, W, at, bump, center, cp, prop, range, rgba, rnd } from '../kit';
import type { World } from './types';

// ---------------------------------------------------------------- persistent smoke + embers
const Back: World['Back'] = ({ c }) => {
  const energy = c.e('rms');
  return (
    <>
      <Cv scale={0.35} draw={(g) => {
        g.fillStyle = c.P.bg;
        g.fillRect(0, 0, W, H);
        // smoke: big soft puffs advected by noise
        for (let i = 0; i < 26; i++) {
          const nx = N3(i * 0.37, 0, c.t * 0.05), ny = N3(0, i * 0.41, c.t * 0.05 + 9);
          const x = W * (0.5 + nx * 0.7), y = H * (0.62 + ny * 0.45) - ((c.t * 18 + i * 97) % 500);
          const r = 260 + 180 * rnd(i, 3);
          const gr = g.createRadialGradient(x, y, 0, x, y, r);
          gr.addColorStop(0, rgba(i % 5 === 0 ? c.P.acc : c.P.sub, 0.16 + 0.12 * energy));
          gr.addColorStop(1, rgba(c.P.sub, 0));
          g.fillStyle = gr;
          g.fillRect(x - r, y - r, r * 2, r * 2);
        }
        // ground glow
        const gg = g.createLinearGradient(0, H, 0, H * 0.55);
        gg.addColorStop(0, rgba(c.P.acc, 0.35 + 0.35 * c.e('low')));
        gg.addColorStop(1, rgba(c.P.acc, 0));
        g.fillStyle = gg;
        g.fillRect(0, H * 0.55, W, H * 0.45);
      }} />
      <Cv draw={(g) => {
        g.globalCompositeOperation = 'lighter';
        const n = 70 + c.tier * 40;
        for (let i = 0; i < n; i++) {
          const sp0 = 70 + 160 * rnd(i, 1) + 120 * c.tier;
          const life = (c.t * sp0 + rnd(i, 2) * (H + 300)) % (H + 300);
          const y = H + 100 - life;
          const x = W * rnd(i, 3) + N3(i, c.t * 0.4, 1) * 120 + Math.sin(c.t * 2 + i) * 14;
          const a = Math.min(1, life / 300) * (1 - life / (H + 300));
          const r = 1.5 + 3.2 * rnd(i, 4) * (1 + c.kick * 0.6);
          g.fillStyle = rgba('#ff8a2a', a * 0.25);
          g.beginPath(); g.arc(x, y, r * 4, 0, 7); g.fill();
          g.fillStyle = rgba('#ffd28a', a);
          g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
        }
      }} />
    </>
  );
};

const carve = (c: Ctx, tau: number) => ({ filter: `blur(${Math.max(0, 18 * (1 - prog(tau, 0, 0.5, EXPO)))}px)`, opacity: prog(tau, 0, 0.35) });

// ---------------------------------------------------------------- smoke: lines carved out of the smoke, history stacks above
const smoke: World['modes'][string] = ({ c }) => {
  const k = c.step;
  return (
    <AbsoluteFill style={{ ...center, justifyContent: 'flex-end', paddingBottom: 520 }}>
      {range(Math.min(k, 3)).map((j) => {
        const w = cp(at(c.copy, k - 3 + j + (k < 3 ? 3 - k : 0)));
        return <div key={j} style={{ opacity: 0.18 + j * 0.12, marginBottom: 18 }}><Txt s={w.s} fam={c.F.d} weight={700} width={700} max={70} color={c.P.ink} ls={0.18} /></div>;
      })}
      {(() => {
        const w = cp(at(c.copy, k));
        const big = k % 2 === 0;
        return (
          <div style={{ ...carve(c, c.stepT), letterSpacing: 0 }}>
            <Txt s={w.s} fam={big ? c.F.d : c.F.t} weight={big ? 900 : 400} width={big ? 940 : 900} max={big ? 260 : 130} color={w.acc ? c.P.acc : c.P.ink} ls={mix(0.4, big ? 0.04 : 0.02, prog(c.stepT, 0, 0.9, EXPO))} />
          </div>
        );
      })()}
      <div style={{ width: 720 * prog(c.stepT, 0.1, 0.8, EXPO), height: 3, background: c.P.acc, marginTop: 40, boxShadow: `0 0 20px ${c.P.acc}` }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- banner: war banners unfurl one per state
const Banner: React.FC<{ c: Ctx; x: number; w: number; h: number; drop: number; word?: string; main?: boolean; seed: number }> = ({ c, x, w, h, drop, word, main, seed }) => {
  const cols = 24;
  const hh = h * drop;
  const wave = (yy: number) => Math.sin(yy / 140 - c.t * 3 + seed) * 16 * (yy / Math.max(1, h)) * (1 + c.kick * 0.8);
  const left = range(cols + 1).map((i) => [x - w / 2 + wave((i / cols) * hh), (i / cols) * hh] as const);
  const right = range(cols + 1).map((i) => [x + w / 2 + wave((i / cols) * hh), (i / cols) * hh] as const).reverse();
  const tipY = hh + 120 * drop;
  const d = `M${left.map((p) => p.join(',')).join(' L')} L${x + wave(tipY)},${tipY} L${right.map((p) => p.join(',')).join(' L')} Z`;
  return (
    <g transform="translate(0,220)">
      <rect x={x - w / 2 - 40} y={-14} width={w + 80} height={14} fill="#2a1a12" />
      <path d={d} fill={main ? c.P.acc : '#3a120d'} stroke="#140806" strokeWidth={10} />
      <path d={d} fill="none" stroke={rgba('#e8c27a', 0.7)} strokeWidth={3} transform={`translate(0,0)`} strokeDasharray="14 10" />
      {main && word ? (
        <foreignObject x={x - w / 2 + 20} y={60} width={w - 40} height={Math.max(1, hh - 60)} style={{ opacity: drop }}>
          <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', fontFamily: c.F.d, fontWeight: 900, color: c.P.ink, fontSize: Math.min(150, (h - 100) / Math.max(1, word.length) / 0.95), lineHeight: 0.95 }}>
            {word.split('').map((ch, i) => <span key={i} style={{ transform: `translateX(${wave(80 + i * 140)}px)` }}>{ch === ' ' ? ' ' : ch}</span>)}
          </div>
        </foreignObject>
      ) : (
        <g transform={`translate(${x + wave(hh * 0.45)},${hh * 0.45})`} opacity={drop}>
          <path d="M-60,30 L-60,-30 L-30,0 L0,-45 L30,0 L60,-30 L60,30 Z" fill={rgba('#e8c27a', 0.85)} />
        </g>
      )}
    </g>
  );
};
// Flayel: the cloth is the generated war banner (props.py banner); it unrolls from its crossbar and sways on the beat
const RealBanner: React.FC<{ c: Ctx; x: number; w: number; drop: number; seed: number; word?: string; acc?: boolean }> = ({ c, x, w, drop, seed, word, acc }) => {
  const h = w * 1.75;
  const sway = Math.sin(c.t * 2.2 + seed) * 2.2 * (1 + c.kick * 0.6);
  return (
    <div style={{ position: 'absolute', left: x - w / 2, top: 150, width: w, height: h, clipPath: `inset(0 0 ${(1 - drop) * 100}% 0)`, transform: `rotate(${sway}deg)`, transformOrigin: '50% 2%' }}>
      <Img src={prop('banner.png')} style={{ width: w, height: h, objectFit: 'fill', filter: `drop-shadow(0 20px 30px rgba(0,0,0,0.6)) ${acc ? 'saturate(1.3) brightness(1.15)' : 'brightness(0.7)'}` }} />
      {word ? (
        <div style={{ position: 'absolute', left: w * 0.16, right: w * 0.16, top: h * 0.12, height: h * 0.5, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: c.F.d, fontWeight: 900, color: '#f1e4cf', fontSize: Math.min(140, (h * 0.5) / Math.max(1, word.length) / 0.95), lineHeight: 0.95, textShadow: '0 3px 0 rgba(0,0,0,0.6)', opacity: prog(drop, 0.6, 1) }}>
          {word.split('').map((ch, i) => <span key={i}>{ch === ' ' ? ' ' : ch}</span>)}
        </div>
      ) : null}
    </div>
  );
};
const banner: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const drop = sp(c.stepT, { z: 0.55, f: 1.6 });
  return (
    <AbsoluteFill>
      <RealBanner c={c} x={170} w={280} drop={sp(c.lt, SOFT)} seed={1} />
      <RealBanner c={c} x={910} w={280} drop={sp(c.lt - 0.15, SOFT)} seed={2} />
      <RealBanner c={c} x={540} w={560} drop={drop} seed={3} word={w.s} acc={w.acc} />
    </AbsoluteFill>
  );
};
void Banner;

// ---------------------------------------------------------------- slash: each state is cut in two by a blade and rejoins
const slash: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const j = sp(c.stepT, SLAM);
  const gap = (1 - j) * 150;
  const ang = c.step % 2 ? 18 : -18;
  const half = (top: boolean) => (
    <AbsoluteFill style={{ ...center, clipPath: top ? 'polygon(0 0,100% 0,100% 44%,0 56%)' : 'polygon(0 56%,100% 44%,100% 100%,0 100%)', transform: `translate(${(top ? -1 : 1) * gap}px, ${(top ? -1 : 1) * gap * 0.35}px)` }}>
      <div style={{ transform: `rotate(${ang * 0.1}deg)` }}><Txt s={w.s} fam={c.F.d} weight={900} width={980} max={360} color={w.acc ? c.P.acc : c.P.ink} lh={0.86} /></div>
    </AbsoluteFill>
  );
  const glint = bump(c.stepT / c.spb, 0.6);
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', left: -200, top: H / 2 - 30, width: W + 400, height: 60, background: rgba(c.P.acc, 0.25 + 0.5 * glint), transform: `rotate(${-6.3}deg) scaleY(${0.2 + glint})`, filter: 'blur(6px)' }} />
      {half(true)}
      {half(false)}
      <div style={{ position: 'absolute', left: -100, top: H / 2, width: (W + 200) * prog(c.stepT, 0, 0.18, EXPO), height: 5, background: '#fff6e0', transform: 'rotate(-6.3deg)', opacity: glint, boxShadow: `0 0 26px 6px ${c.P.acc}` }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- march: three ranks of spears step on every beat
const march: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const stepE = Math.floor(c.k) + EIO(Math.min(1, c.ph * 2.2));
  const ranks = [{ y: 1180, s: 0.55, sp: 18, a: 0.45 }, { y: 1420, s: 0.8, sp: 30, a: 0.7 }, { y: 1760, s: 1.15, sp: 48, a: 1 }];
  return (
    <AbsoluteFill>
      <svg width={W} height={H}>
        {ranks.map((r, ri) => {
          const gap = 120 * r.s;
          const off = (stepE * r.sp) % gap;
          const bob = -Math.abs(Math.sin(c.ph * Math.PI)) * 14 * r.s;
          return (
            <g key={ri} opacity={r.a}>
              {range(Math.ceil(W / gap) + 2).map((i) => {
                const x = i * gap - off;
                const top = r.y - 520 * r.s + bob;
                return (
                  <g key={i}>
                    <line x1={x} y1={r.y + bob} x2={x} y2={top} stroke="#120705" strokeWidth={7 * r.s} />
                    <path d={`M${x - 14 * r.s},${top} L${x},${top - 60 * r.s} L${x + 14 * r.s},${top} Z`} fill={i % 5 === 2 ? c.P.acc : '#120705'} />
                    {i % 4 === 1 ? <path d={`M${x},${top + 20 * r.s} l${70 * r.s},${18 * r.s} l${-70 * r.s},${22 * r.s} Z`} fill={rgba(c.P.acc, 0.9)} /> : null}
                    <ellipse cx={x} cy={r.y + 40 * r.s + bob} rx={46 * r.s} ry={120 * r.s} fill="#120705" />
                  </g>
                );
              })}
            </g>
          );
        })}
      </svg>
      <AbsoluteFill style={{ ...center, justifyContent: 'flex-start', paddingTop: 380 }}>
        <div style={{ transform: `scale(${1 + 0.06 * c.kick})`, ...carve(c, c.stepT) }}>
          <Txt s={w.s} fam={c.F.d} weight={900} width={940} max={250} color={w.acc ? c.P.acc : c.P.ink} ls={0.06} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- embers (drop): the word ignites, a burst of sparks per state
const embers: World['modes'][string] = ({ c }) => {
  const w = cp(at(c.copy, c.step));
  const s = sp(c.stepT, SNAPPY);
  return (
    <AbsoluteFill>
      <Cv draw={(g) => {
        g.globalCompositeOperation = 'lighter';
        const tt = c.stepT;
        for (let i = 0; i < 220; i++) {
          const a = rnd(c.step, i) * Math.PI * 2, v = 600 + 1500 * rnd(i, c.step + 7);
          const r = v * (1 - Math.exp(-tt * 3)) ;
          const x = W / 2 + Math.cos(a) * r, y = H / 2 + Math.sin(a) * r + 300 * tt * tt;
          const al = Math.max(0, 1 - tt / 1.2);
          g.strokeStyle = rgba(i % 3 ? '#ffb347' : '#fff2c4', al);
          g.lineWidth = 2 + 3 * rnd(i, 9);
          g.beginPath(); g.moveTo(x, y); g.lineTo(x - Math.cos(a) * 30 * al, y - Math.sin(a) * 30 * al); g.stroke();
        }
        const rr = 1400 * prog(tt, 0, 0.7, EXPO);
        g.strokeStyle = rgba(c.P.acc, 1 - prog(tt, 0, 0.7));
        g.lineWidth = 30;
        g.beginPath(); g.arc(W / 2, H / 2, rr, 0, 7); g.stroke();
      }} />
      <AbsoluteFill style={center}>
        <div style={{ transform: `scale(${mix(1.5, 1, s)})`, filter: `drop-shadow(0 0 ${30 + 40 * c.kick}px ${c.P.acc})` }}>
          <Txt s={w.s} fam={c.F.d} weight={900} width={1000} max={380} color="transparent" lh={0.85}
            style={{ backgroundImage: `linear-gradient(0deg, ${c.P.acc} 0%, #ff8a2a ${40 + 20 * Math.sin(c.t * 6)}%, #fff2c4 100%)`, WebkitBackgroundClip: 'text', backgroundClip: 'text' }} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- end: a crown is drawn in fire, then the title
const CROWN = 'M-260,140 L-300,-120 L-150,10 L0,-200 L150,10 L300,-120 L260,140 Z M-260,190 L260,190';
const end: World['modes'][string] = ({ c }) => {
  const [a, b, d] = c.copy.map((x) => cp(x).s);
  const p = prog(c.lt, 0, 2.2, EIO);
  return (
    <AbsoluteFill style={{ ...center, gap: 40 }}>
      <svg width={700} height={480} viewBox="-350 -260 700 480" style={{ filter: `drop-shadow(0 0 24px ${c.P.acc})` }}>
        <path d={CROWN} fill="none" stroke={c.P.acc} strokeWidth={14} strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
      </svg>
      <div style={carve(c, c.lt - 1)}><Txt s={c.brand} fam={c.F.d} weight={900} width={900} max={150} color={c.P.ink} ls={0.1} /></div>
      <div style={carve(c, c.lt - 1.6)}><Txt s={a} fam={c.F.t} width={760} max={70} color={c.P.ink} /></div>
      <div style={{ ...carve(c, c.lt - 2.2), marginTop: 30 }}><Txt s={b} fam={c.F.d} weight={700} width={520} max={60} color={c.P.acc} ls={0.3} /></div>
      <div style={{ ...carve(c, c.lt - 2.6), opacity: 0.6 }}><Txt s={d} fam={c.F.m} width={420} max={26} color={c.P.ink} ls={0.2} /></div>
    </AbsoluteFill>
  );
};

export const ember: World = { Back, modes: { smoke, banner, slash, march, embers, end }, punch: 1.2, shake: 1.2, flash: '#ff7a1a' };
