/* Magic Ball cup shuffle, arcade look (270 x 480 pixel canvas x4, pixel font, CRT).
 * Every cup position comes from cups.py (tracked swaps), so the reveal is honest. */
import React, { useLayoutEffect, useMemo, useRef } from 'react';
import { AbsoluteFill } from 'remotion';
import { loadFont } from '@remotion/google-fonts/PressStart2P';
import { Short, Spec, rnd, useData } from './kit';

const PX = loadFont().fontFamily;
const LW = 270, LH = 480, S = 4;
type Move = { f0: number; f1: number; m: [number, number, number, number][] }; // cup, from, to, arc
type Level = { fIn: number; fLift: number; fDown: number; moves: Move[]; fGuess: number; fReveal: number; fEnd: number; ball: number; start: number; final: number };
type D = { id: string; spec: Spec; frames: number; payoffAt: number; payoff: string[]; slots: number[]; levels: Level[]; cupY: number };

const VOTE = [
  { label: 'LIKE', color: '#FC3060' },
  { label: 'REPOST', color: '#38EF7D' },
  { label: 'COMMENT', color: '#3CBCFC' },
];
const ICON: string[][] = [
  ['.XX.XX.', 'XXXXXXX', 'XXXXXXX', '.XXXXX.', '..XXX..', '...X...'],
  ['..X....', '.XXXXX.', '..X..X.', '.X..X..', '.XXXXX.', '....X..'],
  ['.XXXXX.', 'X.....X', 'X.X.X.X', 'X.....X', '.XXXXX.', '.X.....'],
];
const ease = (u: number) => (u < 0.5 ? 2 * u * u : 1 - (-2 * u + 2) ** 2 / 2);
const clamp01 = (u: number) => Math.max(0, Math.min(1, u));

export const CupsShort: React.FC<{ id: string }> = ({ id }) => {
  const d = useData<D>(id);
  if (!d) return null;
  return <Short id={id} render={(f) => <Scene d={d} f={f} />} />;
};

/** cup positions (x, y-offset, z) for every cup at frame f inside a level */
function cupState(d: D, lv: Level, f: number) {
  const slotOf = [0, 1, 2];
  const st = [0, 1, 2].map((c) => ({ c, x: d.slots[c], dy: 0, z: 0 }));
  for (const mv of lv.moves) {
    if (f >= mv.f1) { for (const [c, , to] of mv.m) slotOf[c] = to; continue; }
    if (f < mv.f0) break;
    const u = ease(clamp01((f - mv.f0) / (mv.f1 - mv.f0)));
    for (const [c, from, to, arc] of mv.m) {
      st[c].x = d.slots[from] + (d.slots[to] - d.slots[from]) * u;
      st[c].dy = Math.sin(Math.PI * u) * (arc > 0 ? 10 : arc < 0 ? -12 : 0);
      st[c].z = arc;
    }
    for (const c of [0, 1, 2]) if (!mv.m.some((q) => q[0] === c)) st[c].x = d.slots[slotOf[c]];
    return { st, slotOf };
  }
  for (const c of [0, 1, 2]) st[c].x = d.slots[slotOf[c]];
  return { st, slotOf };
}

