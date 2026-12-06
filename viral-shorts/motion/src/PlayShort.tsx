/* Interactive shorts (engine/play.py). Every moving value is read from the data per frame,
 * so a paused frame shows exactly what the engine counted. */
import React from 'react';
import { AbsoluteFill, interpolateColors } from 'remotion';
import { Look } from './accounts';
import { Backdrop, Handle, Payoff, SAFE, Short, Spec, Title, lerp, lookOf, rnd, spr, useData } from './kit';

/* eslint-disable @typescript-eslint/no-explicit-any */
type D = { id: string; format: string; spec: Spec; frames: number; steps: Step[]; payoffAt: number; payoff: [string, string]; [k: string]: any };
type Step = { t0: number; t1: number; text: string; sub?: string };
type P = { d: D; f: number; look: Look };

const CX = 468;
const GREEN = '#38EF7D';
const RED = '#FF4D6D';
const GOLD = '#FFD23F';
const WORD_COL: Record<string, string> = { RED: '#FF4D6D', BLUE: '#4C8DF0', GREEN: '#38EF7D', YELLOW: '#FFD166', PURPLE: '#B892FF' };
const at = (arr: any[], i: number) => arr[Math.max(0, Math.min(arr.length - 1, i))];
/** index of the last item whose start (minus lead frames) has passed */
const cur = (items: any[], f: number, key = 'f0', lead = 40) => {
  let i = 0;
  items.forEach((r, k) => {
    if (f >= r[key] - lead) i = k;
  });
  return i;
};

export const PlayShort: React.FC<{ id: string }> = ({ id }) => {
  const d = useData<D>(id);
  if (!d) return null;
  return <Short id={id} render={(f) => <Scene d={d} f={f} />} />;
};

const SCENES: Record<string, React.FC<P>> = {
  levels: Levels, fakeout: Fakeout, double: Double, reaction: Reaction, gauge: Gauge, 'stroop-rules': StroopRules, 'arrow-stroop': ArrowStroop,
  vision: Vision, changed: Changed, gold: Gold, 'memory-path': MemoryPath, hoop: Hoop, 'speed-read': SpeedRead, stare: Stare,
};

const Scene: React.FC<{ d: D; f: number }> = ({ d, f }) => {
  const look = lookOf(d.spec);
  const t = f / 60;
  const S = SCENES[d.format];
  const P = Math.round(d.payoffAt * 60);
  return (
    <AbsoluteFill>
      <Backdrop look={look} f={f} />
      <Grid f={f} look={look} />
      <S d={d} f={f} look={look} />
      <Steps look={look} steps={d.steps.filter((s) => s.t0 < d.payoffAt - 0.01)} t={t} />
      <Title look={look} text={d.spec.title} f={f} day={d.spec.day} />
      <Payoff look={look} f={f} at={P} text={d.payoff[0]} sub={d.payoff[1]} y={1120} />
      <Handle look={look} />
    </AbsoluteFill>
  );
};

const Grid: React.FC<{ f: number; look: Look }> = ({ f, look }) => (
  <AbsoluteFill style={{ backgroundImage: `linear-gradient(${look.accent}10 1px, transparent 1px), linear-gradient(90deg, ${look.accent}10 1px, transparent 1px)`, backgroundSize: '60px 60px', backgroundPosition: `0 ${(f * 0.5) % 60}px`, opacity: 0.6 }} />
);

const Steps: React.FC<{ look: Look; steps: Step[]; t: number }> = ({ look, steps, t }) => {
  const s = steps.find((x) => t >= x.t0 && t < x.t1 && x.text);
  if (!s) return null;
  const p = spr(t * 60, s.t0 * 60, 13);
  const out = lerp(t, s.t1 - 0.2, s.t1, 0, 1);
  return (
    <div style={{ position: 'absolute', left: 50, width: SAFE.right - 50, top: 1190, textAlign: 'center', opacity: Math.min(1, p * 1.4) * (1 - out), transform: `translateY(${(1 - p) * 30}px)` }}>
      <div style={{ fontFamily: look.body, fontWeight: 800, fontSize: s.text.length > 26 ? 54 : 66, lineHeight: 1.1, color: look.ink, textShadow: '0 4px 20px rgba(0,0,0,0.5)' }}>{s.text}</div>
      {s.sub ? <div style={{ fontFamily: look.body, fontWeight: 600, fontSize: 34, color: look.sub, marginTop: 10 }}>{s.sub}</div> : null}
    </div>
  );
};

const Tag: React.FC<{ look: Look; text: string; y?: number; color?: string }> = ({ look, text, y = 420, color }) => (
  <div style={{ position: 'absolute', left: 0, width: 936, top: y, textAlign: 'center', fontFamily: look.body, fontWeight: 700, fontSize: 32, letterSpacing: '0.16em', color: color ?? look.accent }}>{text}</div>
);

/** short result line that pops in (e.g. "green for 4 frames") */
const Pop: React.FC<{ look: Look; f: number; from: number; to: number; text: string; y: number; color?: string; size?: number }> = ({ look, f, from, to, text, y, color, size = 52 }) => {
  if (f < from || f >= to) return null;
  const p = spr(f, from, 11);
  return (
    <div style={{ position: 'absolute', left: 30, width: 876, top: y, textAlign: 'center', transform: `scale(${0.6 + 0.4 * p})`, opacity: Math.min(1, p * 1.5) }}>
      <span style={{ display: 'inline-block', padding: '12px 30px', borderRadius: 22, background: 'rgba(0,0,0,0.6)', border: `3px solid ${color ?? look.accent}`, fontFamily: look.body, fontWeight: 800, fontSize: size, color: color ?? look.accent, letterSpacing: '0.02em' }}>{text}</span>
    </div>
  );
};

const Dots: React.FC<{ n: number; i: number; y: number; look: Look }> = ({ n, i, y, look }) => (
  <div style={{ position: 'absolute', left: 0, width: 936, top: y, display: 'flex', justifyContent: 'center', gap: 14 }}>
    {Array.from({ length: n }, (_, k) => (
      <div key={k} style={{ width: 22, height: 22, borderRadius: 11, background: k < i ? look.accent : k === i ? '#fff' : 'rgba(255,255,255,0.18)', boxShadow: k === i ? '0 0 14px #fff' : 'none' }} />
    ))}
  </div>
);

// ------------------------------------------------------------------ horizontal bar (I1, I3)

