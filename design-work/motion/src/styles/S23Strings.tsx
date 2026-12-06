/* S23 · ORGANIC BEAT-MORPH · Plucked strings (standing-wave physics, anticipation on the beat)
 * Seven vertical strings. A pluck is a finger pulling the string into a triangle for the last 0.2 s before
 * the beat (anticipation), releasing ON the kick; after release the string is a sum of standing-wave modes,
 * u(s, t) = A · Σ (2 / (n²π² β(1-β))) sin(nπβ) sin(nπs) cos(ωₙ t) · e^(-γt), the real solution for a
 * plucked string, slowed to a visible 2.6 Hz fundamental so the modes read on camera. Each pluck has its
 * own pitched sound (harp-0..6, the same pentatonic as the score), a ring at the pluck point and the note
 * name floating off. The pattern grows: one string per beat (arpeggio), then pairs, then on the drop a full
 * strum on every beat with a camera push.
 * 110 BPM. Beats: 0-8 arpeggio · 8-16 pairs · 16 drop: strum every beat · 24 last strum rings out.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Layer, MaskWords, Rise, lerp, mix, EXPO, Sfx } from '../kit';
import { F } from '../fonts';
import { openPath, V2 } from './organic';

const BG = '#0f0e0c', STR = '#efe3cc', AMBER = '#ffb02e', WOOD = '#3a2a1e', DIM = '#6c6356';
const XS = [180, 300, 420, 540, 660, 780, 900];
const TOP = 440, BOT = 1600, L = BOT - TOP;
const NOTES = ['A', 'C', 'D', 'E', 'G', 'A', 'C'];
const PULL = 0.2; // seconds of pull before the beat

// pluck list: [beat, string, position along the string (0..1), amplitude px]
type Pl = [number, number, number, number];
const PLUCKS: Pl[] = [];
const ARP = [0, 2, 4, 6, 5, 3, 1, 3];
for (let b = 1; b < 8; b++) PLUCKS.push([b, ARP[b], 0.32 + 0.05 * (b % 3), 70]);
const PAIRS = [[0, 4], [1, 5], [2, 6], [3, 6], [0, 3], [2, 5], [1, 4], [0, 6]];
for (let b = 8; b < 16; b++) PAIRS[b - 8].forEach((s, i) => PLUCKS.push([b + i * 0.04, s, 0.3 + 0.08 * i, 74]));
for (let b = 16; b <= 24; b++) for (let s = 0; s < 7; s++) PLUCKS.push([b + s * 0.035, b % 2 ? 6 - s : s, 0.28, b === 24 ? 84 : 66]);

const MODES = 4, F1 = 2.6, GAMMA = 1.6;
const coef = (beta: number) => Array.from({ length: MODES }, (_, i) => {
  const n = i + 1;
  return (2 / (n * n * Math.PI * Math.PI * beta * (1 - beta))) * Math.sin(n * Math.PI * beta);
});

const film: FilmDef = {
  id: 's23', bpm: 110, music: 'music/s23.wav', grain: 0.22, vignette: 0.5,
  shots: [
    {
      from: 0, to: 26, name: 'strings',
      render: ({ t, B }) => {
        const strings = XS.map((x, si) => {
          // displacement at 48 points along the string = sum of every pluck on this string
          const pts: V2[] = [];
          const mine = PLUCKS.filter((p) => p[1] === si && t > B(p[0]) - PULL);
          let glow = 0;
          for (let k = 0; k <= 48; k++) {
            const s = k / 48;
            let u = 0;
            for (const [b, , beta, A] of mine) {
              const at = B(b);
              const dt = t - at;
              if (dt < 0) {
                // the finger pulls the string into a triangle
                const pull = lerp(t, at - PULL, at, 0, 1, (x) => x * x);
                // only the latest pluck pulls; earlier vibration keeps going underneath
                u += A * pull * (s < beta ? s / beta : (1 - s) / (1 - beta));
              } else if (dt < 3) {
                const c = coef(beta);
                let v = 0;
                for (let i = 0; i < MODES; i++) v += c[i] * Math.sin((i + 1) * Math.PI * s) * Math.cos(2 * Math.PI * F1 * (i + 1) * dt) * Math.exp(-GAMMA * (1 + i * 0.6) * dt);
                u += A * v;
              }
            }
            pts.push([x + u * (si % 2 ? -1 : 1), TOP + s * L]);
          }
          for (const [b] of mine) {
            const dt = t - B(b);
            glow = Math.max(glow, dt < 0 ? 0.4 : Math.exp(-3 * dt));
          }
          return { pts, glow, x, si };
        });
        return (
          <AbsoluteFill style={{ background: BG }}>
            <Cam t={t} drift={0.4} keys={[{ t: 0, s: 1 }, { t: B(15.6), s: 1 }, { t: B(16.4), s: 1.12, ease: EXPO }, { t: B(24), s: 1.12 }, { t: B(26), s: 1.05 }]}>
              <Layer>
                {/* bridge + nut */}
                <div style={{ position: 'absolute', left: 110, width: 860, top: TOP - 40, height: 30, background: WOOD, borderRadius: 6, boxShadow: '0 10px 30px rgba(0,0,0,0.5)' }} />
                <div style={{ position: 'absolute', left: 110, width: 860, top: BOT + 10, height: 30, background: WOOD, borderRadius: 6, boxShadow: '0 10px 30px rgba(0,0,0,0.5)' }} />
                <svg width={1080} height={1920} style={{ position: 'absolute' }}>
                  <defs>
                    <filter id="sglow" x="-50%" y="-10%" width="200%" height="120%"><feGaussianBlur stdDeviation={10} /></filter>
                  </defs>
                  {strings.map((s) => (
                    <g key={s.si}>
                      {s.glow > 0.05 ? <path d={openPath(s.pts)} fill="none" stroke={AMBER} strokeWidth={18} opacity={s.glow * 0.55} filter="url(#sglow)" /> : null}
                      <path d={openPath(s.pts)} fill="none" stroke={s.glow > 0.3 ? mixHex(STR, AMBER, s.glow) : STR} strokeWidth={3 + (6 - s.si) * 0.7} strokeLinecap="round" />
                      <circle cx={s.x} cy={TOP} r={8} fill={DIM} />
                      <circle cx={s.x} cy={BOT} r={8} fill={DIM} />
                    </g>
                  ))}
                  {/* pluck rings + note names */}
                  {PLUCKS.map(([b, si, beta], i) => {
                    const dt = t - B(b);
                    if (dt < 0 || dt > 0.9) return null;
                    const y = TOP + beta * L;
                    const e = EXPO(Math.min(1, dt / 0.9));
                    return (
                      <g key={i} opacity={1 - e}>
                        <circle cx={XS[si]} cy={y} r={10 + 70 * e} fill="none" stroke={AMBER} strokeWidth={3} />
                        {b < 16 ? <text x={XS[si] + 26} y={y - 20 - 90 * e} fontFamily={F.mono} fontSize={30} fill={AMBER}>{NOTES[si]}</text> : null}
                      </g>
                    );
                  })}
                </svg>
              </Layer>
              <Layer depth={0.25}>
                <div style={{ position: 'absolute', left: 110, top: 150, fontFamily: F.syne, fontWeight: 800, fontSize: 84, lineHeight: 1, color: STR, letterSpacing: -2 }}>
                  {t < B(16) ? (
                    <><MaskWords t={t} at={0.2} text="Pull back." by="word" step={0.08} />{' '}<span style={{ color: AMBER }}><MaskWords t={t} at={B(1)} text="Let go." by="word" step={0.08} /></span></>
                  ) : (
                    <><MaskWords t={t} at={B(16)} text="On every" by="word" step={0.06} />{' '}<span style={{ color: AMBER }}><MaskWords t={t} at={B(16.3)} text="kick." by="word" /></span></>
                  )}
                </div>
                <div style={{ position: 'absolute', left: 110, top: 1680, fontFamily: F.mono, fontSize: 28, color: DIM, letterSpacing: 2 }}>
                  {t < B(8) ? 'ARPEGGIO · 1 STRING / BEAT' : t < B(16) ? 'PAIRS · 2 STRINGS / BEAT' : 'STRUM · 7 STRINGS / BEAT'}
                </div>
                {t >= B(24.3) ? (
                  <div style={{ position: 'absolute', left: 0, right: 0, top: 900, textAlign: 'center', fontFamily: F.syne, fontWeight: 800, fontSize: 110, color: AMBER, letterSpacing: -3, textShadow: '0 0 40px rgba(0,0,0,0.9)' }}>
                    <Rise t={t} at={B(24.3)} y={30} spring="bouncy">let it ring.</Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        ...PLUCKS.map(([b, si]) => [B(b), `harp-${si}` as Sfx, b >= 16 ? 0.16 : 0.34] as [number, Sfx, number]),
        [B(12), 'riser', 0.18], [B(16), 'impact', 0.35], [B(24), 'boom', 0.3],
      ],
      mb: true,
    },
  ],
};

function mixHex(a: string, b: string, p: number) {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return `rgb(${pa.map((v, i) => Math.round(mix(v, pb[i], Math.min(1, p)))).join(',')})`;
}

export const S23Strings: React.FC = () => <Film film={film} bg={BG} />;
export default film;
