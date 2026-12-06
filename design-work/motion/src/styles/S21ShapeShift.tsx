/* S21 · ORGANIC BEAT-MORPH · Shape-shifter (radial morph, one shape per beat)
 * One filled outline sampled as 240 radii around a centre. Every shape (squircle, star, flower, gear,
 * blob...) is just a different radius array, so any shape morphs into any other by interpolating radii.
 * Each beat sets a new target; the radii follow through a bouncy spring, superposed, so beats can stack
 * without a jump. On top: +45° of rotation per beat (sprung), a 1 -> 0 kick throb that inflates the shape
 * on every kick, a ghost outline of the previous shape blowing outward, and the palette inverts every bar.
 * After the drop the morph rate doubles (every half beat) with the drums.
 * 120 BPM. Beats: 0-16 one morph per beat (colour swap each bar) · 16 drop, morph every half beat · 28 circle + title.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Flash, Layer, MaskWords, Rise, lerp } from '../kit';
import { F } from '../fonts';
import { BOUNCE, closedPath, lastEvent, morph, morphNum, polar, throb, wave } from './organic';

const BONE = '#efe9df', INK = '#141414', BLUE = '#2b48ff';
const N = 240;
const TAU = Math.PI * 2;
const ang = (i: number) => (i / N) * TAU;
const poly = (k: number, round: number) => Array.from({ length: N }, (_, i) => {
  const seg = TAU / k;
  const a = ((ang(i) % seg) + seg) % seg - seg / 2;
  const p = Math.cos(Math.PI / k) / Math.cos(a);
  return (p * (1 - round) + round) * (1 / (1 + (1 - Math.cos(Math.PI / k)) * 0.0));
});
const star = (k: number, inner: number, sharp = 1.6) => Array.from({ length: N }, (_, i) => inner + (1 - inner) * Math.abs(Math.cos((k * ang(i)) / 2)) ** sharp);
const flower = (k: number, depth: number) => Array.from({ length: N }, (_, i) => 1 - depth + depth * Math.abs(Math.cos((k * ang(i)) / 2)) ** 0.6);
const gear = (k: number) => Array.from({ length: N }, (_, i) => 0.86 + 0.14 * Math.tanh(5 * Math.sin(k * ang(i))));
const blob = (s: number) => Array.from({ length: N }, (_, i) => 0.86 + 0.12 * wave(ang(i) * 2, s));
const circle = Array.from({ length: N }, () => 0.92);

const SHAPES: [string, number[]][] = [
  ['circle', circle], ['squircle', poly(4, 0.55)], ['triangle', poly(3, 0.3).map((r) => r * 1.12)], ['star', star(5, 0.48)],
  ['flower', flower(6, 0.32)], ['gear', gear(12)], ['blob', blob(2)], ['diamond', poly(4, 0.12)],
  ['burst', star(16, 0.78, 3)], ['trefoil', flower(3, 0.42)], ['hexagon', poly(6, 0.25)], ['star 8', star(8, 0.58, 2.2)],
];

const film: FilmDef = {
  id: 's21', bpm: 120, music: 'music/s21.wav', grain: 0.14, vignette: 0.25,
  shots: [
    {
      from: 0, to: 30, name: 'shapes',
      render: ({ t, B }) => {
        // events: every beat 1..15, every half beat 16..27.5, final circle at 28
        const EV = [0, ...Array.from({ length: 15 }, (_, i) => B(i + 1)), ...Array.from({ length: 24 }, (_, i) => B(16 + i * 0.5)), B(28)];
        const shapeOf = (k: number) => (k === 0 || k === EV.length - 1 ? SHAPES[0] : SHAPES[k % SHAPES.length]);
        const k = Math.max(0, lastEvent(t, EV));
        const r = morph(t, EV, (j) => shapeOf(j)[1], BOUNCE);
        const rot = morphNum(t, EV, (j) => (j === EV.length - 1 ? Math.round((j - 1) / 8) * 360 : j * 45), BOUNCE);
        const kick = throb(t, B, 0, 28, 0.32);
        const bar = Math.floor(t / B(4));
        const scheme = [[BONE, BLUE], [BLUE, BONE], [INK, BLUE], [BONE, INK]][t >= B(28) ? 0 : bar % 4];
        const R = 380 * (1 + 0.07 * kick) * (t >= B(16) && t < B(28) ? 0.92 : 1);
        const cx = 540, cy = 960;
        const pts = polar(r.map((v, i) => R * v * (1 + 0.012 * wave(ang(i) * 3 + t * 3, 1))), cx, cy, (rot * Math.PI) / 180);
        // ghost: previous target shape, blowing outward and fading over half a beat
        const prev = shapeOf(Math.max(0, k - 1))[1];
        const ge = k > 0 ? lerp(t, EV[k], EV[k] + B(0.7), 0, 1) : 1;
        const ghost = polar(prev.map((v) => R * v * (1 + 0.35 * ge)), cx, cy, ((rot - 45) * Math.PI) / 180);
        const name = shapeOf(k)[0];
        return (
          <AbsoluteFill style={{ background: scheme[0] }}>
            <Cam t={t} drift={0.5}>
              <Layer>
                <svg width={1080} height={1920} style={{ position: 'absolute' }}>
                  {ge < 1 ? <path d={closedPath(ghost)} fill="none" stroke={scheme[1]} strokeWidth={4} opacity={(1 - ge) * 0.7} /> : null}
                  <path d={closedPath(pts)} fill={scheme[1]} />
                </svg>
              </Layer>
              <Layer depth={0.3}>
                <div style={{ position: 'absolute', left: 80, top: 200, fontFamily: F.syne, fontWeight: 800, fontSize: 96, lineHeight: 0.98, color: scheme[1], letterSpacing: -3 }}>
                  {t < B(16) ? (
                    <>
                      <MaskWords t={t} at={0.15} text="One shape." by="word" step={0.08} />
                      <br />
                      <MaskWords t={t} at={B(8)} text="Every beat." by="word" step={0.08} />
                    </>
                  ) : t < B(28) ? (
                    <MaskWords t={t} at={B(16)} text="Twice as fast." by="word" step={0.06} />
                  ) : null}
                </div>
                {t < B(28) ? (
                  <div style={{ position: 'absolute', left: 80, right: 80, top: 1490, display: 'flex', justifyContent: 'space-between', fontFamily: F.mono, fontSize: 34, color: scheme[1], letterSpacing: 4 }}>
                    <span>{String(k).padStart(2, '0')} / {name.toUpperCase()}</span>
                    <span>{t < B(16) ? '1 / BEAT' : '2 / BEAT'}</span>
                  </div>
                ) : null}
                {t >= B(28.2) ? (
                  <div style={{ position: 'absolute', left: 0, right: 0, top: 890, textAlign: 'center', fontFamily: F.syne, fontWeight: 800, fontSize: 120, color: BONE, letterSpacing: -4 }}>
                    <Rise t={t} at={B(28.2)} y={40} spring="bouncy">shape-shift.</Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
            <Flash t={t} at={B(16)} color={BONE} dur={0.2} peak={0.6} />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        ...Array.from({ length: 15 }, (_, i) => [B(i + 1), i % 4 === 3 ? 'pop' : 'pop-soft', 0.3] as [number, 'pop', number]),
        [B(12), 'riser', 0.2],
        [B(16), 'impact', 0.4],
        ...Array.from({ length: 24 }, (_, i) => [B(16 + i * 0.5), 'bubble', i % 2 ? 0.18 : 0.28] as [number, 'bubble', number]),
        [B(28), 'boom', 0.35], [B(28.2), 'shimmer', 0.2],
      ],
    },
  ],
};

export const S21ShapeShift: React.FC = () => <Film film={film} bg={BONE} />;
export default film;