const Bar: React.FC<{ y: number; x: number; c: number; w: number; label?: string; look: Look }> = ({ y, x, c, w, look }) => {
  const hit = Math.abs(x - c) <= w / 2;
  const lk = look as any;
  const [t0, t1, ts] = lk.trackBar ?? ['#5A1424', '#2A0A12', 'rgba(255,77,109,0.7)'];
  const needle = lk.needle ?? '#F4FFF8';
  return (
    <svg width={936} height={260} style={{ position: 'absolute', left: 0, top: y - 130 }}>
      <defs>
        <linearGradient id={`trk${y}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={t0} />
          <stop offset="1" stopColor={t1} />
        </linearGradient>
      </defs>
      <rect x={100} y={85} width={736} height={90} rx={45} fill={`url(#trk${y})`} stroke={ts} strokeWidth={4} />
      <rect x={c - w / 2} y={72} width={Math.max(2, w)} height={116} rx={Math.min(14, w / 2)} fill={GREEN} style={{ filter: `drop-shadow(0 0 16px ${GREEN})` }} />
      <rect x={x - 6} y={40} width={12} height={180} rx={6} fill={hit ? GREEN : needle} style={{ filter: hit ? `drop-shadow(0 0 18px ${GREEN})` : `drop-shadow(0 0 10px ${needle})` }} />
      <polygon points={`${x - 22},14 ${x + 22},14 ${x},44`} fill={hit ? GREEN : needle} />
    </svg>
  );
};

function Levels({ d, f, look }: P) {
  const L = d.levels as any[];
  const i = cur(L, f, 'f0', 30);
  const r = L[i];
  const k = f - r.f0;
  const idx = Math.max(0, Math.min(r.x.length - 1, k));
  const big = spr(f, r.f0 - 30, 12);
  return (
    <>
      <div style={{ position: 'absolute', left: 0, width: 936, top: 470, textAlign: 'center', fontFamily: look.title.font, fontWeight: 700, fontSize: 150, color: i === L.length - 1 ? RED : look.ink, opacity: 0.95, transform: `scale(${0.8 + 0.2 * big})`, letterSpacing: '-0.04em' }}>
        LEVEL {i + 1}
      </div>
      <Tag look={look} text={`SPEED ×${r.speed}${r.moving ? ' · MOVING' : ''}${r.shrink ? ' · SHRINKING' : ''}`} y={660} color={r.moving || r.shrink ? '#FFD166' : look.accent} />
      <Bar y={900} x={at(r.x, idx)} c={at(r.c, idx)} w={at(r.w, idx)} look={look} />
      <Dots n={L.length} i={i} y={1060} look={look} />
      <Pop look={look} f={f} from={r.f1} to={r.fh} text={`green for ${r.green} frame${r.green === 1 ? '' : 's'}`} y={1110} color={r.green <= 3 ? RED : GREEN} />
    </>
  );
}

// ------------------------------------------------------------------ I2 fake-out dial

function Fakeout({ d, f, look }: P) {
  const R0 = d.rounds as any[];
  const i = cur(R0, f, 'f0', 40);
  const r = R0[i];
  const idx = Math.max(0, Math.min(r.ang.length - 1, f - r.f0));
  const ang = r.ang[idx];
  const z = r.z[idx];
  const cx = CX;
  const cy = 1000;
  const R = 370;
  const arc = (a0: number, a1: number) => {
    const p = (a: number) => [cx + R * Math.sin((a * Math.PI) / 180), cy - R * Math.cos((a * Math.PI) / 180)];
    const [x0, y0] = p(a0);
    const [x1, y1] = p(a1);
    return `M ${x0} ${y0} A ${R} ${R} 0 0 1 ${x1} ${y1}`;
  };
  const zones: [number, number, number][] = [[z[0], z[1], z[2]]];
  if (z.length > 3) zones.push([z[3], z[4], z[5]]);
  const inZone = zones.some(([c, w, s]) => s === 0 && Math.abs(ang - c) <= w / 2);
  return (
    <>
      <Tag look={look} text={`ROUND ${i + 1}/${R0.length}`} y={440} />
      <svg width={936} height={1300} style={{ position: 'absolute', left: 0, top: 0 }}>
        <path d={arc(-86, 86)} stroke="rgba(255,77,109,0.5)" strokeWidth={72} fill="none" />
        {zones.map(([c, w, s], k) => (
          <path key={k} d={arc(c - w / 2, c + w / 2)} stroke={s ? RED : GREEN} strokeWidth={88} fill="none" style={{ filter: s ? 'none' : `drop-shadow(0 0 14px ${GREEN})` }} />
        ))}
        <g transform={`rotate(${ang} ${cx} ${cy})`}>
          <path d={`M ${cx - 13} ${cy} L ${cx} ${cy - R - 44} L ${cx + 13} ${cy} Z`} fill={inZone ? GREEN : '#EAFBF2'} />
        </g>
        <circle cx={cx} cy={cy} r={36} fill="#EAFBF2" />
      </svg>
      <Pop look={look} f={f} from={r.f1} to={r.fh} text={r.label} y={1110} color={r.trick === 'none' ? GREEN : '#FFD166'} size={58} />
    </>
  );
}

// ------------------------------------------------------------------ I3 double

function Double({ d, f, look }: P) {
  const R0 = d.rounds as any[];
  const i = cur(R0, f, 'f0', 40);
  const r = R0[i];
  const n = r.x1.length;
  const idx = Math.max(0, Math.min(n - 1, f - r.f0));
  const both = Math.abs(r.x1[idx] - r.c1) <= r.w1 / 2 && Math.abs(r.x2[idx] - r.c2) <= r.w2 / 2 && f >= r.f0 && f < r.f1;
  const showStrip = f >= r.f1 && f < r.fh;
  return (
    <>
      <Tag look={look} text={`ROUND ${i + 1}/${R0.length}`} y={440} />
      <Bar y={700} x={r.x1[idx]} c={r.c1} w={r.w1} look={look} />
      <Bar y={930} x={r.x2[idx]} c={r.c2} w={r.w2} look={look} />
      {both ? <div style={{ position: 'absolute', left: 0, width: 936, top: 530, textAlign: 'center', fontFamily: look.body, fontWeight: 800, fontSize: 60, color: GREEN, textShadow: `0 0 20px ${GREEN}` }}>BOTH!</div> : null}
      {showStrip ? (
        <>
          <div style={{ position: 'absolute', left: 118, top: 1080, width: 700, height: 26, borderRadius: 13, background: 'rgba(255,255,255,0.12)' }}>
            {r.both.map((b: number, k: number) => (
              <div key={k} style={{ position: 'absolute', left: (b / n) * 700 - 3, top: -14, width: 6, height: 54, borderRadius: 3, background: GOLD, boxShadow: `0 0 12px ${GOLD}`, transform: `scaleY(${spr(f, r.f1 + 4 * k, 10)})` }} />
            ))}
          </div>
          <Pop look={look} f={f} from={r.f1 + 10} to={r.fh} text={`only ${r.both.length} frame${r.both.length === 1 ? '' : 's'} worked`} y={1140} color={GOLD} />
        </>
      ) : null}
    </>
  );
}

// ------------------------------------------------------------------ I4 reaction timer

function Reaction({ d, f, look }: P) {
  const R0 = d.rounds as any[];
  const i = cur(R0, f, 'f0', 30);
  const r = R0[i];
  let bg = 'transparent';
  let big = `ROUND ${i + 1}`;
  let small = 'get ready';
  let col = look.ink;
  if (f >= r.f0 && f < r.fg) {
    bg = 'radial-gradient(ellipse at 50% 45%, #E0244A 0%, #8E0F28 80%)';
    big = 'WAIT…';
    small = 'pause when it turns green';
    for (const [a, b, kind] of r.fakes) {
      if (f >= a && f < b) {
        if (kind === 'yellow') bg = 'radial-gradient(ellipse at 50% 45%, #FFD23F 0%, #C99A00 80%)';
        if (kind === 'blue') bg = 'radial-gradient(ellipse at 50% 45%, #4C8DF0 0%, #1D3F8F 80%)';
        if (kind === 'flash') bg = '#FFFFFF';
        if (kind === 'word') big = 'GREEN!';
        col = kind === 'flash' ? '#111' : look.ink;
      }
    }
  } else if (f >= r.fg && f < r.f1) {
    bg = 'radial-gradient(ellipse at 50% 45%, #3CF08A 0%, #0B8A43 80%)';
    big = `${Math.round(((f - r.fg) * 1000) / 60)} ms`;
    small = 'PAUSE NOW!';
    col = '#03210F';
  } else if (f >= r.f1) {
    big = `ROUND ${i + 1} DONE`;
    small = 'average human: 250 ms';
  }
  return (
    <>
      <AbsoluteFill style={{ background: bg }} />
      <div style={{ position: 'absolute', left: 0, width: 936, top: 700, textAlign: 'center', whiteSpace: 'nowrap', fontFamily: look.title.font, fontWeight: 700, fontSize: big.endsWith('ms') ? 210 : big.length > 8 ? 110 : 150, color: col, letterSpacing: '-0.03em', fontVariantNumeric: 'tabular-nums' }}>{big}</div>
      <div style={{ position: 'absolute', left: 0, width: 936, top: 960, textAlign: 'center', fontFamily: look.body, fontWeight: 800, fontSize: 50, color: col, opacity: 0.85 }}>{small}</div>
      <Dots n={R0.length} i={i} y={1060} look={look} />
    </>
  );
}

// ------------------------------------------------------------------ I5 pressure gauge

function Gauge({ d, f, look }: P) {
  const R0 = d.rounds as any[];
  const i = cur(R0, f, 'f0', 36);
  const r = R0[i];
  const idx = f - r.f0;
  const v = idx < 0 ? 0 : f >= r.fb ? 100 : r.v[Math.min(r.v.length - 1, idx)];
  const boom = f >= r.fb && f < r.f1;
  const after = f >= r.fb;
  const cx = CX;
  const cy = 860;
  const R = 300;
  const toA = (x: number) => -120 + (240 * x) / 100;
  const pt = (a: number, rr: number) => [cx + rr * Math.sin((a * Math.PI) / 180), cy - rr * Math.cos((a * Math.PI) / 180)];
  const arc = (a0: number, a1: number, rr: number) => {
    const [x0, y0] = pt(a0, rr);
    const [x1, y1] = pt(a1, rr);
    return `M ${x0} ${y0} A ${rr} ${rr} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1} ${y1}`;
  };
  const inBand = v >= r.b0 && v <= r.b0 + r.bw && !after;
  const shake = v > 85 && !after ? (rnd(f) - 0.5) * (v - 85) * 1.2 : boom ? (rnd(f * 3) - 0.5) * 40 * (1 - (f - r.fb) / 60) : 0;
  const bt = (f - r.fb) / 60;
  return (
    <>
      <Tag look={look} text={`ROUND ${i + 1}/${R0.length}`} y={440} />
      <svg width={936} height={1400} style={{ position: 'absolute', left: shake, top: shake * 0.6 }}>
        <defs>
          <radialGradient id="face" cx="0.5" cy="0.4" r="0.7">
            <stop offset="0" stopColor="#2A2F36" />
            <stop offset="1" stopColor="#0F1216" />
          </radialGradient>
          <linearGradient id="brass" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#F3D98B" />
            <stop offset="0.5" stopColor="#B8862F" />
            <stop offset="1" stopColor="#6E4B14" />
          </linearGradient>
          <linearGradient id="tank" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#3B3F46" />
            <stop offset="0.45" stopColor="#8D949E" />
            <stop offset="1" stopColor="#2B2E33" />
          </linearGradient>
        </defs>
        {/* boiler tank under the gauge */}
        <rect x={168} y={1060} width={600} height={300} rx={60} fill="url(#tank)" />
        {Array.from({ length: 9 }, (_, k) => <circle key={k} cx={200 + k * 67} cy={1090} r={7} fill="#C9CDD3" />)}
        <rect x={438} y={1150 - 0} width={60} height={0} fill="url(#brass)" />
        <rect x={438} y={1000} width={60} height={70} fill="url(#brass)" />
        <circle cx={cx} cy={cy} r={R + 34} fill="url(#brass)" />
        <circle cx={cx} cy={cy} r={R + 12} fill="url(#face)" />
        <path d={arc(toA(0), toA(r.b0), R - 30)} stroke="rgba(255,255,255,0.14)" strokeWidth={40} fill="none" />
        <path d={arc(toA(r.b0 + r.bw), toA(100), R - 30)} stroke="rgba(255,77,109,0.75)" strokeWidth={40} fill="none" />
        <path d={arc(toA(r.b0), toA(r.b0 + r.bw), R - 30)} stroke={GREEN} strokeWidth={56} fill="none" style={{ filter: `drop-shadow(0 0 12px ${GREEN})` }} />
        {Array.from({ length: 11 }, (_, k) => {
          const a = toA(k * 10);
          const [x0, y0] = pt(a, R - 4);
          const [x1, y1] = pt(a, R - 58);
          const [tx, ty] = pt(a, R - 96);
          return (
            <g key={k}>
              <line x1={x0} y1={y0} x2={x1} y2={y1} stroke="#E9E4D8" strokeWidth={5} />
              <text x={tx} y={ty + 12} textAnchor="middle" fontFamily={look.body} fontWeight={700} fontSize={32} fill="#E9E4D8">{k * 10}</text>
            </g>
          );
        })}
        <text x={cx} y={cy + 150} textAnchor="middle" fontFamily={look.body} fontWeight={800} fontSize={44} fill={inBand ? GREEN : '#E9E4D8'} letterSpacing="0.1em">{inBand ? 'MAX!' : 'PSI ×100'}</text>
        <g transform={`rotate(${toA(v)} ${cx} ${cy})`}>
          <path d={`M ${cx - 12} ${cy + 30} L ${cx} ${cy - R + 40} L ${cx + 12} ${cy + 30} Z`} fill={inBand ? GREEN : '#FF4D6D'} />
        </g>
        <circle cx={cx} cy={cy} r={30} fill="url(#brass)" />
        {/* steam */}
        {!after && v > 55
          ? Array.from({ length: 6 }, (_, k) => {
              const ph = ((f + k * 11) % 66) / 66;
              return <circle key={k} cx={780 + ph * 60 + k * 4} cy={1050 - ph * 260} r={20 + ph * 50} fill="rgba(235,235,235,0.35)" opacity={(1 - ph) * ((v - 55) / 45)} />;
            })
          : null}
        {/* explosion */}
        {boom
          ? Array.from({ length: 26 }, (_, k) => {
              const a = rnd(k + i * 50) * Math.PI * 2;
              const s = 400 + rnd(k * 7 + i) * 900;
              const x = cx + Math.cos(a) * s * bt;
              const y = 1100 + Math.sin(a) * s * bt + 900 * bt * bt;
              return <rect key={k} x={x} y={y} width={14 + rnd(k) * 26} height={8 + rnd(k + 3) * 16} fill={k % 3 ? '#8D949E' : '#F3D98B'} transform={`rotate(${bt * 900 * (rnd(k) - 0.5)} ${x} ${y})`} />;
            })
          : null}
      </svg>
      {boom ? <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 60%, rgba(255,200,80,${0.9 * (1 - bt * 1.5)}) 0%, rgba(255,80,20,${0.6 * (1 - bt * 1.5)}) 40%, transparent 75%)` }} /> : null}
      <Pop look={look} f={f} from={r.fb} to={r.fb + 34} text="BOOM!" y={620} color="#FF8C42" size={110} />
      <Pop look={look} f={f} from={r.fb + 34} to={r.fh} text={`MAX was on for ${r.inband} frames`} y={1120} color={GREEN} size={46} />
    </>
  );
}

// ------------------------------------------------------------------ I6 / I7 rule banners

const Banner: React.FC<{ b: any; f: number; look: Look }> = ({ b, f, look }) => {
  if (f < b.f || f >= b.f1) return null;
  const p = spr(f, b.f, 11);
  const out = lerp(f, b.f1 - 10, b.f1, 0, 1);
  return (
    <div style={{ position: 'absolute', left: 60, width: 816, top: 600, textAlign: 'center', transform: `scale(${0.7 + 0.3 * p})`, opacity: Math.min(1, p * 1.5) * (1 - out) }}>
      <div style={{ fontFamily: look.body, fontWeight: 800, fontSize: 40, color: '#FFD166', letterSpacing: '0.2em' }}>{b.n === 1 ? 'RULE' : 'NEW RULE!'}</div>
      <div style={{ marginTop: 20, padding: '30px 20px', borderRadius: 34, background: 'rgba(0,0,0,0.55)', border: '4px solid #FFD166', fontFamily: look.title.font, fontWeight: 700, fontSize: 84, lineHeight: 1.05, color: look.ink }}>{b.text}</div>
    </div>
  );
};

function StroopRules({ d, f, look }: P) {
  const words = d.words as any[];
  const banners = d.banners as any[];
  const ban = banners.find((b) => f >= b.f && f < b.f1);
  let i = -1;
  words.forEach((w, k) => {
    if (f >= w.f) i = k;
  });
  const rb = banners[cur(banners, f, 'f', 0)];
  return (
    <>
      {ban ? <Banner b={ban} f={f} look={look} /> : null}
      {!ban && i >= 0 ? (
        <>
          <Tag look={look} text={rb.text.toUpperCase()} y={440} color="#FFD166" />
          <Tag look={look} text={`WORD ${i + 1}/${words.length}`} y={490} />
          {(() => {
            const w = words[i];
            const pop = spr(f, w.f, 16, 0.4);
            return (
              <div style={{ position: 'absolute', left: 0, width: 936, top: 650, display: 'flex', justifyContent: 'center', transform: `scale(${0.75 + 0.25 * pop})` }}>
                <div style={{ padding: w.card ? '40px 60px' : 0, borderRadius: 40, background: w.card ? WORD_COL[w.card] : 'transparent', boxShadow: w.card ? `0 20px 60px ${WORD_COL[w.card]}66` : 'none' }}>
                  <div style={{ fontFamily: look.title.font, fontWeight: 700, fontSize: 170, letterSpacing: '-0.02em', color: WORD_COL[w.ink], WebkitTextStroke: w.card ? '3px rgba(0,0,0,0.35)' : undefined }}>{w.word}</div>
                </div>
              </div>
            );
          })()}
          <div style={{ position: 'absolute', left: 160, width: 616, top: 1050, height: 12, borderRadius: 6, background: 'rgba(255,255,255,0.1)' }}>
            <div style={{ width: `${((i + 1) / words.length) * 100}%`, height: '100%', borderRadius: 6, background: look.accent }} />
          </div>
        </>
      ) : null}
    </>
  );
}

const ARROW_ROT: Record<string, number> = { RIGHT: 0, DOWN: 90, LEFT: 180, UP: 270 };

function ArrowStroop({ d, f, look }: P) {
  const items = d.items as any[];
  const banners = d.banners as any[];
  const ban = banners.find((b) => f >= b.f && f < b.f1);
  let i = -1;
  items.forEach((w, k) => {
    if (f >= w.f) i = k;
  });
  const rb = banners[cur(banners, f, 'f', 0)];
  if (ban) return <Banner b={ban} f={f} look={look} />;
  if (i < 0) return null;
  const it = items[i];
  const pop = spr(f, it.f, 16, 0.4);
  const x = CX + it.dx;
  const y = 820 + it.dy;
  return (
    <>
      <Tag look={look} text={rb.text.toUpperCase()} y={440} color="#FFD166" />
      <Tag look={look} text={`${i + 1}/${items.length}`} y={490} />
      <svg width={936} height={1300} style={{ position: 'absolute', left: 0, top: 0 }}>
        <g transform={`translate(${x} ${y}) scale(${0.75 + 0.25 * pop}) rotate(${ARROW_ROT[it.dir]})`}>
          <path d="M -190 -70 L 40 -70 L 40 -150 L 200 0 L 40 150 L 40 70 L -190 70 Z" fill="#4CC9F0" stroke="#EAFBF2" strokeWidth={8} strokeLinejoin="round" style={{ filter: 'drop-shadow(0 12px 30px rgba(76,201,240,0.45))' }} />
        </g>
        <text x={x} y={y + 26} textAnchor="middle" fontFamily={look.title.font} fontWeight={700} fontSize={72} fill="#07131F" transform={`scale(1)`}>{it.word}</text>
      </svg>
      <div style={{ position: 'absolute', left: 160, width: 616, top: 1060, height: 12, borderRadius: 6, background: 'rgba(255,255,255,0.1)' }}>
        <div style={{ width: `${((i + 1) / items.length) * 100}%`, height: '100%', borderRadius: 6, background: look.accent }} />
      </div>
    </>
  );
}

// ------------------------------------------------------------------ I8 colour vision

function Vision({ d, f, look }: P) {
  const L = d.levels as any[];
  const i = cur(L, f, 'f0', 0);
  const r = L[i];
  if (f < r.f0) return null;
  const area = 680;
  const gap = 12;
  const cell = (area - gap * (r.g - 1)) / r.g;
  const rev = f >= r.fr;
  const left = 1 - Math.min(1, (f - r.f0) / (r.fr - r.f0));
  const pop = spr(f, r.f0, 14);
  return (
    <>
      <Tag look={look} text={`LEVEL ${i + 1}/${L.length}`} y={420} />
      <div style={{ position: 'absolute', left: CX - area / 2, top: 490, width: area, height: area, transform: `scale(${0.92 + 0.08 * pop})` }}>
        {Array.from({ length: r.g * r.g }, (_, k) => {
          const rr = Math.floor(k / r.g);
          const cc = k % r.g;
          const odd = rr === r.odd[0] && cc === r.odd[1];
          return (
            <div key={k} style={{ position: 'absolute', left: cc * (cell + gap), top: rr * (cell + gap), width: cell, height: cell, borderRadius: cell * 0.14, background: `hsl(${r.h}, ${r.s}%, ${odd ? r.l + r.dl : r.l}%)`, opacity: rev && !odd ? 0.25 : 1, outline: rev && odd ? `8px solid ${GOLD}` : 'none', boxShadow: rev && odd ? `0 0 40px ${GOLD}` : 'none' }} />
          );
        })}
      </div>
      <div style={{ position: 'absolute', left: CX - 300, width: 600, top: 1200, height: 16, borderRadius: 8, background: 'rgba(255,255,255,0.12)' }}>
        <div style={{ width: `${left * 100}%`, height: '100%', borderRadius: 8, background: left < 0.3 ? RED : look.accent }} />
      </div>
    </>
  );
}

// ------------------------------------------------------------------ I9 what changed?

function House({ d, p, look }: { d: D; p: number; look: Look }) {
  const s = d.scene;
  const ch = d.change as string;
  const W0 = 816;
  const H0 = 820;
  const wall = ch === 'wall' ? interpolateColors(p, [0, 1], [s.wall, d.alt.wall]) : s.wall;
  const roof = ch === 'roof' ? interpolateColors(p, [0, 1], [s.roof, d.alt.roof]) : s.roof;
  const hx = s.hx - 60;
  const hw = s.hw;
  const hy = 430;
  const hh = 230;
  const treeX = s.treeL ? 110 : 690;
  const sunY = 140 + (ch === 'sun' ? p * 330 : 0);
  const sunC = ch === 'sun' ? interpolateColors(p, [0, 1], ['#FFE066', '#FF7A3D']) : '#FFE066';
  const skyTop = ch === 'sun' ? interpolateColors(p, [0, 1], [s.sky[0], '#F4A27A']) : s.sky[0];
  const doorX = ch === 'door' ? hx + 40 + p * (hw - 150) : hx + 40;
  const winR = ch === 'window' ? 1 - p : 1;
  const tree = ch === 'tree' ? 1 - p : 1;
  const fence = ch === 'fence' ? 1 - p : 1;
  return (
    <svg width={W0} height={H0} viewBox={`0 0 ${W0} ${H0}`} style={{ borderRadius: 36, boxShadow: '0 30px 80px rgba(0,0,0,0.5)' }}>
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={skyTop} />
          <stop offset="1" stopColor={s.sky[1]} />
        </linearGradient>
      </defs>
      <rect width={W0} height={H0} fill="url(#sky)" />
      <circle cx={s.treeL ? 640 : 170} cy={sunY} r={70} fill={sunC} />
      {Array.from({ length: s.clouds }, (_, k) => {
        const x = 90 + ((k * 263 + s.seed) % 640);
        const y = 90 + ((k * 97 + s.seed) % 160);
        return (
          <g key={k} fill="#FFFFFF" opacity={0.92}>
            <ellipse cx={x} cy={y} rx={70} ry={30} />
            <ellipse cx={x + 45} cy={y - 18} rx={48} ry={30} />
            <ellipse cx={x - 40} cy={y + 4} rx={40} ry={22} />
          </g>
        );
      })}
      <path d={`M 0 520 Q 200 430 420 510 T ${W0} 490 L ${W0} ${H0} L 0 ${H0} Z`} fill="#7BC47F" />
      <rect y={620} width={W0} height={200} fill="#5DA55F" />
      {/* tree */}
      <g opacity={tree}>
        <rect x={treeX - 18} y={430} width={36} height={220} fill="#7A4E2D" />
        <circle cx={treeX} cy={410} r={95} fill="#2E8B57" />
        <circle cx={treeX - 60} cy={460} r={60} fill="#3A9D63" />
        <circle cx={treeX + 60} cy={455} r={62} fill="#348F5A" />
      </g>
      {/* house */}
      <rect x={hx + hw - 90} y={hy - 120} width={44} height={90} fill="#8C5A3C" />
      <rect x={hx} y={hy} width={hw} height={hh} fill={wall} />
      <polygon points={`${hx - 30},${hy} ${hx + hw / 2},${hy - 150} ${hx + hw + 30},${hy}`} fill={roof} />
      <rect x={doorX} y={hy + 110} width={70} height={120} rx={6} fill="#5B3A29" />
      <circle cx={doorX + 56} cy={hy + 172} r={6} fill="#F2C14E" />
      <rect x={hx + hw - 120} y={hy + 50} width={80} height={70} fill="#CDEFFF" stroke="#FFFFFF" strokeWidth={6} />
      <rect x={hx + 130} y={hy + 50} width={80} height={70} fill="#CDEFFF" stroke="#FFFFFF" strokeWidth={6} opacity={winR} />
      {/* fence */}
      <g opacity={fence} fill="#F7F1E3">
        {Array.from({ length: 12 }, (_, k) => <rect key={k} x={20 + k * 66} y={650} width={22} height={90} rx={4} />)}
        <rect x={10} y={670} width={W0 - 20} height={14} />
        <rect x={10} y={712} width={W0 - 20} height={14} />
      </g>
      {Array.from({ length: 9 }, (_, k) => <circle key={k} cx={40 + k * 92} cy={780 - (k % 2) * 16} r={12} fill={look.palette[k % look.palette.length]} />)}
    </svg>
  );
}

function changeSpot(d: D): [number, number, number] {
  const s = d.scene;
  const hx = s.hx - 60;
  const hw = s.hw;
  const ch = d.change as string;
  if (ch === 'wall') return [hx + hw / 2, 545, 200];
  if (ch === 'roof') return [hx + hw / 2, 360, 190];
  if (ch === 'tree') return [s.treeL ? 110 : 690, 470, 160];
  if (ch === 'window') return [hx + 170, 515, 80];
  if (ch === 'sun') return [s.treeL ? 640 : 170, 300, 200];
  if (ch === 'fence') return [408, 695, 330];
  return [hx + hw / 2, 600, 190];
}

function Changed({ d, f, look }: P) {
  let p = lerp(f, d.f0, d.f1, 0, 1, (x) => x);
  let tag = '';
  const reveal = f >= d.fr0;
  if (reveal && f < d.fr1) {
    const k = Math.floor((f - d.fr0) / 21);
    p = k % 2 ? 1 : 0;
    tag = p ? 'AFTER' : 'BEFORE';
  }
  const [sx, sy, sr] = changeSpot(d);
  return (
    <>
      <div style={{ position: 'absolute', left: 60, top: 410 }}>
        <House d={d} p={p} look={look} />
        {reveal ? <div style={{ position: 'absolute', left: sx - sr, top: sy - sr, width: sr * 2, height: sr * 2, borderRadius: '50%', border: `8px solid ${GOLD}`, boxShadow: `0 0 30px ${GOLD}`, transform: `scale(${spr(f, d.fr0, 10)})` }} /> : null}
      </div>
      {tag ? <Tag look={look} text={tag} y={1330} color={tag === 'AFTER' ? GOLD : look.ink} /> : null}
      {reveal ? <Pop look={look} f={f} from={d.fr0} to={Math.round(d.payoffAt * 60)} text={d.label} y={1248} color={GOLD} size={40} /> : null}
    </>
  );
}

// ------------------------------------------------------------------ I10 gold flash

const LAMP = [GOLD, '#FF8A1C', '#4CC9F0', '#FF4D6D', '#B892FF', '#38EF7D'];

function Gold({ d, f, look }: P) {
  const R0 = d.rounds as any[];
  const i = cur(R0, f, 'f0', 0);
  const r = R0[i];
  const lit: Record<number, number> = {};
  for (const [a, b, cell, col] of r.fl) if (f >= a && f < b) lit[cell] = col;
  const answered = f >= r.fa;
  return (
    <>
      <Tag look={look} text={`ROUND ${i + 1}/${R0.length}`} y={420} />
      <div style={{ position: 'absolute', left: CX - 330, top: 500, width: 660, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 30 }}>
        {Array.from({ length: 9 }, (_, k) => {
          const c = lit[k];
          const on = c !== undefined;
          return (
            <div key={k} style={{ height: 200, borderRadius: 100, background: on ? `radial-gradient(circle at 40% 35%, #fff 0%, ${LAMP[c]} 35%, ${LAMP[c]} 100%)` : 'radial-gradient(circle at 40% 35%, #2C3A46 0%, #141C24 80%)', boxShadow: on ? `0 0 70px ${LAMP[c]}` : 'inset 0 -8px 20px rgba(0,0,0,0.5)', opacity: answered ? 0.3 : 1 }} />
          );
        })}
      </div>
      {answered ? (
        <div style={{ position: 'absolute', left: 0, width: 936, top: 700, textAlign: 'center', transform: `scale(${spr(f, r.fa, 10)})` }}>
          <div style={{ fontFamily: look.title.font, fontWeight: 700, fontSize: 200, color: GOLD, lineHeight: 1, textShadow: `0 0 40px ${GOLD}` }}>{r.n}</div>
          <div style={{ fontFamily: look.body, fontWeight: 800, fontSize: 46, color: look.ink }}>GOLD FLASHES</div>
        </div>
      ) : null}
    </>
  );
}