const Scene: React.FC<{ d: D; f: number }> = ({ d, f }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const buf = useMemo(() => { const c = document.createElement('canvas'); c.width = LW; c.height = LH; return c; }, []);
  const P = Math.round(d.payoffAt * 60);
  const li = Math.max(0, d.levels.findIndex((lv) => f < lv.fEnd));
  const lv = f >= P ? d.levels[3] : d.levels[li === -1 ? 3 : li];
  const L = d.levels.indexOf(lv);
  const blink = Math.floor(f / 12) % 2 === 0;
  const cy = d.cupY;

  useLayoutEffect(() => {
    const g = buf.getContext('2d')!;
    g.imageSmoothingEnabled = false;
    const R = (x: number, y: number, w: number, h: number, c: string) => { g.fillStyle = c; g.fillRect(Math.round(x), Math.round(y), w, h); };
    R(0, 0, LW, LH, '#000');
    for (let i = 0; i < 60; i++) R(Math.floor(rnd(i * 3.7) * LW), Math.floor(rnd(i * 9.1) * 200), 1, 1, i % 4 ? '#24244A' : '#5A5A9A');
    // the table: green felt with a wooden edge
    for (let y = 196; y < 330; y++) {
      const k = (y - 196) / 134;
      const col = y > 314 ? (y % 3 ? '#6A3A1A' : '#8A5226') : `rgb(${Math.round(14 + 20 * k)},${Math.round(70 + 50 * k)},${Math.round(40 + 22 * k)})`;
      R(10, y, LW - 20, 1, col);
    }
    for (let i = 0; i < 160; i++) R(10 + rnd(i * 5.3) * (LW - 20), 196 + rnd(i * 2.9) * 118, 1, 1, 'rgba(255,255,255,0.06)');
    R(10, 196, LW - 20, 1, '#3A8A5A');
    R(10, 314, LW - 20, 1, '#B87A3A');
    // spotlight
    g.fillStyle = 'rgba(255,240,200,0.06)';
    g.beginPath(); g.ellipse(135, 270, 120, 46, 0, 0, Math.PI * 2); g.fill();

    // slot numbers
    d.slots.forEach((x, i) => { R(x - 9, 300, 18, 11, '#0A2A18'); });

    const inLevel = f < P;
    const { st, slotOf } = cupState(d, lv, f);
    // lifts
    let lift = 0, ballLift = 0;
    if (f >= lv.fLift && f < lv.fDown + 6) { const u = f < lv.fDown ? clamp01((f - lv.fLift) / 12) : 1 - clamp01((f - lv.fDown) / 6); lift = 40 * ease(u); }
    if (f >= lv.fReveal) { ballLift = 46 * ease(clamp01((f - lv.fReveal) / 10)); lift = 18 * ease(clamp01((f - lv.fReveal - 8) / 10)); }
    if (f >= P) { ballLift = 46; lift = 18; }
    const showBall = (f >= lv.fLift && f < lv.fDown + 4) || f >= lv.fReveal;
    const ballSlot = f >= lv.fReveal ? lv.final : lv.start;
    // ball (under the cups)
    if (showBall && inLevel || f >= P) {
      const bx = d.slots[ballSlot], by = cy + 13;
      for (let yy = -6; yy <= 6; yy++) for (let xx = -6; xx <= 6; xx++) { const q = xx * xx + yy * yy; if (q <= 36) R(bx + xx, by + yy, 1, 1, q < 6 ? '#FFFFFF' : q < 16 ? '#E0B0FF' : q < 28 ? '#B060FF' : '#6A20C0'); }
      for (let k = 0; k < 6; k++) { const a = f / 9 + k; R(bx + Math.cos(a) * 11, by + Math.sin(a) * 6 - 2, 1, 1, k % 2 ? '#FCD000' : '#FFFFFF'); }
    }
    // cups, back to front
    const order = [...st].sort((a, b) => a.z - b.z);
    for (const s of order) {
      const isBall = s.c === lv.ball;
      const up = (f >= lv.fReveal || f >= P) && isBall ? ballLift : lift;
      const x = s.x, base = cy + 20 + s.dy - up;
      const sc = 1 + s.z * 0.06;
      // shadow on the table
      g.fillStyle = 'rgba(0,0,0,0.35)';
      g.beginPath(); g.ellipse(Math.round(x), cy + 21, 20 * sc - up * 0.1, 5, 0, 0, Math.PI * 2); g.fill();
      for (let row = 0; row < 40 * sc; row++) {
        const u = row / (40 * sc);
        const half = (11 + 10 * u) * sc;
        const y = base - 40 * sc + row;
        for (let xx = -half; xx <= half; xx++) {
          const v = (xx + half) / (2 * half);
          let col = v < 0.18 ? '#FC6050' : v < 0.3 ? '#FCA090' : v > 0.82 ? '#8A1000' : '#D82800';
          if (row < 3) col = v < 0.5 ? '#FC7460' : '#A81800';
          if (row > 40 * sc - 5) col = v < 0.3 ? '#FCD0C0' : '#E8E8E8';
          R(x + xx, y, 1, 1, col);
        }
      }
    }
    // vote chips under the slots while guessing
    if (inLevel && f >= lv.fGuess && f < lv.fReveal + 60) {
      d.slots.forEach((x, i) => {
        const hot = f >= lv.fReveal && i === lv.final;
        if (f >= lv.fReveal && !hot) return;
        const ic = ICON[i];
        ic.forEach((row, j) => [...row].forEach((b, k) => { if (b === 'X') R(x - 7 + k * 2, 334 + j * 2, 2, 2, VOTE[i].color); }));
      });
    }

    const out = ref.current;
    if (!out) return;
    const o = out.getContext('2d')!;
    o.globalCompositeOperation = 'source-over';
    o.globalAlpha = 1;
    o.filter = 'none';
    o.imageSmoothingEnabled = false;
    o.drawImage(buf, 0, 0, LW * S, LH * S);
    o.globalCompositeOperation = 'lighter';
    o.globalAlpha = 0.28;
    o.imageSmoothingEnabled = true;
    o.filter = 'blur(10px)';
    o.drawImage(buf, 0, 0, LW * S, LH * S);
    o.filter = 'none';
    o.globalAlpha = 1;
    o.globalCompositeOperation = 'source-over';
  });

  const Tx: React.FC<{ x: number; y: number; s?: number; c?: string; w?: number; children: React.ReactNode; op?: number }> = ({ x, y, s = 8, c = '#FCFCFC', w = 260, children, op = 1 }) => (
    <div style={{ position: 'absolute', left: x - w / 2, top: y, width: w, textAlign: 'center', opacity: op, fontFamily: PX, fontSize: s, lineHeight: `${s + 4}px`, color: c, whiteSpace: 'pre-wrap',
      textShadow: '1px 0 #000, -1px 0 #000, 0 1px #000, 0 -1px #000, 2px 2px #000' }}>{children}</div>
  );
  const title = String(d.spec.title).toUpperCase();
  const day = d.spec.day as number;
  const guessing = f >= lv.fGuess && f < lv.fReveal && f < P;
  const count = 3 - Math.floor((f - lv.fGuess - 18) / 45);
  const revealing = f >= lv.fReveal && f < lv.fEnd && f < P;
  const swaps = lv.moves.length;

  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <canvas ref={ref} width={LW * S} height={LH * S} style={{ position: 'absolute', left: 0, top: 0, width: LW * S, height: LH * S }} />
      <div style={{ position: 'absolute', left: 0, top: 0, width: LW, height: LH, transform: `scale(${S})`, transformOrigin: '0 0' }}>
        <div style={{ position: 'absolute', left: 135 - 26, top: 6, width: 52, height: 13, background: '#FCD000', boxShadow: '2px 2px 0 #D82800' }}>
          <div style={{ fontFamily: PX, fontSize: 8, lineHeight: '13px', textAlign: 'center', color: '#000' }}>DAY {day}</div>
        </div>
        <div style={{ position: 'absolute', left: 10, width: 250, top: 24, textAlign: 'center', fontFamily: PX, fontSize: title.length > 17 ? 11 : 13, lineHeight: '18px', color: '#FCFCFC', textShadow: '2px 2px 0 #D82800' }}>{title}</div>
        {/* the rule, always on screen */}
        <div style={{ position: 'absolute', left: 14, width: 242, top: 64, display: 'flex', justifyContent: 'space-between' }}>
          {VOTE.map((v, i) => (
            <div key={i} style={{ fontFamily: PX, fontSize: 7, lineHeight: '11px', color: v.color, textAlign: 'center', width: 76, border: `1px solid ${v.color}`, padding: '3px 0', background: 'rgba(0,0,0,0.6)' }}>
              <div>{v.label}</div>
              <div style={{ color: '#FCFCFC', fontSize: 6 }}>{`CUP ${i + 1}`}</div>
            </div>
          ))}
        </div>
        {f < P ? <Tx x={135} y={98} c="#FCD000">{`LEVEL ${L + 1}/4`}</Tx> : null}
        {f < P ? <Tx x={135} y={110} c="#7C7C94" s={6}>{`${swaps} SWAPS`}</Tx> : null}
        {d.slots.map((x, i) => <Tx key={i} x={x} y={301} w={20} c="#FCD000">{String(i + 1)}</Tx>)}

        {f < lv.fLift && f < P ? <Tx x={135} y={150} s={20} c={L === 3 ? (blink ? '#FC3030' : '#FCD000') : '#FCFCFC'}>{L === 3 ? 'FINAL LEVEL' : `LEVEL ${L + 1}`}</Tx> : null}
        {f >= lv.fLift && f < lv.fDown + 10 && f < P ? <Tx x={135} y={160} c="#E0B0FF">{'WATCH THE\nMAGIC BALL'}</Tx> : null}
        {guessing ? (
          <>
            <Tx x={135} y={140} s={10} c="#FCFCFC">WHERE IS IT?</Tx>
            {count >= 1 && count <= 3 ? <Tx x={135} y={160} s={24} c={blink ? '#FCD000' : '#FCFCFC'}>{String(count)}</Tx> : null}
            {d.slots.map((x, i) => <Tx key={i} x={x} y={350} s={6} w={70} c={VOTE[i].color}>{VOTE[i].label}</Tx>)}
          </>
        ) : null}
        {revealing ? (
          <>
            <Tx x={135} y={146} s={16} c={blink ? '#FFFFFF' : VOTE[lv.final].color}>{`CUP ${lv.final + 1}!`}</Tx>
            <Tx x={135} y={170} s={8} c={VOTE[lv.final].color}>{`${VOTE[lv.final].label} WINS`}</Tx>
          </>
        ) : null}
        {f >= P ? (
          <>
            <Tx x={135} y={100} s={11} c={blink ? '#FCD000' : '#FFFFFF'}>{'HOW MANY\nDID YOU GET?'}</Tx>
            <Tx x={135} y={134} s={7} c="#B0B0C8">{d.levels.map((q, i) => `LVL ${i + 1}: CUP ${q.final + 1}`).join('\n')}</Tx>
            <Tx x={135} y={358} s={7} c="#80D010">4/4 = EAGLE EYES</Tx>
          </>
        ) : null}
        <Tx x={60} y={378} s={6} w={110} c="#7C7C94">@daily.sensory</Tx>
      </div>
      <AbsoluteFill style={{ backgroundImage: 'repeating-linear-gradient(to bottom, rgba(0,0,0,0) 0px, rgba(0,0,0,0) 2px, rgba(0,0,0,0.34) 2px, rgba(0,0,0,0.34) 4px)' }} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 85% 75% at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.6) 100%)' }} />
    </AbsoluteFill>
  );
};
