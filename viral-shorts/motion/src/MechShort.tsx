/* Physics mechanism shorts: draws the recording from engine/mech.py (never simulates).
 * Video frame -> sim frame through d.tmap (slow motion), positions interpolated between sim frames. */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Look } from './accounts';
import { Payoff, SAFE, Short, Spec, Title, lerp, lookOf, rnd, spr, useData } from './kit';

/* eslint-disable @typescript-eslint/no-explicit-any */
type Item = { k: string; m: string; b0: number; b1: number | null; rot: boolean; t: number[]; c?: string; r?: number; w?: number; h?: number; pts?: number[][]; segs?: number[][]; label?: string; teeth?: number; tx?: number; ty?: number };
type D = { id: string; spec: Spec; frames: number; tmap: number[]; static: any[]; items: Item[]; links: any[]; events: any[]; hud: any[]; steps: any[]; payoffAt: number; payoff: [string, string, string?]; [k: string]: any };

export const MechShort: React.FC<{ id: string }> = ({ id }) => {
  const d = useData<D>(id);
  if (!d) return null;
  return <Short id={id} render={(f) => <Scene d={d} f={f} />} />;
};

/** position of an item at sim frame s (interpolated); null when not alive */
function pose(it: Item, s: number): [number, number, number] | null {
  const s0 = Math.floor(s);
  if (s0 < it.b0 || (it.b1 !== null && s0 >= it.b1)) return null;
  const st = it.rot ? 3 : 2;
  const n = it.t.length / st;
  const i0 = Math.min(n - 1, s0 - it.b0);
  const i1 = Math.min(n - 1, i0 + 1);
  const a = s - s0;
  const g = (i: number, k: number) => it.t[i * st + k];
  const x = (g(i0, 0) + (g(i1, 0) - g(i0, 0)) * a) / 2;
  const y = (g(i0, 1) + (g(i1, 1) - g(i0, 1)) * a) / 2;
  const r = it.rot ? (g(i0, 2) + (g(i1, 2) - g(i0, 2)) * a) / 1000 : 0;
  return [x, y, r];
}

const valAt = (pts: number[][], s: number) => {
  let v = pts[0][1];
  for (const [f, x] of pts) {
    if (f <= s) v = x;
    else break;
  }
  return v;
};

const hexId = (c: string) => `pc${c.replace(/[^0-9a-zA-Z]/g, '')}`;

function fillOf(it: { m: string; c?: string; k?: string }, round: boolean): string {
  switch (it.m) {
    case 'steel':
    case 'saw':
      return round ? 'url(#steelR)' : 'url(#steelL)';
    case 'gold':
      return 'url(#goldR)';
    case 'brass':
      return 'url(#brassR)';
    case 'glass':
      return round ? 'url(#glassR)' : 'rgba(190,225,255,0.28)';
    case 'wood':
      return 'url(#woodL)';
    case 'hazard':
      return 'url(#haz)';
    case 'concrete':
      return '#3A3D42';
    case 'rubber':
    case 'plastic':
    case 'jelly':
      return it.c ? `url(#${hexId(it.c)})` : 'url(#steelR)';
    case 'gate':
      return `${it.c ?? '#00C2C7'}44`;
    default:
      return it.c ?? '#9AA3AE';
  }
}