// ------------------------------------------------------------------ I11 memory path

const MiniGrid: React.FC<{ cells: number[][]; size: number; lit: number; color: string; line?: boolean }> = ({ cells, size, lit, color, line = true }) => {
  const g = size / 5;
  const set = cells.slice(0, lit);
  return (
    <svg width={size} height={size}>
      {Array.from({ length: 25 }, (_, k) => (
        <rect key={k} x={(k % 5) * g + 3} y={Math.floor(k / 5) * g + 3} width={g - 6} height={g - 6} rx={g * 0.18} fill="rgba(255,255,255,0.08)" />
      ))}
      {set.map(([r, c], k) => (
        <rect key={k} x={c * g + 3} y={r * g + 3} width={g - 6} height={g - 6} rx={g * 0.18} fill={color} opacity={0.35 + 0.65 * ((k + 1) / set.length)} />
      ))}
      {line && set.length > 1 ? <polyline points={set.map(([r, c]) => `${c * g + g / 2},${r * g + g / 2}`).join(' ')} fill="none" stroke="#fff" strokeWidth={Math.max(3, g * 0.08)} strokeLinecap="round" strokeLinejoin="round" opacity={0.85} /> : null}
      {set.length ? <circle cx={set[0][1] * g + g / 2} cy={set[0][0] * g + g / 2} r={g * 0.16} fill="#fff" /> : null}
    </svg>
  );
};

