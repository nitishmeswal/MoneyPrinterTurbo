/* S27 · ORGANIC BEAT-MORPH · Pendulum wave (phase that drifts and realigns on the drop)
 * Sixteen pendulums seen from above. Pendulum i makes exactly 12 + i swings in 12 seconds, so the leader
 * (i = 0) has a 1 s period at 120 BPM and reaches an extreme on EVERY beat, while the others drift out of
 * phase: one travelling wave, then two, three, four interleaved rows, apparent chaos, and at exactly 12 s
 * they all line up again (the drop). Nothing is keyframed: it is y = A·cos(2πt / Pᵢ), and the beat sync is
 * designed into the periods. A smooth curve threads the bobs (the wave you actually see), each bob has a
 * short trail, the extremes flash on the beat, and the camera tilts into 3D as the pattern gets complex.
 * 120 BPM. Beats: 0-1 held · 1 release · every beat the leader hits an extreme · 13 = half cycle (2 rows) · 25 realign (drop) · 28 end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Flash, Layer, MaskWords, Rise, lerp, EIO } from '../kit';
import { F } from '../fonts';
import { openPath, V2 } from './organic';

const BG = '#0c0c0b', BOB = '#f1ebe0', ORANGE = '#ff6b1a', DIM = '#4a463f';
const NP = 16, CYC = 12; // seconds for the full pattern
const XS = Array.from({ length: NP }, (_, i) => 120 + i * 56);
const A = 520, CY = 1000;
const REL = 1, REAL = 25;

const film: FilmDef = {
  id: 's27', bpm: 120, music: 'music/s27.wav', grain: 0.18, vignette: 0.5,
  shots: [
    {
      from: 0, to: 28, name: 'pendulums',
      render: ({ t, B }) => {
        const t0 = B(REL);
        const pos = (i: number, tt: number) => {
          const P = CYC / (12 + i);
          const amp = A * (tt < t0 ? 1 : Math.exp(-(tt - t0) * 0.012));
          const hold = tt < t0 ? lerp(tt, 0, t0, 0.92, 1, EIO) : 1; // pulled back to the start
          return CY - amp * hold * (tt < t0 ? 1 : Math.cos((2 * Math.PI * (tt - t0)) / P));
        };
        const bobs: V2[] = XS.map((x, i) => [x, pos(i, t)]);
        const near = t >= B(REAL) - 0.05 && t < B(REAL) + 0.6;
        // beat flashes: the leader hits the top or bottom extreme on each beat
        const beatN = Math.floor((t - t0) / B(1));
        const since = t - t0 - beatN * B(1);
        const pulse = t >= t0 + B(1) ? Math.max(0, 1 - since / 0.3) ** 2 : 0;
        const topHit = beatN % 2 === 0;
        const tilt = lerp(t, B(9), B(14), 0, 38, EIO) * (1 - lerp(t, B(23), B(25), 0, 1, EIO)) + lerp(t, B(25.5), B(27.5), 0, 22, EIO);
        const phaseLabel = (() => {
          const p = (t - t0) / CYC;
          if (t < t0) return 'HOLD';
          if (p > 0.97 && p < 1.03) return 'ALIGNED';
          if (Math.abs(p - 0.5) < 0.03) return '1/2 · TWO ROWS';
          if (Math.abs(p - 1 / 3) < 0.025 || Math.abs(p - 2 / 3) < 0.025) return '1/3 · THREE ROWS';
          if (Math.abs(p - 0.25) < 0.02 || Math.abs(p - 0.75) < 0.02) return '1/4 · FOUR ROWS';
          return p < 0.12 ? 'ONE WAVE' : 'DRIFTING';
        })();
        return (
          <AbsoluteFill style={{ background: BG }}>
            <Cam t={t} drift={0.35}>
              <Layer><div style={{ position: 'absolute', inset: 0, transform: `perspective(2200px) rotateX(${tilt}deg)`, transformOrigin: '50% 55%' }}>
                <svg width={1080} height={1920} style={{ position: 'absolute', overflow: 'visible' }}>
                  {/* guides: the two extremes and the centre line */}
                  {[CY - A, CY, CY + A].map((y, k) => (
                    <line key={k} x1={80} x2={1000} y1={y} y2={y} stroke={k === 1 ? DIM : ORANGE} strokeWidth={k === 1 ? 1.5 : 2} strokeDasharray={k === 1 ? '4 10' : undefined} opacity={k === 1 ? 0.8 : 0.15 + (topHit === (k === 0) ? pulse * 0.85 : 0)} />
                  ))}
                  {/* pivots + strings from above: a thin line from each pivot rail */}
                  {XS.map((x, i) => <line key={`s${i}`} x1={x} x2={bobs[i][0]} y1={CY} y2={bobs[i][1]} stroke={DIM} strokeWidth={1.4} opacity={0.6} />)}
                  {/* the wave through the bobs */}
                  <path d={openPath(bobs)} fill="none" stroke={ORANGE} strokeWidth={near ? 6 : 3} opacity={0.75} />
                  {/* trails */}
                  {XS.map((x, i) => (
                    <path key={`t${i}`} d={openPath(Array.from({ length: 7 }, (_, k) => [x, pos(i, t - k * 0.035)] as V2))} fill="none" stroke={BOB} strokeWidth={18} strokeLinecap="round" opacity={0.12} />
                  ))}
                  {bobs.map(([x, y], i) => (
                    <g key={`b${i}`}>
                      <circle cx={x} cy={y + 10} r={20} fill="#000" opacity={0.5} />
                      <circle cx={x} cy={y} r={i === 0 ? 22 : 19} fill={i === 0 ? ORANGE : BOB} />
                      <circle cx={x - 6} cy={y - 6} r={6} fill="#fff" opacity={0.55} />
                    </g>
                  ))}
                </svg>
              </div></Layer>
              <Layer depth={0.2}>
                <div style={{ position: 'absolute', left: 80, top: 160, fontFamily: F.tight, fontWeight: 800, fontSize: 82, lineHeight: 1, color: BOB, letterSpacing: -2 }}>
                  {t < B(13) ? (
                    <><MaskWords t={t} at={0.2} text="16 pendulums." by="word" step={0.07} /><br /><span style={{ color: DIM }}><MaskWords t={t} at={B(1)} text="16 tempos." by="word" step={0.07} /></span></>
                  ) : t < B(REAL) ? (
                    <><MaskWords t={t} at={B(13)} text="Out of sync," by="word" step={0.07} /><br /><span style={{ color: DIM }}><MaskWords t={t} at={B(13.5)} text="on purpose." by="word" step={0.07} /></span></>
                  ) : (
                    <><MaskWords t={t} at={B(REAL)} text="Then, on the beat:" by="word" step={0.06} /><br /><span style={{ color: ORANGE }}><MaskWords t={t} at={B(REAL + 0.5)} text="together." by="word" /></span></>
                  )}
                </div>
                <div style={{ position: 'absolute', left: 80, right: 80, top: 1700, display: 'flex', justifyContent: 'space-between', fontFamily: F.mono, fontSize: 28, color: '#8c867c', letterSpacing: 3 }}>
                  <span>{phaseLabel}</span>
                  <span>T {Math.max(0, t - t0).toFixed(2)} / {CYC}.00 s</span>
                </div>
                {t >= B(26) ? (
                  <div style={{ position: 'absolute', left: 80, top: 1560, fontFamily: F.mono, fontSize: 30, color: ORANGE, letterSpacing: 2 }}>
                    <Rise t={t} at={B(26)} y={20}>Pᵢ = 12 s / (12 + i)</Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
            <Flash t={t} at={B(REAL)} color={ORANGE} dur={0.25} peak={0.3} />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        [0.1, 'tick', 0.2], [B(REL), 'whoosh-soft', 0.25],
        ...Array.from({ length: REAL - REL - 1 }, (_, i) => [B(REL + 1 + i), 'tock', i % 2 ? 0.22 : 0.3] as [number, 'tock', number]),
        [B(13), 'chime', 0.25], [B(21), 'riser', 0.2], [B(REAL), 'boom', 0.4], [B(REAL), 'chime', 0.3],
      ],
      mb: true,
    },
  ],
};

export const S27PendulumWave: React.FC = () => <Film film={film} bg={BG} />;
export default film;
