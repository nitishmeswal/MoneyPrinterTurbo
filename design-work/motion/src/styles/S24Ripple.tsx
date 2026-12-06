/* S24 · ORGANIC BEAT-MORPH · Shockwave ripple field (every kick drops a stone)
 * A grid of 18 × 32 dots is a membrane. Each kick emits a ring wave from an origin: at time τ the ring is at
 * radius v·τ and a dot at distance d is pushed radially by A·e^(-τ/0.8)·g(d - vτ), where g(x) = x·e^(-x²/2σ²)
 * is a push-pull pulse (dots ahead of the ring are pushed out, behind it pulled back). Waves superpose, so
 * overlapping rings interfere. Dot size and colour follow the local displacement, so the wavefront glows
 * red. Origins move in a choreography (centre, corners, edges). In the second section the dots are wired into
 * a mesh (it reads as fabric) and the title letters ride the same field; on the drop the waves come every
 * beat plus a small one on the off-beat.
 * 124 BPM. Beats: 0-8 dots, waves from centre then corners · 8-16 mesh + riding title · 16-24 drop (double waves) · 24 calm + end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Layer, MaskWords, Rise, lerp } from '../kit';
import { F } from '../fonts';

const BONE = '#ece7dd', INK = '#161616', RED = '#ff3b2f';
const COLS = 18, ROWS = 32, SP = 60, OX = 30, OY = 30;
const V = 1500, SIG = 70, DECAY = 0.8;

// [beat, x, y, amplitude]
type Wv = [number, number, number, number];
const WAVES: Wv[] = [];
const CORNERS: [number, number][] = [[0, 0], [1080, 0], [1080, 1920], [0, 1920]];
for (let b = 0; b < 4; b++) WAVES.push([b, 540, 960, 34]);
for (let b = 4; b < 8; b++) WAVES.push([b, ...CORNERS[b - 4], 40]);
for (let b = 8; b < 16; b++) WAVES.push([b, b % 2 ? 1080 : 0, 520 + (b - 8) * 120, 36]);
for (let b = 16; b < 24; b++) {
  const a = (b - 16) * 0.785;
  WAVES.push([b, 540 + Math.cos(a) * 300, 960 + Math.sin(a) * 520, 46]);
  WAVES.push([b + 0.5, 540, 960, 18]);
}
WAVES.push([24, 540, 960, 60]);

const field = (x: number, y: number, t: number, B: (n: number) => number) => {
  let dx = 0, dy = 0;
  for (const [b, ox, oy, A] of WAVES) {
    const tau = t - B(b);
    if (tau < 0 || tau > 2.6) continue;
    const ex = x - ox, ey = y - oy;
    const d = Math.hypot(ex, ey) || 1;
    const u = d - V * tau;
    if (Math.abs(u) > SIG * 4) continue;
    const g = (u / SIG) * Math.exp(-(u * u) / (2 * SIG * SIG)) * 1.65;
    const m = A * Math.exp(-tau / DECAY) * g;
    dx += (ex / d) * m;
    dy += (ey / d) * m;
  }
  return [dx, dy] as [number, number];
};
const TITLE = 'RIPPLE';

const film: FilmDef = {
  id: 's24', bpm: 124, music: 'music/s24.wav', grain: 0.14, vignette: 0.3,
  shots: [
    {
      from: 0, to: 26, name: 'ripple',
      render: ({ t, B }) => {
        const pts: { x: number; y: number; m: number }[] = [];
        for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
          const x = OX + c * SP, y = OY + r * SP;
          const [dx, dy] = field(x, y, t, B);
          pts.push({ x: x + dx, y: y + dy, m: Math.min(1, Math.hypot(dx, dy) / 30) });
        }
        const mesh = lerp(t, B(8), B(9), 0, 1) * (1 - lerp(t, B(24), B(25), 0, 0.6));
        const rowsD: string[] = [], colsD: string[] = [];
        if (mesh > 0) {
          for (let r = 0; r < ROWS; r++) rowsD.push(pts.slice(r * COLS, r * COLS + COLS).map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(''));
          for (let c = 0; c < COLS; c++) colsD.push(Array.from({ length: ROWS }, (_, r) => pts[r * COLS + c]).map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(''));
        }
        // title letters ride the field
        const letters = TITLE.split('').map((ch, i) => {
          const x = 190 + i * 140, y = 960;
          const [dx, dy] = field(x, y, t, B);
          return { ch, x: x + dx * 1.6, y: y + dy * 1.6, rot: dx * 0.25, s: 1 + Math.hypot(dx, dy) / 140 };
        });
        return (
          <AbsoluteFill style={{ background: BONE }}>
            <Cam t={t} drift={0.3}>
              <Layer>
                <svg width={1080} height={1920} style={{ position: 'absolute' }}>
                  {mesh > 0 ? (
                    <g fill="none" stroke={INK} strokeWidth={1.6} opacity={mesh * 0.35}>
                      {rowsD.map((d, i) => <path key={`r${i}`} d={d} />)}
                      {colsD.map((d, i) => <path key={`c${i}`} d={d} />)}
                    </g>
                  ) : null}
                  {pts.map((p, i) => (
                    <circle key={i} cx={p.x} cy={p.y} r={4 + 9 * p.m} fill={p.m > 0.45 ? RED : INK} opacity={0.75 + 0.25 * p.m} />
                  ))}
                </svg>
                {t >= B(8) && t < B(24.2) ? letters.map((l, i) => (
                  <div key={i} style={{ position: 'absolute', left: l.x - 70, top: l.y - 110, width: 140, textAlign: 'center', fontFamily: F.tight, fontWeight: 900, fontSize: 200, lineHeight: '220px', color: INK, transform: `rotate(${l.rot}deg) scale(${l.s})` }}>
                    <Rise t={t} at={B(8) + i * 0.06} y={60} spring="bouncy" out={B(23.6)}>
                      <span style={{ display: 'inline-block', background: BONE, padding: '0 6px' }}>{l.ch}</span>
                    </Rise>
                  </div>
                )) : null}
              </Layer>
              <Layer depth={0.2}>
                <div style={{ position: 'absolute', left: 70, top: 160, background: BONE, padding: '10px 14px 4px', fontFamily: F.tight, fontWeight: 900, fontSize: 80, lineHeight: 1, color: INK, letterSpacing: -2 }}>
                  {t < B(8) ? <MaskWords t={t} at={0.15} text="Every kick" by="word" step={0.08} /> : t < B(16) ? <MaskWords t={t} at={B(8)} text="moves everything." by="word" step={0.08} /> : t < B(24) ? <span style={{ color: RED }}><MaskWords t={t} at={B(16)} text="Twice." by="word" /></span> : null}
                </div>
                <div style={{ position: 'absolute', left: 70, top: 1660, background: BONE, padding: '6px 12px', fontFamily: F.mono, fontSize: 28, color: INK, letterSpacing: 3 }}>
                  {`WAVE ${String(WAVES.filter((w) => t >= B(w[0])).length).padStart(2, '0')} · ${t < B(4) ? 'CENTRE' : t < B(8) ? 'CORNERS' : t < B(16) ? 'EDGES' : 'ORBIT + OFFBEAT'}`}
                </div>
                {t >= B(24.4) ? (
                  <div style={{ position: 'absolute', left: 0, right: 0, top: 880, textAlign: 'center' }}>
                    <Rise t={t} at={B(24.4)} y={40} spring="bouncy">
                      <span style={{ display: 'inline-block', background: INK, color: BONE, padding: '18px 34px 10px', fontFamily: F.tight, fontWeight: 900, fontSize: 110, letterSpacing: -3 }}>make waves.</span>
                    </Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        ...WAVES.map(([b, , , A]) => [B(b), A > 30 ? 'thud' : 'tick', A > 30 ? 0.28 : 0.2] as [number, 'thud', number]),
        ...[0, 4, 8, 16].map((b) => [B(b), 'whoosh-soft', 0.2] as [number, 'whoosh-soft', number]),
        [B(8), 'swish', 0.25], [B(12), 'riser', 0.2], [B(16), 'impact', 0.4], [B(24), 'boom', 0.35],
      ],
      mb: true,
    },
  ],
};

export const S24Ripple: React.FC = () => <Film film={film} bg={BONE} />;
export default film;