function MemoryPath({ d, f, look }: P) {
  const R0 = d.rounds as any[];
  const i = cur(R0, f, 'f0', 0);
  const r = R0[i];
  const n = r.path.length;
  const per = r.step * 60;
  const tag = <Tag look={look} text={`ROUND ${i + 1}/${R0.length} · ${n} STEPS`} y={420} />;
  if (f < r.fo) {
    const lit = f < r.fs ? 0 : f >= r.fo - 18 ? 0 : Math.min(n, Math.floor((f - r.fs) / per) + 1);
    return (
      <>
        {tag}
        <div style={{ position: 'absolute', left: CX - 300, top: 520 }}>
          <MiniGrid cells={r.path} size={600} lit={lit} color={look.accent} />
        </div>
      </>
    );
  }
  const rev = f >= r.fr;
  const left = 1 - Math.min(1, (f - r.fo) / (r.fr - r.fo));
  return (
    <>
      {tag}
      <div style={{ position: 'absolute', left: CX - 390, top: 480, width: 780, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 30 }}>
        {r.opts.map((o: number[][], k: number) => {
          const ok = k === r.correct;
          return (
            <div key={k} style={{ position: 'relative', padding: 14, borderRadius: 28, background: 'rgba(0,0,0,0.35)', border: `5px solid ${rev && ok ? GREEN : 'rgba(255,255,255,0.15)'}`, opacity: rev && !ok ? 0.3 : 1, boxShadow: rev && ok ? `0 0 40px ${GREEN}` : 'none', transform: `scale(${spr(f, r.fo + k * 4, 12)})` }}>
              <MiniGrid cells={o} size={332} lit={o.length} color="#4CC9F0" />
              <div style={{ position: 'absolute', left: 18, top: 10, fontFamily: look.title.font, fontWeight: 700, fontSize: 54, color: '#FFD166' }}>{'ABCD'[k]}</div>
            </div>
          );
        })}
      </div>
      {!rev ? (
        <div style={{ position: 'absolute', left: CX - 300, width: 600, top: 1300, height: 14, borderRadius: 7, background: 'rgba(255,255,255,0.12)' }}>
          <div style={{ width: `${left * 100}%`, height: '100%', borderRadius: 7, background: left < 0.3 ? RED : look.accent }} />
        </div>
      ) : null}
    </>
  );
}

