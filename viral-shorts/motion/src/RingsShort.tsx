/* 1000 Rings: a ball escapes 1000 nested rings that share one opening; every escape pops a meme word
 * (and plays its meme sound, built in rings.py). The view zooms out forever: the ring the ball is in is
 * always ~R0 px, outer rings fan out to the screen edge, escaped rings shrink away into the centre.
 * Positions come from rings.py; this file only draws. */
import React, { useLayoutEffect, useMemo, useRef } from 'react';
import { AbsoluteFill } from 'remotion';
import { Handle, Short, Spec, lookOf, rnd, spr, useData } from './kit';
import { F } from './accounts';

type D = { id: string; spec: Spec; frames: number; g: number; rb: number; gap: number; n: number; pos: number[][]; escapes: number[][]; words: string[]; payoffAt: number };

const CX = 540, CY = 1010, R0 = 300;
const POP = ['#FFD166', '#FF4D6D', '#4CC9F0', '#38EF7D', '#B892FF', '#FF9F1C'];

export const RingsShort: React.FC<{ id: string }> = ({ id }) => {
  const d = useData<D>(id);
  const pre = useMemo(() => {
    if (!d) return null;
    // smoothed zoom (rings counted so far, eased) and the rush combo per frame
    const z = new Float32Array(d.frames);
    let acc = 0;
    for (let f = 0; f < d.frames; f++) {
      const c = d.pos[Math.min(f, d.pos.length - 1)][2];
      acc += (c - acc) * 0.22;
      z[f] = acc;
    }
    const combo = new Int16Array(d.frames);
    const byFrame = new Map<number, number>();
    for (const e of d.escapes) byFrame.set(e[0], (byFrame.get(e[0]) ?? 0) + 1);
    let run = 0, lastF = -99;
    for (let f = 0; f < d.frames; f++) {
      const k = byFrame.get(f) ?? 0;
      if (k) {
        run = f - lastF <= 6 ? run + k : k;
        lastF = f;
      } else if (f - lastF > 6) run = 0;
      combo[f] = run;
    }
    return { z, combo };
  }, [d]);
  if (!d || !pre) return null;
  return <Short id={id} render={(f) => <Scene d={d} pre={pre} f={f} />} />;
};