const Defs: React.FC<{ colors: string[] }> = ({ colors }) => (
  <defs>
    <radialGradient id="steelR" cx="0.35" cy="0.3" r="0.75">
      <stop offset="0" stopColor="#FFFFFF" />
      <stop offset="0.25" stopColor="#C9D0D8" />
      <stop offset="0.7" stopColor="#6B737D" />
      <stop offset="1" stopColor="#2E3338" />
    </radialGradient>
    <linearGradient id="chromeL" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stopColor="#5A626C" />
      <stop offset="0.35" stopColor="#F2F5F8" />
      <stop offset="0.6" stopColor="#A7AFB9" />
      <stop offset="1" stopColor="#3D434A" />
    </linearGradient>
    <linearGradient id="steelL" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#D5DBE2" />
      <stop offset="0.45" stopColor="#8F98A3" />
      <stop offset="1" stopColor="#4B525B" />
    </linearGradient>
    <radialGradient id="goldR" cx="0.35" cy="0.3" r="0.75">
      <stop offset="0" stopColor="#FFFBE6" />
      <stop offset="0.3" stopColor="#FFD23F" />
      <stop offset="1" stopColor="#8A6400" />
    </radialGradient>
    <radialGradient id="brassR" cx="0.35" cy="0.3" r="0.8">
      <stop offset="0" stopColor="#FFF1C7" />
      <stop offset="0.4" stopColor="#C9A04A" />
      <stop offset="1" stopColor="#6E5017" />
    </radialGradient>
    <radialGradient id="glassR" cx="0.35" cy="0.3" r="0.8">
      <stop offset="0" stopColor="rgba(255,255,255,0.95)" />
      <stop offset="0.25" stopColor="rgba(190,230,255,0.55)" />
      <stop offset="1" stopColor="rgba(80,150,210,0.35)" />
    </radialGradient>
    <linearGradient id="woodL" x1="0" y1="0" x2="1" y2="0.3">
      <stop offset="0" stopColor="#E0A96D" />
      <stop offset="0.5" stopColor="#C68B59" />
      <stop offset="1" stopColor="#8B5A2B" />
    </linearGradient>
    <pattern id="haz" width="36" height="36" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="36" height="36" fill="#1C1C1C" />
      <rect width="18" height="36" fill="#FFC300" />
    </pattern>
    {colors.map((c) => (
      <radialGradient key={c} id={hexId(c)} cx="0.35" cy="0.3" r="0.8">
        <stop offset="0" stopColor="#FFFFFF" stopOpacity={0.95} />
        <stop offset="0.28" stopColor={c} />
        <stop offset="1" stopColor={c} stopOpacity={0.75} />
      </radialGradient>
    ))}
  </defs>
);