// ------------------------------------------------------------------ I12 hoop

function Hoop({ d, f, look }: P) {
  const R0 = d.rounds as any[];
  const i = cur(R0, f, 'fp', 0);
  const r = R0[i];
  const k = f - r.f0;
  const n = r.by.length;
  const flying = k >= 0 && k < n;
  const by = k < 0 ? r.by[0] + Math.sin(f / 6) * 4 : r.by[Math.min(n - 1, k)];
  const hx = r.hx[Math.max(0, Math.min(n - 1, k))];
  const inside = flying && Math.hypot(r.bx - hx, by - r.hy) < r.R - r.r;
  return (
    <>
      <Tag look={look} text={`BALL ${i + 1}/${R0.length}`} y={420} />
      <svg width={936} height={1500} style={{ position: 'absolute', left: 0, top: 0 }}>
        <defs>
          <radialGradient id="ball" cx="0.35" cy="0.3" r="0.8">
            <stop offset="0" stopColor="#FFF4D6" />
            <stop offset="0.35" stopColor="#FF9F1C" />
            <stop offset="1" stopColor="#B5520B" />
          </radialGradient>
        </defs>
        {k < n ? <circle cx={r.bx} cy={by} r={r.r} fill="url(#ball)" style={{ filter: 'drop-shadow(0 8px 14px rgba(0,0,0,0.5))' }} /> : null}
        <circle cx={hx} cy={r.hy} r={r.R} fill="none" stroke={inside ? GREEN : '#EAFBF2'} strokeWidth={16} style={{ filter: inside ? `drop-shadow(0 0 20px ${GREEN})` : 'drop-shadow(0 0 8px rgba(255,255,255,0.5))' }} />
        <line x1={hx} y1={r.hy + r.R} x2={hx} y2={r.hy + r.R + 70} stroke="rgba(234,251,242,0.4)" strokeWidth={8} />
      </svg>
      {k < 0 ? <Tag look={look} text="GET READY" y={1150} color="#FFD166" /> : null}
      <Pop look={look} f={f} from={r.f0 + n} to={r.fh} text={`inside for ${r.inside.length} frame${r.inside.length === 1 ? '' : 's'}`} y={1130} color={r.inside.length <= 2 ? RED : GREEN} />
    </>
  );
}

