/* S22 · ORGANIC BEAT-MORPH · Cell division (mitosis on the beat)
 * One cell splits on every beat: 1 -> 2 -> 4 -> 8 -> 16, alternating the split axis like a real embryo.
 * The membrane pinch is not a blur trick: it is a Cassini oval, (x²+y²)² - 2a²(x²-y²) = b⁴ - a⁴. With
 * k = a/b going 0 -> 1 the circle becomes a peanut, pinches to a figure-eight at k = 1, and past 1 it is two
 * separate lobes. Each daughter then springs (bouncy) to its place in the grid. The nuclei divide first, the
 * membranes wobble with low noise, and every kick throbs. Mid-film the grid lights in a new pattern each
 * beat; on the drop the film rewinds, merging 16 -> 1 (beat by beat), and ends on one breathing cell.
 * 100 BPM. Beats: 0-4 one cell breathes · 4,5,6,7 splits · 8-15 patterns · 16-19 merges · 20-24 one cell + title.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Layer, MaskWords, Rise, lerp, mix, EIO } from '../kit';
import { F } from '../fonts';
import { BOUNCE, closedPath, sp, throb, wave, V2 } from './organic';

const BG = '#0d2a20', CELL = '#d4eedd', CORAL = '#ff6a4d', DIM = '#5f8f7b';
type Cell = { x: number; y: number; r: number; id: number };
// generation layouts (targets). Split axis per generation: 0 = x, 1 = y, 0, 1
const AX = [0, 1, 0, 1];
const GEN: Cell[][] = [
  [{ x: 540, y: 1000, r: 250, id: 0 }],
  [290, 790].map((x, i) => ({ x, y: 1000, r: 175, id: i })),
  [290, 790].flatMap((x, i) => [770, 1230].map((y, j) => ({ x, y, r: 165, id: i * 2 + j }))),
  [165, 415, 665, 915].flatMap((x, i) => [770, 1230].map((y, j) => ({ x, y, r: 112, id: i * 2 + j }))),
  [165, 415, 665, 915].flatMap((x, i) => [655, 885, 1115, 1345].map((y, j) => ({ x, y, r: 104, id: i * 4 + j }))),
];
// children of parent p in generation g+1: the two cells nearest to it along the split axis
const kids = (g: number, p: Cell) => {
  const ax = AX[g];
  return GEN[g + 1].filter((c) => (ax === 0 ? Math.abs(c.y - p.y) < 1 && Math.abs(c.x - p.x) < p.r * 2.2 : Math.abs(c.x - p.x) < 1 && Math.abs(c.y - p.y) < p.r * 2.2)).sort((a, b) => (ax === 0 ? a.x - b.x : a.y - b.y));
};
const LOBE_D = 1.47, LOBE_R = 0.53; // daughter lobe centre offset / radius, in parent radii (k = 1.25, b grown 1.25x)

/** Cassini oval outline(s) centred on (cx, cy), split along `ax`. k = a/b. */
const cassini = (cx: number, cy: number, ax: number, b: number, k: number, t: number, seed: number): string[] => {
  const a = k * b;
  const P = (r: number, th: number): V2 => {
    const w = 1 + 0.018 * wave(th * 3 + t * 2.4, seed);
    const x = Math.cos(th) * r * w, y = Math.sin(th) * r * w;
    return ax === 0 ? [cx + x, cy + y] : [cx + y, cy + x];
  };
  const b4 = b ** 4, a4 = a ** 4;
  if (k < 0.999) {
    const pts: V2[] = [];
    for (let i = 0; i < 96; i++) {
      const th = (i / 96) * Math.PI * 2;
      const s2 = Math.sin(2 * th) ** 2;
      pts.push(P(Math.sqrt(Math.max(0, a * a * Math.cos(2 * th) + Math.sqrt(Math.max(0, b4 - a4 * s2)))), th));
    }
    return [closedPath(pts)];
  }
  const thm = 0.5 * Math.asin(Math.min(1, b4 / a4) ** 0.5) * 0.999;
  const lobe = (side: number) => {
    const pts: V2[] = [];
    const M = 30;
    for (let i = 0; i <= M; i++) {
      const th = thm * Math.sin(-Math.PI / 2 + (Math.PI * i) / M);
      const s = Math.sqrt(Math.max(0, b4 - a4 * Math.sin(2 * th) ** 2));
      pts.push(P(Math.sqrt(Math.max(0, a * a * Math.cos(2 * th) + s)), th + (side < 0 ? Math.PI : 0)));
    }
    for (let i = M - 1; i > 0; i--) {
      const th = thm * Math.sin(-Math.PI / 2 + (Math.PI * i) / M);
      const s = Math.sqrt(Math.max(0, b4 - a4 * Math.sin(2 * th) ** 2));
      pts.push(P(Math.sqrt(Math.max(0, a * a * Math.cos(2 * th) - s)), th + (side < 0 ? Math.PI : 0)));
    }
    return closedPath(pts);
  };
  return [lobe(1), lobe(-1)];
};
const circ = (c: Cell, t: number, s = 1): string => {
  const pts: V2[] = [];
  for (let i = 0; i < 64; i++) {
    const th = (i / 64) * Math.PI * 2;
    const r = c.r * s * (1 + 0.022 * wave(th * 3 + t * 2.4, c.id + c.r));
    pts.push([c.x + Math.cos(th) * r, c.y + Math.sin(th) * r]);
  }
  return closedPath(pts);
};