const Workshop: React.FC<{ look: Look; f: number }> = ({ look, f }) => (
  <AbsoluteFill style={{ background: `linear-gradient(180deg, #17191E 0%, ${look.bg} 55%, #08090B 100%)` }}>
    <AbsoluteFill style={{ backgroundImage: 'linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px)', backgroundSize: '120px 100%' }} />
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 45% at 45% ${30 + Math.sin(f / 400) * 1}%, ${look.glow} 0%, transparent 70%)` }} />
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse 90% 30% at 45% 78%, rgba(255,255,255,0.04) 0%, transparent 70%)' }} />
  </AbsoluteFill>
);

function Static({ s }: { s: any }) {
  if (s.k === 'seg')
    return (
      <g>
        <line x1={s.a[0]} y1={s.a[1]} x2={s.b[0]} y2={s.b[1]} stroke="#16181C" strokeWidth={s.w + 5} strokeLinecap="round" />
        <line x1={s.a[0]} y1={s.a[1]} x2={s.b[0]} y2={s.b[1]} stroke={s.m === 'concrete' ? '#4A4E55' : s.m === 'wood' ? '#B07A45' : s.m === 'glass' ? 'rgba(200,235,255,0.55)' : '#9AA3AE'} strokeWidth={s.w} strokeLinecap="round" />
        {s.m === 'steel' ? <line x1={s.a[0]} y1={s.a[1] - s.w * 0.22} x2={s.b[0]} y2={s.b[1] - s.w * 0.22} stroke="rgba(255,255,255,0.35)" strokeWidth={Math.max(1.5, s.w * 0.18)} strokeLinecap="round" /> : null}
      </g>
    );
  if (s.k === 'peg') return <circle cx={s.x} cy={s.y} r={s.r} fill={s.m === 'brass' ? 'url(#brassR)' : 'url(#steelR)'} />;
  if (s.k === 'poly') return <polygon points={s.pts.map((p: number[]) => p.join(',')).join(' ')} fill={s.m === 'wood' ? 'url(#woodL)' : s.m === 'concrete' ? '#3A3D42' : s.m === 'glass' ? 'rgba(190,225,255,0.2)' : 'url(#steelL)'} stroke="#16181C" strokeWidth={2} />;
  if (s.k === 'bar')
    return (
      <g>
        <rect x={s.x0} y={s.y - 10} width={s.x1 - s.x0} height={20} rx={10} fill="url(#steelL)" stroke="#16181C" strokeWidth={3} />
      </g>
    );
  if (s.k === 'glow') return <rect x={s.x - 14} y={s.y - s.h / 2} width={28} height={s.h} rx={10} fill="none" stroke="#38EF7D" strokeWidth={4} opacity={0.0} />;
  if (s.k === 'rect') return <rect x={s.x} y={s.y} width={s.w} height={s.h} rx={s.rx ?? 8} fill={s.fill ?? 'rgba(255,255,255,0.05)'} stroke={s.stroke ?? 'none'} strokeWidth={s.sw ?? 0} />;
  if (s.k === 'label') return <text x={s.x} y={s.y} textAnchor="middle" fontFamily="Inter" fontWeight={800} fontSize={s.size ?? 28} fill={s.color ?? '#F4F1EA'}>{s.text}</text>;
  return null;
}

function Body({ it, p, f }: { it: Item; p: [number, number, number]; f: number }) {
  const [x, y, a] = p;
  const deg = (a * 180) / Math.PI;
  if (it.m === 'hidden') return null;
  if (it.k === 'ball') {
    const r = it.r ?? 10;
    return (
      <g>
        <circle cx={x} cy={y} r={r} fill={fillOf(it, true)} stroke={it.m === 'glass' ? 'rgba(230,245,255,0.8)' : 'none'} strokeWidth={it.m === 'glass' ? 1.5 : 0} />
        {it.label ? <text x={x} y={y + r * 0.32} textAnchor="middle" fontFamily="Inter" fontWeight={800} fontSize={r * 0.9} fill="#111">{it.label}</text> : null}
      </g>
    );
  }
  if (it.k === 'saw') {
    const r = it.r ?? 50;
    const n = it.teeth ?? 14;
    const pts = Array.from({ length: n * 2 }, (_, k) => {
      const rr = k % 2 ? r * 0.84 : r * 1.08;
      const an = (k / (n * 2)) * Math.PI * 2;
      return `${Math.cos(an) * rr},${Math.sin(an) * rr}`;
    }).join(' ');
    return (
      <g transform={`translate(${x} ${y}) rotate(${deg})`}>
        <polygon points={pts} fill="url(#steelL)" stroke="#2A2E33" strokeWidth={2} />
        <circle r={r * 0.62} fill="none" stroke="rgba(255,255,255,0.25)" strokeWidth={3} />
        <circle r={r * 0.22} fill="#C1121F" />
      </g>
    );
  }
  if (it.k === 'gear') {
    const r = it.r ?? 100;
    const n = it.teeth ?? 12;
    return (
      <g transform={`translate(${x} ${y}) rotate(${deg})`}>
        {Array.from({ length: n }, (_, k) => (
          <rect key={k} x={-14} y={-r - 24} width={28} height={40} rx={4} fill="url(#steelL)" stroke="#2A2E33" strokeWidth={2} transform={`rotate(${(k * 360) / n})`} />
        ))}
        <circle r={r} fill="url(#steelR)" stroke="#2A2E33" strokeWidth={3} />
        <circle r={r * 0.3} fill="#2A2E33" />
        <rect x={-6} y={-r * 0.9} width={12} height={r * 0.6} fill="rgba(0,0,0,0.35)" />
      </g>
    );
  }
  if (it.k === 'box') {
    const w = it.w ?? 10;
    const h = it.h ?? 10;
    const gate = it.m === 'gate';
    return (
      <g transform={`translate(${x} ${y}) rotate(${deg})`}>
        <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={gate ? 18 : Math.min(6, h / 4)} fill={fillOf(it, false)} stroke={gate ? it.c : it.m === 'glass' ? 'rgba(230,245,255,0.85)' : '#16181C'} strokeWidth={gate ? 3 : 2} style={gate ? { filter: `drop-shadow(0 0 10px ${it.c})` } : undefined} />
        {it.m === 'wood' ? <line x1={-w / 2 + 4} y1={-h * 0.15} x2={w / 2 - 4} y2={-h * 0.1} stroke="rgba(90,50,20,0.35)" strokeWidth={2} /> : null}
        {it.label ? <text x={0} y={gate ? 11 : h * 0.18} textAnchor="middle" fontFamily="Inter" fontWeight={900} fontSize={gate ? 30 : Math.min(h * 0.6, 34)} fill={gate ? '#FFFFFF' : '#111'} style={{ paintOrder: 'stroke' }} stroke="rgba(0,0,0,0.55)" strokeWidth={gate ? 4 : 0}>{it.label}</text> : null}
      </g>
    );
  }
  if (it.k === 'press') {
    const w = it.w ?? 600;
    const h = it.h ?? 60;
    return (
      <g>
        <rect x={x - 70} y={300} width={140} height={Math.max(0, y - h / 2 - 300)} fill="url(#chromeL)" stroke="#16181C" strokeWidth={3} />
        <rect x={x - 200} y={300} width={400} height={70} rx={10} fill="#2B2E33" stroke="#16181C" strokeWidth={3} />
        <rect x={x - w / 2} y={y - h / 2} width={w} height={h} rx={6} fill="url(#steelL)" stroke="#16181C" strokeWidth={3} />
        <rect x={x - w / 2} y={y + h / 2 - 12} width={w} height={12} fill="url(#haz)" opacity={0.9} />
      </g>
    );
  }
  if (it.k === 'poly' || it.k === 'shard') {
    return (
      <g transform={`translate(${x} ${y}) rotate(${deg})`}>
        <polygon points={(it.pts ?? []).map((q) => q.join(',')).join(' ')} fill={fillOf(it, false)} stroke={it.m === 'glass' ? 'rgba(235,248,255,0.9)' : '#16181C'} strokeWidth={it.m === 'glass' ? 1.6 : 2} strokeLinejoin="round" />
      </g>
    );
  }
  if (it.k === 'segs') {
    return (
      <g transform={`translate(${x} ${y}) rotate(${deg})`}>
        {(it.segs ?? []).map((s, k) => (
          <g key={k}>
            <line x1={s[0]} y1={s[1]} x2={s[2]} y2={s[3]} stroke="#16181C" strokeWidth={(it.w ?? 10) + 5} strokeLinecap="round" />
            {/* a gradient on a perfectly straight line has a zero-size box and paints nothing, so steel is a flat colour */}
            <line x1={s[0]} y1={s[1]} x2={s[2]} y2={s[3]} stroke={it.m === 'steel' ? '#A9B2BC' : fillOf(it, false)} strokeWidth={it.w ?? 10} strokeLinecap="round" />
            {it.m === 'steel' ? <line x1={s[0]} y1={s[1]} x2={s[2]} y2={s[3]} stroke="rgba(255,255,255,0.35)" strokeWidth={Math.max(1.5, (it.w ?? 10) * 0.25)} strokeLinecap="round" /> : null}
          </g>
        ))}
      </g>
    );
  }
  void f;
  return null;
}

function Events({ d, s, f }: { d: D; s: number; f: number }) {
  return (
    <>
      {d.events.map((e: any[], i: number) => {
        const [ef, kind, x, y, extra, size] = e;
        const age = s - ef;
        if (age < 0) return null;
        if (kind === 'pop' || kind === 'fizz') {
          if (age > 26) return null;
          const p = age / 26;
          const col = typeof extra === 'string' && extra.startsWith('#') ? extra : '#E9E4D8';
          return (
            <g key={i} opacity={1 - p}>
              <circle cx={x} cy={y} r={(size ?? 12) * (1 + p * 2.4)} fill="none" stroke="#fff" strokeWidth={3 * (1 - p)} />
              {Array.from({ length: 9 }, (_, k) => {
                const an = (k / 9) * Math.PI * 2 + rnd(i + k) * 0.6;
                const dd = (size ?? 12) * (0.6 + p * 3.2) * (0.7 + rnd(i * 3 + k) * 0.6);
                return <circle key={k} cx={x + Math.cos(an) * dd} cy={y + Math.sin(an) * dd + p * p * 60} r={(size ?? 12) * 0.28 * (1 - p)} fill={col} />;
              })}
            </g>
          );
        }
        if (kind === 'flash') {
          if (age > 18) return null;
          const p = age / 18;
          return <circle key={i} cx={x} cy={y} r={(size ?? 30) * (0.4 + p * 1.6)} fill="none" stroke={extra ?? '#fff'} strokeWidth={6 * (1 - p)} opacity={1 - p} />;
        }
        if (kind === 'crack' || kind === 'shatter') {
          if (age > 30) return null;
          const p = age / 30;
          return (
            <g key={i} opacity={1 - p}>
              {Array.from({ length: 8 }, (_, k) => {
                const an = (k / 8) * Math.PI * 2 + rnd(i + k);
                const L = 20 + p * 70 * (0.5 + rnd(k + i * 7));
                return <line key={k} x1={x} y1={y} x2={x + Math.cos(an) * L} y2={y + Math.sin(an) * L} stroke={k % 2 ? '#FFD23F' : '#FFFFFF'} strokeWidth={3} strokeLinecap="round" />;
              })}
            </g>
          );
        }
        if (kind === 'ding') {
          if (age > 50) return null;
          const p = age / 50;
          return (
            <g key={i} opacity={1 - p}>
              {[0, 1, 2].map((k) => (
                <circle key={k} cx={x} cy={y} r={30 + (p * 160 + k * 30)} fill="none" stroke="#FFD23F" strokeWidth={5 * (1 - p)} />
              ))}
            </g>
          );
        }
        if (kind === 'pull') {
          if (age > 30) return null;
          const p = age / 30;
          const [w, h] = extra as number[];
          return <rect key={i} x={x - (w * (1 + p)) / 2} y={y - (h * (1 + p)) / 2} width={w * (1 + p)} height={h * (1 + p)} rx={4} fill="url(#woodL)" stroke="#16181C" strokeWidth={2} opacity={1 - p} />;
        }
        if (kind === 'aim') {
          if (age > 40) return null;
          return <circle key={i} cx={x} cy={y} r={34 + Math.sin(f / 3) * 4} fill="none" stroke="#FF4D6D" strokeWidth={5} strokeDasharray="10 8" />;
        }
        if (kind === 'warn') {
          const [w0] = (extra as number[]) ?? [80];
          if (age > 40) return null;
          return <rect key={i} x={x} y={y - 18} width={w0} height={36} rx={8} fill="#FF4D6D" opacity={0.25 + 0.35 * (Math.floor(age / 5) % 2)} />;
        }
        return null;
      })}
    </>
  );
}

function Hud({ d, s, f, look }: { d: D; s: number; f: number; look: Look }) {
  return (
    <>
      {d.hud.map((h: any, i: number) => {
        if (h.type === 'num') {
          const v = valAt(h.pts, s);
          return (
            <div key={i} style={{ position: 'absolute', left: h.x - 250, width: 500, top: h.y - h.size * (h.label ? 1.3 : 0.9), textAlign: 'center', fontFamily: look.body, color: h.color }}>
              {h.label ? <div style={{ fontWeight: 800, fontSize: Math.max(18, h.size * 0.32), letterSpacing: '0.16em', color: look.sub }}>{h.label}</div> : null}
              <div style={{ fontFamily: look.title.font, fontSize: h.size, lineHeight: 1, fontVariantNumeric: 'tabular-nums', textShadow: '0 4px 18px rgba(0,0,0,0.6)' }}>
                {v}
                {h.suffix}
              </div>
            </div>
          );
        }
        if (h.type === 'text') {
          if (s < (h.f0 ?? 0) || (h.f1 != null && s >= h.f1)) return null;
          return <div key={i} style={{ position: 'absolute', left: h.x - 150, width: 300, top: h.y - h.size * 0.8, textAlign: 'center', fontFamily: look.body, fontWeight: 800, fontSize: h.size, color: h.color }}>{h.text}</div>;
        }
        if (h.type === 'teams') {
          return (
            <div key={i} style={{ position: 'absolute', left: 40, width: SAFE.right - 40, top: h.y, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 10 }}>
              {h.items.map((t: any, k: number) => {
                const v = valAt(t.pts, s);
                const out = v === 0;
                return (
                  <div key={k} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '6px 14px', borderRadius: 99, background: 'rgba(0,0,0,0.5)', border: `2px solid ${out ? 'rgba(255,255,255,0.12)' : t.color}`, opacity: out ? 0.35 : 1, fontFamily: look.body, fontWeight: 800, fontSize: 24, color: look.ink }}>
                    <div style={{ width: 20, height: 20, borderRadius: 10, background: t.color }} />
                    {t.name}
                    {typeof v === 'number' && t.showNum !== false ? <span style={{ color: t.color }}>{v}</span> : null}
                  </div>
                );
              })}
            </div>
          );
        }
        if (h.type === 'gauge') {
          const v = valAt(h.pts, s);
          const p = Math.min(1, v / h.max);
          return (
            <div key={i} style={{ position: 'absolute', left: h.x, top: h.y, width: 70, height: h.h }}>
              <div style={{ position: 'absolute', left: 18, top: 0, width: 34, height: h.h, borderRadius: 17, background: 'rgba(255,255,255,0.08)', border: '2px solid rgba(255,255,255,0.2)', overflow: 'hidden' }}>
                <div style={{ position: 'absolute', bottom: 0, width: '100%', height: `${p * 100}%`, background: `linear-gradient(0deg, #FFD23F, ${p > 0.85 ? '#FF4D6D' : '#FF8C42'})` }} />
              </div>
              <div style={{ position: 'absolute', left: -20, width: 110, top: h.h + 10, textAlign: 'center', fontFamily: look.title.font, fontSize: 52, color: '#FFD23F', fontVariantNumeric: 'tabular-nums' }}>{v}</div>
              <div style={{ position: 'absolute', left: -20, width: 110, top: h.h + 68, textAlign: 'center', fontFamily: look.body, fontWeight: 800, fontSize: 22, letterSpacing: '0.14em', color: look.sub }}>{h.label}</div>
            </div>
          );
        }
        if (h.type === 'curve') {
          if (s < h.f0) return null;
          const n = h.counts.length;
          const tot = h.counts.reduce((a: number, b: number) => a + b, 0);
          const mean = h.counts.reduce((a: number, b: number, k: number) => a + b * k, 0) / tot;
          const sd = Math.sqrt(h.counts.reduce((a: number, b: number, k: number) => a + b * (k - mean) ** 2, 0) / tot);
          const bw = (h.x1 - h.x0) / n;
          const peak = Math.max(...h.counts);
          const hmax = 300;
          const pts = Array.from({ length: 120 }, (_, k) => {
            const xx = (k / 119) * (n - 1);
            const g = Math.exp(-0.5 * ((xx - mean) / sd) ** 2);
            return `${h.x0 + (xx + 0.5) * bw},${h.base - g * hmax * (tot / (sd * Math.sqrt(2 * Math.PI))) / peak}`;
          }).join(' ');
          const p = lerp(s, h.f0, h.f0 + 30);
          return (
            <svg key={i} width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
              <polyline points={pts} fill="none" stroke="#FFD23F" strokeWidth={6} strokeDasharray={3000} strokeDashoffset={3000 * (1 - p)} style={{ filter: 'drop-shadow(0 0 10px #FFD23F)' }} />
            </svg>
          );
        }
        void f;
        return null;
      })}
    </>
  );
}