// ------------------------------------------------------------------ I13 speed read

function SpeedRead({ d, f, look }: P) {
  const R0 = d.rounds as any[];
  const i = cur(R0, f, 'f0', 0);
  const r = R0[i];
  const tag = <Tag look={look} text={`ROUND ${i + 1}/${R0.length} · ${r.wpm} WORDS / MIN`} y={420} />;
  if (f < r.words[0][0]) {
    return (
      <>
        {tag}
        <div style={{ position: 'absolute', left: 0, width: 936, top: 760, textAlign: 'center', fontFamily: look.body, fontWeight: 800, fontSize: 70, color: '#FFD166' }}>GET READY…</div>
      </>
    );
  }
  if (f < r.fq) {
    let w = '';
    for (const [a, word] of r.words) if (f >= a && f < r.wend) w = word;
    return (
      <>
        {tag}
        <div style={{ position: 'absolute', left: 140, width: 656, top: 700, height: 220, borderTop: '4px solid rgba(255,255,255,0.15)', borderBottom: '4px solid rgba(255,255,255,0.15)' }} />
        <div style={{ position: 'absolute', left: 0, width: 936, top: 735, textAlign: 'center', fontFamily: look.title.font, fontWeight: 700, fontSize: 130, color: look.ink, letterSpacing: '-0.02em' }}>{w}</div>
      </>
    );
  }
  const rev = f >= r.fr;
  return (
    <>
      {tag}
      <div style={{ position: 'absolute', left: 60, width: 816, top: 560, textAlign: 'center', fontFamily: look.title.font, fontWeight: 700, fontSize: 76, color: look.ink, lineHeight: 1.1 }}>{r.q}</div>
      <div style={{ position: 'absolute', left: 120, width: 696, top: 760, display: 'flex', flexDirection: 'column', gap: 26 }}>
        {r.opts.map((o: string, k: number) => {
          const ok = k === r.correct;
          return (
            <div key={k} style={{ padding: '22px 30px', borderRadius: 26, background: rev && ok ? `${GREEN}33` : 'rgba(255,255,255,0.07)', border: `4px solid ${rev && ok ? GREEN : 'rgba(255,255,255,0.18)'}`, fontFamily: look.body, fontWeight: 800, fontSize: 52, color: look.ink, opacity: rev && !ok ? 0.35 : 1, transform: `scale(${spr(f, r.fq + 5 * k, 12)})` }}>
              <span style={{ color: '#FFD166', marginRight: 20 }}>{'ABC'[k]}</span>
              {o}
            </div>
          );
        })}
      </div>
    </>
  );
}

