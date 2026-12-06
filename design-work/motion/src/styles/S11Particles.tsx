/* S11 · ANIMATION STYLE · Particles assemble / morph
 * ~500 particles drift as dust (smooth noise), then rush into a dot-matrix word with staggered arrivals
 * and a trail of motion blur; on the next hit the SAME particles fly to new positions to spell the next
 * word (each particle keeps its identity, so the morph reads as one substance). At the end gravity takes
 * them. Staggering by distance-from-centre makes the assembly feel organic rather than mechanical.
 * 122 BPM. Beats: 0-8 dust · 8 assemble IDEA (hit) · 15 burst · 16 reform as SHIP (hit) · 21 fall · 24 end.
 */
import React from 'react';
import { AbsoluteFill, random } from 'remotion';
import { Cam, FilmDef, Film, Flash, Layer, MaskWords, lerp, mix, EXPO, EIO, shakeAt } from '../kit';
import { F } from '../fonts';

const BG = '#0f1012', DOT = '#f3ece0', ORANGE = '#ff6a3d';
const GLYPH: Record<string, string[]> = {
  I: ['11111', '00100', '00100', '00100', '00100', '00100', '11111'],
  D: ['11110', '10001', '10001', '10001', '10001', '10001', '11110'],
  E: ['11111', '10000', '10000', '11110', '10000', '10000', '11111'],
  A: ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
  S: ['01111', '10000', '10000', '01110', '00001', '00001', '11110'],
  H: ['10001', '10001', '10001', '11111', '10001', '10001', '10001'],
  P: ['11110', '10001', '10001', '11110', '10000', '10000', '10000'],
};
const CELL = 40; // one glyph pixel
const SUB = 2; // particles per pixel side
const word = (w: string, cy: number) => {
  const pts: [number, number][] = [];
  const width = w.length * 6 * CELL - CELL;
  const x0 = (1080 - width) / 2;
  [...w].forEach((ch, li) => GLYPH[ch].forEach((row, ry) => [...row].forEach((v, rx) => {
    if (v !== '1') return;
    for (let a = 0; a < SUB; a++) for (let b = 0; b < SUB; b++)
      pts.push([x0 + (li * 6 + rx) * CELL + (a + 0.5) * (CELL / SUB), cy + ry * CELL + (b + 0.5) * (CELL / SUB)]);
  })));
  return pts;
};
const A_PTS = word('IDEA', 820);
const B_PTS = word('SHIP', 820);
const N = Math.max(A_PTS.length, B_PTS.length) + 60;

const film: FilmDef = {
  id: 's11', bpm: 122, music: 'music/s11.wav', grain: 0.2, vignette: 0.45,
  shots: [
    {
      from: 0, to: 26, name: 'particles',
      render: ({ t, B }) => {
        const dots: React.ReactNode[] = [];
        for (let i = 0; i < N; i++) {
          const r1 = random(`a${i}`), r2 = random(`b${i}`), r3 = random(`c${i}`);
          // dust: smooth wander
          const hx = r1 * 1180 - 50 + Math.sin(t * (0.3 + r2 * 0.5) + i) * 60;
          const hy = r2 * 2000 - 40 + Math.cos(t * (0.25 + r3 * 0.4) + i * 0.7) * 80 - t * 12 * r3;
          const a = A_PTS[i % A_PTS.length], b = B_PTS[i % B_PTS.length];
          const dA = Math.hypot(a[0] - 540, a[1] - 900) / 900;
          const pA = lerp(t, B(6.9) + dA * 0.3 + r3 * 0.15, B(7.9) + dA * 0.3 + r3 * 0.15, 0, 1, EXPO);
          // burst outward then reform
          const burst = lerp(t, B(15), B(15.8), 0, 1, EXPO);
          const pB = lerp(t, B(15.3) + r3 * 0.2, B(16) + r3 * 0.2, 0, 1, EIO);
          const ang = r1 * Math.PI * 2;
          const bx = a[0] + Math.cos(ang) * 420 * (0.4 + r2), by = a[1] + Math.sin(ang) * 520 * (0.4 + r2);
          // gravity at the end
          const fallT = Math.max(0, t - B(21) - r1 * 0.6);
          let x = mix(hx, a[0], pA), y = mix(hy, a[1], pA);
          if (burst > 0) { x = mix(x, bx, burst * (1 - pB)); y = mix(y, by, burst * (1 - pB)); }
          if (pB > 0) { x = mix(x, b[0], pB); y = mix(y, b[1], pB); }
          y += 0.5 * 2400 * fallT * fallT;
          x += fallT * (r2 - 0.5) * 200;
          const extra = i >= Math.max(A_PTS.length, B_PTS.length);
          const onWord = (pA > 0.9 && burst === 0) || pB > 0.9;
          const size = onWord ? (extra ? 0 : CELL / SUB / 2 - 2) : 3 + r3 * 4;
          const col = pB > 0.5 ? ORANGE : DOT;
          dots.push(<circle key={i} cx={x} cy={y} r={size} fill={col} opacity={onWord ? 1 : 0.35 + r2 * 0.5} />);
        }
        return (
          <AbsoluteFill style={{ background: BG }}>
            <Cam t={t} drift={0.5} shake={shakeAt(t, [B(8), B(16)], 14)} keys={[{ t: 0, s: 1.1 }, { t: B(8), s: 1 }, { t: B(16), s: 1.04 }, { t: B(16.5), s: 1, ease: EXPO }]}>
              <Layer>
                <svg width={1080} height={1920} style={{ position: 'absolute' }}>{dots}</svg>
                <div style={{ position: 'absolute', left: 0, top: 1210, width: 1080, textAlign: 'center', fontFamily: F.space, fontSize: 46, color: '#bdb5a8', letterSpacing: 1 }}>
                  {t < B(15) ? <MaskWords t={t} at={B(9.5)} text="Ideas are cheap." by="word" out={B(14.6)} /> : <MaskWords t={t} at={B(17.5)} text="Shipping is the whole game." by="word" out={B(20.6)} />}
                </div>
              </Layer>
            </Cam>
            <Flash t={t} at={B(16)} color={ORANGE} peak={0.25} dur={0.3} />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[0, 'shimmer', 0.25], [B(4), 'shimmer', 0.2], [B(6.9), 'reverse', 0.35], [B(8), 'impact', 0.45], [B(15), 'zap', 0.35], [B(16), 'boom', 0.45], [B(21), 'whoosh', 0.3]],
      mb: true,
    },
  ],
};

export const S11Particles: React.FC = () => <Film film={film} bg={BG} />;
export default film;