// which cells light up on pattern beats 8..15 (4x4 grid, id = col*4 + row)
const PAT: ((c: number, r: number) => boolean)[] = [
  (c, r) => c === r, (c, r) => c + r === 3, (c, r) => (c + r) % 2 === 0, (c, r) => (c + r) % 2 === 1,
  (c, r) => c === 0 || c === 3 || r === 0 || r === 3, (c, r) => c > 0 && c < 3 && r > 0 && r < 3, () => true, () => false,
];

type Shape = { d: string[]; nuc: { x: number; y: number; r: number }[]; lit: number; s: number };

const film: FilmDef = {
  id: 's22', bpm: 100, music: 'music/s22.wav', grain: 0.2, vignette: 0.45,
  shots: [
    {
      from: 0, to: 26, name: 'cells',
      render: ({ t, B }) => {
        const SPL = [4, 5, 6, 7].map(B), MRG = [16, 17, 18, 19].map(B);
        const kick = throb(t, B, 0, 24, 0.3);
        const shapes: Shape[] = [];
        const CAS = B(0.38); // membrane pinch duration
        const settled = (g: number, s: number) => GEN[g].forEach((c) => shapes.push({ d: [circ(c, t, s)], nuc: [{ x: c.x, y: c.y, r: c.r * 0.36 }], lit: 0, s }));
        const split = (g: number, at: number) => {
          const q = lerp(t, at, at + CAS, 0, 1, EIO);
          GEN[g].forEach((p) => {
            const ax = AX[g];
            if (q < 1) {
              const b = p.r * mix(1, 1.25, q), k = 1.25 * q;
              const nd = p.r * LOBE_D * Math.min(1, q * 1.5); // nuclei separate first
              const dx = ax === 0 ? 1 : 0, dy = 1 - dx;
              shapes.push({ d: cassini(p.x, p.y, ax, b, k, t, p.id), nuc: [-1, 1].map((sg) => ({ x: p.x + dx * sg * nd, y: p.y + dy * sg * nd, r: p.r * mix(0.36, 0.2, q) })), lit: 0, s: 1 });
            } else {
              const e = sp(t - at - CAS, BOUNCE);
              kids(g, p).forEach((c, i) => {
                const sg = i === 0 ? -1 : 1;
                const lx = p.x + (ax === 0 ? sg * p.r * LOBE_D : 0), ly = p.y + (ax === 1 ? sg * p.r * LOBE_D : 0);
                const cc = { x: mix(lx, c.x, e), y: mix(ly, c.y, e), r: mix(p.r * LOBE_R, c.r, e), id: c.id };
                shapes.push({ d: [circ(cc, t)], nuc: [{ x: cc.x, y: cc.y, r: cc.r * mix(0.38, 0.36, e) }], lit: 0, s: 1 });
              });
            }
          });
        };
        const merge = (g: number, at: number) => {
          // reverse of split(g): daughters slide in (0.3 beat), then the Cassini neck closes
          const m = lerp(t, at, at + B(0.3), 0, 1, EIO);
          const q = 1 - lerp(t, at + B(0.3), at + B(0.3) + CAS, 0, 1, EIO);
          if (m < 1) {
            GEN[g].forEach((p) => kids(g, p).forEach((c, i) => {
              const sg = i === 0 ? -1 : 1, ax = AX[g];
              const lx = p.x + (ax === 0 ? sg * p.r * LOBE_D : 0), ly = p.y + (ax === 1 ? sg * p.r * LOBE_D : 0);
              const cc = { x: mix(c.x, lx, m), y: mix(c.y, ly, m), r: mix(c.r, p.r * LOBE_R, m), id: c.id };
              shapes.push({ d: [circ(cc, t)], nuc: [{ x: cc.x, y: cc.y, r: cc.r * 0.38 }], lit: 0, s: 1 });
            }));
          } else if (q > 0) {
            GEN[g].forEach((p) => {
              const ax = AX[g], dx = ax === 0 ? 1 : 0, dy = 1 - dx;
              const nd = p.r * LOBE_D * Math.min(1, q * 1.5);
              shapes.push({ d: cassini(p.x, p.y, ax, p.r * mix(1, 1.25, q), 1.25 * q, t, p.id), nuc: [-1, 1].map((sg) => ({ x: p.x + dx * sg * nd, y: p.y + dy * sg * nd, r: p.r * mix(0.36, 0.2, q) })), lit: 0, s: 1 });
            });
          } else {
            const e = sp(t - at - B(0.3) - CAS, BOUNCE);
            GEN[g].forEach((p) => shapes.push({ d: [circ(p, t, mix(0.85, 1, e) * (1 + 0.06 * kick))], nuc: [{ x: p.x, y: p.y, r: p.r * 0.36 }], lit: 0, s: 1 }));
          }
        };
        if (t < SPL[0]) settled(0, 1 + 0.08 * kick);
        else if (t < SPL[3] + B(1)) {
          const g = Math.min(3, Math.floor((t - SPL[0]) / B(1)));
          split(g, SPL[g]);
        } else if (t < MRG[0]) {
          // pattern beats
          const pb = Math.floor((t - B(8)) / B(1));
          GEN[4].forEach((c) => {
            const col = Math.floor(c.id / 4), row = c.id % 4;
            const on = pb >= 0 && pb < 8 && PAT[pb](col, row);
            const pop = on ? sp(t - B(8 + pb), BOUNCE) : 1;
            shapes.push({ d: [circ(c, t, on ? mix(0.8, 1.08, pop) : 1 + 0.04 * kick)], nuc: [{ x: c.x, y: c.y, r: c.r * (on ? 0.5 : 0.36) }], lit: on ? 1 : 0, s: 1 });
          });
        } else if (t < MRG[3] + B(1)) {
          const j = Math.min(3, Math.floor((t - MRG[0]) / B(1)));
          merge(3 - j, MRG[j]);
        } else settled(0, 1 + 0.08 * kick);
        const count = t < SPL[0] ? 1 : t < SPL[3] + B(1) ? 2 ** (Math.min(3, Math.floor((t - SPL[0]) / B(1))) + 1) : t < MRG[0] ? 16 : t < MRG[3] + B(1) ? 2 ** (3 - Math.min(3, Math.floor((t - MRG[0]) / B(1)))) : 1;
        return (
          <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 52%, #164234 0%, ${BG} 70%)` }}>
            <Cam t={t} drift={0.6}>
              <Layer>
                <svg width={1080} height={1920} style={{ position: 'absolute' }}>
                  <defs>
                    <radialGradient id="cellg" cx="0.42" cy="0.38" r="0.7">
                      <stop offset="0" stopColor="#f4fff8" />
                      <stop offset="0.7" stopColor={CELL} />
                      <stop offset="1" stopColor="#9fd1b6" />
                    </radialGradient>
                    <radialGradient id="litg" cx="0.42" cy="0.38" r="0.7">
                      <stop offset="0" stopColor="#ffd0c2" />
                      <stop offset="1" stopColor={CORAL} />
                    </radialGradient>
                  </defs>
                  {shapes.map((s, i) => (
                    <g key={i}>
                      {s.d.map((d, j) => <path key={j} d={d} fill={s.lit ? 'url(#litg)' : 'url(#cellg)'} stroke={s.lit ? '#ffb7a3' : '#eafff3'} strokeWidth={3} opacity={0.95} />)}
                      {s.nuc.map((n, j) => <circle key={`n${j}`} cx={n.x} cy={n.y} r={n.r} fill={s.lit ? '#fff3ee' : CORAL} opacity={0.92} />)}
                    </g>
                  ))}
                </svg>
              </Layer>
              <Layer depth={0.3}>
                <div style={{ position: 'absolute', left: 80, top: 190, fontFamily: F.dmserif, fontSize: 92, lineHeight: 1.02, color: '#eafff3' }}>
                  {t < B(8) ? (
                    <><MaskWords t={t} at={0.2} text="One becomes" by="word" step={0.08} /><br /><span style={{ fontFamily: F.dmserifI, color: CORAL }}><MaskWords t={t} at={B(4)} text="many." by="word" /></span></>
                  ) : t < B(16) ? (
                    <><MaskWords t={t} at={B(8)} text="Every beat," by="word" step={0.08} /><br /><span style={{ fontFamily: F.dmserifI, color: CORAL }}><MaskWords t={t} at={B(8.5)} text="a new pattern." by="word" /></span></>
                  ) : t < B(20) ? (
                    <MaskWords t={t} at={B(16)} text="And back." by="word" step={0.08} />
                  ) : null}
                </div>
                <div style={{ position: 'absolute', left: 80, right: 80, top: 1520, display: 'flex', justifyContent: 'space-between', fontFamily: F.manrope, fontWeight: 600, fontSize: 32, letterSpacing: 6, color: DIM }}>
                  <span>CELLS</span>
                  <span style={{ color: '#eafff3', fontWeight: 800, fontVariantNumeric: 'tabular-nums' }}>{String(count).padStart(2, '0')}</span>
                </div>
                {t >= B(20.2) ? (
                  <div style={{ position: 'absolute', left: 0, right: 0, top: 1360, textAlign: 'center', fontFamily: F.dmserifI, fontSize: 96, color: '#eafff3' }}>
                    <Rise t={t} at={B(20.2)} y={40} spring="bouncy">grow on the beat.</Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        [0.2, 'whoosh-soft', 0.2],
        ...[4, 5, 6, 7].map((b) => [B(b), 'bubble', 0.45] as [number, 'bubble', number]),
        ...[4, 5, 6, 7].map((b) => [B(b + 0.38), 'pop-soft', 0.3] as [number, 'pop-soft', number]),
        ...[8, 9, 10, 11, 12, 13, 14].map((b) => [B(b), 'pop', 0.28] as [number, 'pop', number]),
        [B(12), 'riser', 0.2],
        ...[16, 17, 18, 19].map((b) => [B(b + 0.3), 'bubble', 0.4] as [number, 'bubble', number]),
        [B(16), 'impact', 0.35], [B(20), 'thud', 0.3], [B(20.2), 'shimmer', 0.2],
      ],
    },
  ],
};

export const S22Mitosis: React.FC = () => <Film film={film} bg={BG} />;
export default film;