const Steps: React.FC<{ look: Look; steps: any[]; t: number }> = ({ look, steps, t }) => {
  const s = steps.find((x) => t >= x.t0 && t < x.t1 && x.text);
  if (!s) return null;
  const p = spr(t * 60, s.t0 * 60, 13);
  const out = lerp(t, s.t1 - 0.25, s.t1, 0, 1);
  return (
    <div style={{ position: 'absolute', left: 50, width: SAFE.right - 50, top: 1220, textAlign: 'center', opacity: Math.min(1, p * 1.4) * (1 - out), transform: `translateY(${(1 - p) * 30}px)` }}>
      <div style={{ display: 'inline-block', padding: '14px 30px', borderRadius: 24, background: 'rgba(0,0,0,0.55)' }}>
        <div style={{ fontFamily: look.body, fontWeight: 800, fontSize: 56, lineHeight: 1.1, color: look.ink }}>{s.text}</div>
        {s.sub ? <div style={{ fontFamily: look.body, fontWeight: 600, fontSize: 32, color: look.sub, marginTop: 6 }}>{s.sub}</div> : null}
      </div>
    </div>
  );
};

const Scene: React.FC<{ d: D; f: number }> = ({ d, f }) => {
  const look = lookOf(d.spec);
  const s = d.tmap[Math.min(d.tmap.length - 1, f)];
  const colors = Array.from(new Set(d.items.filter((it) => it.c).map((it) => it.c as string)));
  let shake = 0;
  for (const e of d.events) if (e[1] === 'shake' && s >= e[0] && s < e[0] + 30) shake = (e[5] ?? 20) * (1 - (s - e[0]) / 30);
  const sx = shake ? (rnd(f * 7) - 0.5) * shake : 0;
  const sy = shake ? (rnd(f * 11) - 0.5) * shake : 0;
  const alive: [Item, [number, number, number]][] = [];
  for (const it of d.items) {
    const p = pose(it, s);
    if (p) alive.push([it, p]);
  }
  const many = alive.length > 260;
  const P = Math.round(d.payoffAt * 60);
  const slow = f > 0 && d.tmap[f] - d.tmap[f - 1] < 0.9 && d.tmap[f] - d.tmap[f - 1] > 0.01;
  return (
    <AbsoluteFill>
      <Workshop look={look} f={f} />
      <svg width={1080} height={1920} style={{ position: 'absolute', left: sx, top: sy }}>
        <Defs colors={colors} />
        {d.static.map((st: any, i: number) => <Static key={i} s={st} />)}
        {d.links.map((L: any, i: number) => {
          const a = pose(d.items[L.a], s);
          const b = pose(d.items[L.b], s);
          if (!a || !b || (L.b1 !== null && s >= L.b1)) return null;
          const st = L.s[Math.max(0, Math.min(L.s.length - 1, Math.floor(s) - L.f0))] / 100;
          const col = st < 0.5 ? `rgb(${200 + st * 110}, ${205 - st * 60}, ${215 - st * 300})` : `rgb(255, ${Math.max(40, 230 - (st - 0.5) * 380)}, ${Math.max(40, 60 - st * 40)})`;
          return <line key={i} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={col} strokeWidth={L.w} strokeLinecap="round" style={st > 0.7 ? { filter: `drop-shadow(0 0 8px ${col})` } : undefined} />;
        })}
        {alive.filter(([it]) => it.tx !== undefined).map(([it, p], i) => <line key={`t${i}`} x1={it.tx} y1={it.ty} x2={p[0]} y2={p[1]} stroke="rgba(230,230,230,0.55)" strokeWidth={2.5} />)}
        <g style={many ? undefined : { filter: 'drop-shadow(0 10px 8px rgba(0,0,0,0.45))' }}>
          {alive.map(([it, p], i) => <Body key={i} it={it} p={p} f={f} />)}
        </g>
        {(d.blobs ?? []).map((bl: any, i: number) => {
          const pts = bl.idx.map((k: number) => pose(d.items[k], s)).filter(Boolean) as [number, number, number][];
          if (pts.length < 3 || (bl.b1 != null && s >= bl.b1)) return null;
          const path = pts.map((p, k) => {
            const q = pts[(k + 1) % pts.length];
            const mx = (p[0] + q[0]) / 2;
            const my = (p[1] + q[1]) / 2;
            return k === 0 ? `M ${mx} ${my}` : `Q ${p[0]} ${p[1]} ${mx} ${my}`;
          });
          const first = pts[0];
          const q1 = pts[1];
          path.push(`Q ${first[0]} ${first[1]} ${(first[0] + q1[0]) / 2} ${(first[1] + q1[1]) / 2} Z`);
          return <path key={`b${i}`} d={path.join(' ')} fill={bl.fill} stroke={bl.stroke} strokeWidth={4} opacity={bl.opacity ?? 1} />;
        })}
        <Events d={d} s={s} f={f} />
      </svg>
      <Hud d={d} s={s} f={f} look={look} />
      {slow && f < P ? <div style={{ position: 'absolute', left: 60, top: 400, fontFamily: look.body, fontWeight: 900, fontSize: 30, letterSpacing: '0.2em', color: '#FF4D6D' }}>SLOW MOTION ×{Math.round(1 / (d.tmap[f] - d.tmap[f - 1]))}</div> : null}
      <Steps look={look} steps={d.steps} t={f / 60} />
      <Title look={look} text={d.spec.title} f={f} day={d.spec.day} />
      <Payoff look={look} f={f} at={P} text={d.payoff[0]} sub={d.payoff[1]} color={d.payoff[2]} y={640} />
      {/* the counters own the bottom of the frame here, so the watermark sits under the title */}
      <div style={{ position: 'absolute', left: 0, width: SAFE.right + 40, top: 362, textAlign: 'center', fontFamily: look.body, fontWeight: 700, fontSize: 26, color: look.sub, letterSpacing: '0.06em' }}>{look.handle}</div>
    </AbsoluteFill>
  );
};