// ------------------------------------------------------------------ I14 stare at the dot

function Art({ scene }: { scene: string }) {
  const W0 = 860;
  const H0 = 900;
  if (scene === 'beach')
    return (
      <svg width={W0} height={H0}>
        <rect width={W0} height={520} fill="#FF7B54" />
        <rect y={260} width={W0} height={260} fill="#FFB26B" />
        <circle cx={430} cy={420} r={150} fill="#FFE15D" />
        <rect y={500} width={W0} height={200} fill="#0F6FFF" />
        <rect y={690} width={W0} height={210} fill="#FFD56F" />
        <rect x={660} y={360} width={30} height={420} fill="#6B3E26" transform="rotate(8 675 780)" />
        {[0, 60, 120, 180, 240, 300].map((a) => <ellipse key={a} cx={700} cy={360} rx={150} ry={34} fill="#11B04B" transform={`rotate(${a} 700 360) translate(110 0)`} />)}
      </svg>
    );
  if (scene === 'balloons')
    return (
      <svg width={W0} height={H0}>
        <rect width={W0} height={H0} fill="#1C8CFF" />
        {[[220, 300, '#FF2E2E'], [560, 230, '#FFE600'], [420, 560, '#14C75B'], [700, 600, '#FF2E9A']].map(([x, y, c], k) => (
          <g key={k}>
            <ellipse cx={Number(x)} cy={Number(y)} rx={130} ry={155} fill={String(c)} />
            <rect x={Number(x) - 30} y={Number(y) + 190} width={60} height={46} fill="#8B5A2B" />
            <line x1={Number(x) - 80} y1={Number(y) + 110} x2={Number(x) - 28} y2={Number(y) + 190} stroke="#333" strokeWidth={4} />
            <line x1={Number(x) + 80} y1={Number(y) + 110} x2={Number(x) + 28} y2={Number(y) + 190} stroke="#333" strokeWidth={4} />
          </g>
        ))}
      </svg>
    );
  if (scene === 'fruit')
    return (
      <svg width={W0} height={H0}>
        <rect width={W0} height={H0} fill="#F5F0E6" />
        <circle cx={260} cy={420} r={150} fill="#FF8A00" />
        <path d="M 520 300 Q 660 260 690 420 Q 640 560 520 540 Q 420 430 520 300 Z" fill="#E8112D" />
        <circle cx={440} cy={600} r={120} fill="#6CD000" />
        <path d="M 120 650 Q 300 820 560 700 Q 300 760 140 600 Z" fill="#FFE100" />
        {Array.from({ length: 9 }, (_, k) => <circle key={k} cx={650 + (k % 3) * 52} cy={620 + Math.floor(k / 3) * 52} r={34} fill="#7A1FA2" />)}
      </svg>
    );
  if (scene === 'rainbow')
    return (
      <svg width={W0} height={H0}>
        <rect width={W0} height={H0} fill="#28A9FF" />
        {['#FF1E1E', '#FF8C00', '#FFE600', '#13C24A', '#1E5BFF', '#7A2BFF'].map((c, k) => (
          <path key={k} d={`M ${60 + k * 40} 700 A ${370 - k * 40} ${370 - k * 40} 0 0 1 ${800 - k * 40} 700`} fill="none" stroke={c} strokeWidth={42} />
        ))}
        <path d={`M 0 660 Q 220 560 430 650 T ${W0} 620 L ${W0} ${H0} L 0 ${H0} Z`} fill="#16B34A" />
      </svg>
    );
  return (
    <svg width={W0} height={H0}>
      <rect width={W0} height={H0} fill="#0E2A6B" />
      <polygon points="430,300 860,180 860,420" fill="#FFE600" opacity={0.85} />
      <rect y={620} width={W0} height={280} fill="#0A7CFF" />
      <path d="M 0 560 Q 300 520 520 640 L 520 900 L 0 900 Z" fill="#119E3B" />
      {[0, 1, 2, 3, 4].map((k) => <rect key={k} x={370} y={340 + k * 60} width={120} height={60} fill={k % 2 ? '#FFFFFF' : '#FF1F1F'} />)}
      <rect x={385} y={260} width={90} height={80} fill="#FFE600" />
      <polygon points="360,260 430,200 500,260" fill="#FF1F1F" />
    </svg>
  );
}