const Scene: React.FC<{ d: D; pre: { z: Float32Array; combo: Int16Array }; f: number }> = ({ d, pre, f }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const look = lookOf(d.spec);
  const fi = Math.min(f, d.pos.length - 1);
  const [bx, by, count, phi] = d.pos[fi];
  const zc = pre.z[Math.min(f, d.frames - 1)];
  const P = Math.round(d.payoffAt * 60);
  const done = f >= P;
  // shake from how many rings fell in the last few frames
  let recent = 0;
  for (const e of d.escapes) if (e[0] <= f && e[0] > f - 5) recent++;
  const sh = Math.min(14, recent * 2.2) + (done && f < P + 25 ? 16 * (1 - (f - P) / 25) : 0);
  const sx = sh ? (rnd(f * 1.7) - 0.5) * 2 * sh : 0;
  const sy = sh ? (rnd(f * 3.1 + 2) - 0.5) * 2 * sh : 0;

  useLayoutEffect(() => {
    const c = ref.current;
    if (!c) return;
    const g = c.getContext('2d')!;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, 1080, 1920);
    g.translate(CX + sx, CY + sy);
    const lo = Math.max(0, Math.floor(zc) - 40);
    for (let k = lo; k < d.n; k++) {
      const r = R0 * Math.pow(d.g, k - zc);
      if (r > 1500) break;
      if (r < 4) continue;
      const escaped = k < count;
      const a = escaped ? Math.max(0, 1 - (count - k) / 30) * 0.5 : Math.max(0.25, 1 - (k - count) / 140);
      if (a <= 0.01) continue;
      const hue = (k * 3.6) % 360;
      const cur = k === count;
      g.beginPath();
      g.arc(0, 0, r, phi + d.gap / 2, phi - d.gap / 2 + Math.PI * 2);
      g.strokeStyle = `hsla(${hue}, 90%, ${cur ? 68 : 58}%, ${a})`;
      g.lineWidth = cur ? 7 : Math.max(1.4, 2.6 * Math.min(1.6, r / R0));
      g.shadowColor = cur ? `hsla(${hue}, 100%, 60%, 0.9)` : 'transparent';
      g.shadowBlur = cur ? 22 : 0;
      g.stroke();
    }
    g.shadowBlur = 0;
    // the opening: a soft wedge of light along the common gap
    const grad = g.createRadialGradient(0, 0, R0 * 0.8, 0, 0, 1400);
    grad.addColorStop(0, 'rgba(255,255,255,0.10)');
    grad.addColorStop(1, 'rgba(255,255,255,0)');
    g.beginPath();
    g.moveTo(0, 0);
    g.arc(0, 0, 1400, phi - d.gap / 2, phi + d.gap / 2);
    g.closePath();
    g.fillStyle = grad;
    g.fill();
    // ball + trail
    const s = R0 * Math.pow(d.g, count - zc);
    for (let t = 8; t >= 1; t--) {
      const q = d.pos[Math.max(0, fi - t)];
      const sc = R0 * Math.pow(d.g, q[2] - pre.z[Math.max(0, f - t)]);
      g.beginPath();
      g.arc(q[0] * sc, q[1] * sc, d.rb * s * (1 - t / 11), 0, Math.PI * 2);
      g.fillStyle = `rgba(255,255,255,${0.05 + 0.04 * (8 - t)})`;
      g.fill();
    }
    g.beginPath();
    g.arc(bx * s, by * s, d.rb * s, 0, Math.PI * 2);
    g.fillStyle = '#FFFFFF';
    g.shadowColor = 'rgba(255,255,255,0.9)';
    g.shadowBlur = 26;
    g.fill();
    g.shadowBlur = 0;
  });

  // meme words: the newest pops big at the opening, older ones shrink and fade
  const pops = [] as { e: number[]; age: number; i: number }[];
  for (let i = d.escapes.length - 1; i >= 0 && pops.length < 4 && !done; i--) {
    const e = d.escapes[i];
    if (e[0] > f) continue;
    if (f - e[0] > 26) break;
    pops.push({ e, age: f - e[0], i });
  }
  const combo = pre.combo[Math.min(f, d.frames - 1)];
  const title = String(d.spec.title);
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse 90% 60% at 50% 52%, #12082A 0%, #07040F 75%)', overflow: 'hidden' }}>
      <canvas ref={ref} width={1080} height={1920} style={{ position: 'absolute', inset: 0 }} />
      {pops.reverse().map(({ e, age, i }, k, arr) => {
        const newest = k === arr.length - 1;
        const depth = arr.length - 1 - k;  // 0 = newest
        const p = depth === 0 ? 0.85 + 0.15 * spr(f, e[0], 8, 0.4) : 1;
        // the newest word fills the empty middle of the ring; older ones drift up and fade
        const x = CX + sx + (rnd(i * 4.1) - 0.5) * 60;
        const y = CY - 30 + sy - depth * 70 - age * 2;
        const fade = Math.max(0, 1 - age / 26);
        const col = POP[i % POP.length];
        const w = d.words[e[2]];
        return (
          <div key={i} style={{ position: 'absolute', left: x - 450, top: y - 90, width: 900, textAlign: 'center',
            transform: `rotate(${(rnd(i * 9.3) - 0.5) * 22}deg) scale(${(newest ? 1 : 0.55) * p})`, opacity: newest ? Math.min(1, fade * 2) : fade * 0.5,
            fontFamily: F.anton, fontSize: w.length > 5 ? 150 : 180, lineHeight: 1, color: col, WebkitTextStroke: '8px #0A0612', paintOrder: 'stroke fill',
            textShadow: `0 10px 0 #0A0612, 0 0 40px ${col}99`, letterSpacing: '0.02em' }}>{w}!</div>
        );
      })}
      {/* title + counter */}
      <div style={{ position: 'absolute', left: 50, width: 900, top: 120, textAlign: 'center', fontFamily: F.anton, fontSize: 84, lineHeight: 1.0, color: '#FFFFFF', textTransform: 'uppercase',
        textShadow: '0 6px 0 #000, 0 0 40px rgba(184,146,255,0.5)' }}>{title}</div>
      <div style={{ position: 'absolute', left: 50, width: 900, top: 330, textAlign: 'center' }}>
        <span style={{ display: 'inline-block', padding: '10px 30px', borderRadius: 18, background: 'rgba(255,255,255,0.08)', border: '2px solid rgba(255,255,255,0.18)',
          fontFamily: F.grotesk, fontWeight: 700, fontSize: 46, color: '#FFFFFF', letterSpacing: '0.04em' }}>
          RINGS <span style={{ color: '#FFD166' }}>{String(Math.min(count, d.n)).padStart(4, '0')}</span>/{d.n}
        </span>
      </div>
      {combo >= 5 && !done ? (
        <div style={{ position: 'absolute', left: 0, right: 0, top: 430, textAlign: 'center', fontFamily: F.anton, fontSize: 64 + Math.min(40, combo / 2), color: '#FF4D6D',
          WebkitTextStroke: '4px #0A0612', paintOrder: 'stroke fill', transform: `scale(${1 + 0.06 * Math.sin(f * 1.3)})`, textShadow: '0 6px 0 #0A0612' }}>COMBO x{combo}</div>
      ) : null}
      {done ? (
        <div style={{ position: 'absolute', left: 40, width: 1000, top: 760, textAlign: 'center', transform: `scale(${0.5 + 0.5 * spr(f, P, 9, 0.6)})` }}>
          <div style={{ fontFamily: F.anton, fontSize: 150, color: '#FFD166', WebkitTextStroke: '7px #0A0612', paintOrder: 'stroke fill', textShadow: '0 10px 0 #0A0612' }}>1000/1000</div>
          <div style={{ fontFamily: F.anton, fontSize: 90, color: '#FFFFFF', WebkitTextStroke: '5px #0A0612', paintOrder: 'stroke fill' }}>IT ESCAPED!</div>
        </div>
      ) : null}
      <Handle look={look} />
    </AbsoluteFill>
  );
};
