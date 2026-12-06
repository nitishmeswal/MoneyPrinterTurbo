/* S29 · ORGANIC BEAT-MORPH · Halftone field morph (dots stay, sizes flow)
 * A fixed 30 × 53 grid of dots, like a print halftone. Nothing moves: each dot's radius is read from a
 * signed distance field (SDF) of the current shape (circle, rounded box, triangle, heart, star, cross, ring,
 * moon...), with a soft 140 px edge so the shape fades like ink. Every beat the target SDF changes; the
 * field morphs through a bouncy spring that is DELAYED per dot by its distance from the centre, so the new
 * shape ripples outward from the middle. Overshoot shows as dots briefly swelling past full size. The
 * beat number counts in the corner; on the drop the delay reverses (edges first) and the palette inverts.
 * 116 BPM. Beats: 0-16 one shape per beat, centre-out · 16 drop: invert, edge-in · 24 circle + end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Flash, Layer, MaskWords, Rise } from '../kit';
import { F } from '../fonts';
import { BOUNCE, lastEvent, sp } from './organic';

const PAPER = '#efe6d2', RED = '#e63022', INK = '#1a1715';
const COLS = 30, ROWS = 53, SP = 36, OX = 18, OY = 6;
const CX = 540, CY = 980;

type Sdf = (x: number, y: number) => number;
const len = (x: number, y: number) => Math.hypot(x, y);
const circle = (r: number): Sdf => (x, y) => len(x, y) - r;
const box = (w: number, h: number, rr: number): Sdf => (x, y) => {
  const qx = Math.abs(x) - w + rr, qy = Math.abs(y) - h + rr;
  return len(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - rr;
};
const tri = (r: number): Sdf => (x, y) => {
  const k = Math.sqrt(3);
  let px = Math.abs(x) - r, py = -(y - r * 0.25) + r / k;
  if (px + k * py > 0) { const nx = (px - k * py) / 2, ny = (-k * px - py) / 2; px = nx; py = ny; }
  px -= Math.max(-2 * r, Math.min(0, px));
  return -len(px, py) * Math.sign(py) - 20;
};
const heart = (s: number): Sdf => (x0, y0) => {
  const x = Math.abs(x0) / s, y = -(y0 / s) + 0.55;
  if (x + y > 1) return (len(x - 0.25, y - 0.75) - Math.SQRT2 / 4) * s;
  const a = len(x, y - 1), b = len(x - 0.5 * Math.max(x + y, 0), y - 0.5 * Math.max(x + y, 0));
  return Math.sqrt(Math.min(a * a, b * b)) * Math.sign(x - y) * s;
};
const star = (r: number, n: number, inner: number): Sdf => (x, y) => {
  const a = Math.atan2(x, -y);
  const seg = (Math.PI * 2) / n;
  const m = Math.abs(((a % seg) + seg) % seg - seg / 2) / (seg / 2);
  return len(x, y) - r * (inner + (1 - inner) * (1 - m) ** 1.2);
};
const cross = (w: number, l: number): Sdf => (x, y) => Math.min(box(l, w, 30)(x, y), box(w, l, 30)(x, y));
const ringS = (r: number, w: number): Sdf => (x, y) => Math.abs(len(x, y) - r) - w;
const moon = (r: number): Sdf => (x, y) => Math.max(len(x, y) - r, -(len(x - r * 0.55, y + r * 0.2) - r * 0.85));
const arrow = (): Sdf => (x, y) => Math.min(box(80, 200, 16)(x, y - 90), Math.max(y + 110, (Math.abs(x) * 270 - 260 * (y + 380)) / Math.hypot(270, 260)));
const diamond = (r: number): Sdf => (x, y) => (Math.abs(x) + Math.abs(y) - r) * 0.707;

const SHAPES: [string, Sdf][] = [
  ['CIRCLE', circle(330)], ['SQUARE', box(300, 300, 60)], ['TRIANGLE', tri(330)], ['HEART', heart(400)],
  ['STAR', star(380, 5, 0.45)], ['CROSS', cross(95, 340)], ['RING', ringS(270, 70)], ['MOON', moon(330)],
  ['ARROW', arrow()], ['DIAMOND', diamond(400)], ['PILL', box(170, 380, 170)], ['BURST', star(390, 12, 0.7)],
];
const shapeAt = (k: number) => (k >= 24 ? SHAPES[0] : SHAPES[k % SHAPES.length]);
const cov = (d: number) => Math.max(0, Math.min(1, 0.5 - d / 140));

const film: FilmDef = {
  id: 's29', bpm: 116, music: 'music/s29.wav', grain: 0.2, vignette: 0.2,
  shots: [
    {
      from: 0, to: 26, name: 'halftone',
      render: ({ t, B }) => {
        const EV = Array.from({ length: 25 }, (_, i) => B(i));
        const k = Math.max(0, lastEvent(t, EV));
        const inv = t >= B(16) && t < B(24);
        const fg = inv ? PAPER : RED, bg = inv ? RED : PAPER;
        let base = k;
        while (base > 0 && t - EV[base] < 2.2) base--;
        const dots: { x: number; y: number; r: number }[] = [];
        for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
          const x = OX + c * SP + (r % 2 ? SP / 2 : 0), y = OY + r * SP;
          const lx = x - CX, ly = y - CY;
          const dist = len(lx, ly);
          // superposed spring with per-dot delay: centre-out before the drop, edge-in after it
          let v = cov(shapeAt(base)[1](lx, ly));
          for (let j = base + 1; j <= k; j++) {
            const delay = j >= 16 && j < 24 ? (1100 - dist) / 2400 : dist / 2400;
            v += (cov(shapeAt(j)[1](lx, ly)) - cov(shapeAt(j - 1)[1](lx, ly))) * sp(t - EV[j] - Math.max(0, delay), BOUNCE);
          }
          dots.push({ x, y, r: Math.max(1.6, (SP * 0.56) * Math.max(0, v)) });
        }
        const name = shapeAt(k)[0];
        return (
          <AbsoluteFill style={{ background: bg }}>
            <Cam t={t} drift={0.35}>
              <Layer>
                <svg width={1080} height={1920} style={{ position: 'absolute' }}>
                  <g fill={fg}>
                    {dots.map((d, i) => <circle key={i} cx={d.x} cy={d.y} r={d.r} />)}
                  </g>
                </svg>
              </Layer>
              <Layer depth={0.15}>
                <div style={{ position: 'absolute', left: 70, top: 150, background: bg, padding: '8px 12px 0', fontFamily: F.archivo, fontWeight: 900, fontSize: 92, lineHeight: 0.95, color: inv ? PAPER : INK, letterSpacing: -3 }}>
                  {t < B(16) ? <><MaskWords t={t} at={0.15} text="Same dots." by="word" step={0.08} /><br /><span style={{ color: RED }}><MaskWords t={t} at={B(1)} text="New shape." by="word" step={0.08} /></span></> : t < B(24) ? <MaskWords t={t} at={B(16)} text="Every beat." by="word" step={0.08} /> : null}
                </div>
                <div style={{ position: 'absolute', left: 70, right: 70, top: 1690, display: 'flex', justifyContent: 'space-between', fontFamily: F.archivo, fontWeight: 800, fontSize: 34, letterSpacing: 4, color: inv ? PAPER : INK }}>
                  <span style={{ background: bg, padding: '4px 10px' }}>{name}</span>
                  <span style={{ background: bg, padding: '4px 10px', fontVariantNumeric: 'tabular-nums' }}>{String(k + 1).padStart(2, '0')} / 24</span>
                </div>
                {t >= B(24.2) ? (
                  <div style={{ position: 'absolute', left: 0, right: 0, top: 900, textAlign: 'center' }}>
                    <Rise t={t} at={B(24.2)} y={30} spring="bouncy">
                      <span style={{ display: 'inline-block', background: PAPER, padding: '14px 30px 6px', fontFamily: F.archivo, fontWeight: 900, fontSize: 104, color: INK, letterSpacing: -3 }}>print it.</span>
                    </Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
            <Flash t={t} at={B(16)} color={PAPER} dur={0.2} peak={0.5} />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        ...Array.from({ length: 24 }, (_, i) => [B(i + 1), i % 4 === 3 ? 'snap' : 'shutter', i % 4 === 3 ? 0.3 : 0.16] as [number, 'snap', number]).slice(0, 23),
        [B(12), 'riser', 0.2], [B(16), 'impact', 0.4], [B(24), 'boom', 0.35],
      ],
      mb: true,
    },
  ],
};

export const S29Halftone: React.FC = () => <Film film={film} bg={PAPER} />;
export default film;