function Stare({ d, f, look }: P) {
  const after = f >= d.fs;
  const prog = Math.max(0, Math.min(1, (f - d.f0) / (d.fs - d.f0)));
  const left = Math.max(0, Math.ceil((d.fs - f) / 60));
  return (
    <>
      <div style={{ position: 'absolute', left: 38, top: 420, width: 860, height: 900, borderRadius: 30, overflow: 'hidden', filter: after ? 'grayscale(1) contrast(0.9)' : 'invert(1) saturate(1.6)', boxShadow: '0 30px 80px rgba(0,0,0,0.5)' }}>
        <Art scene={d.scene} />
      </div>
      <svg width={936} height={1400} style={{ position: 'absolute', left: 0, top: 0 }}>
        <circle cx={468} cy={870} r={16} fill="#000" stroke="#fff" strokeWidth={5} />
        {!after && f >= d.f0 ? <circle cx={468} cy={870} r={44} fill="none" stroke="#fff" strokeWidth={6} strokeDasharray={2 * Math.PI * 44} strokeDashoffset={2 * Math.PI * 44 * prog} transform="rotate(-90 468 870)" opacity={0.9} /> : null}
      </svg>
      {!after && f >= d.f0 ? <Tag look={look} text={`DON'T MOVE YOUR EYES · ${left}`} y={1340} color="#FFD166" /> : null}
      {after ? <Tag look={look} text="KEEP STARING AT THE DOT…" y={1340} color="#FFD166" /> : null}
    </>
  );
}
