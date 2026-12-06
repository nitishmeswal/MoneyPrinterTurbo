/* S30 · ORGANIC BEAT-MORPH · Paper fold (a page folds away on every beat)
 * The frame is a sheet of paper. On every beat, half of it folds over along the centre crease (top-down,
 * right-to-left, bottom-up, left-to-right in turn) and LANDS flat exactly on the kick, revealing the next
 * page. Real CSS 3D: the moving half is the old page clipped to that half and rotated about the crease; past
 * 90° it is swapped for the back face (the next page's opposite half), so at 180° it lies flat and the new
 * page is complete with no cut. The fold accelerates like a falling flap (starts 0.4 beat early, ease-in),
 * bounces twice on landing, darkens as it turns away from the light and casts a soft shadow across the
 * half it is about to cover. Pages carry one word each, so the folds spell the line.
 * 104 BPM. Beats: 1-8 FOLD THE FRAME ON EVERY BEAT · 8 drop · 9-23 one fold per beat, harder · 24 end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Layer, lerp, mix, INX } from '../kit';
import { F } from '../fonts';

const BONE = '#efe8dc', INK = '#151413', TOMATO = '#ff4a2b', KRAFT = '#cdb48f';
const WORDS = ['FOLD', 'THE', 'FRAME', 'ON', 'EVERY', 'BEAT.', 'LAND', 'IT', 'ON', 'THE', 'KICK.', 'NO', 'CUTS,', 'JUST', 'PAPER', 'AND', 'TIMING.', 'FOLD', 'AGAIN.', 'AND', 'AGAIN.', 'AND', 'AGAIN.', 'FOLD.'];
const SCHEME: [string, string][] = [[BONE, INK], [INK, BONE], [TOMATO, BONE], [KRAFT, INK]];
const DIRS = ['down', 'left', 'up', 'right'] as const;
type Dir = (typeof DIRS)[number];

const Page: React.FC<{ i: number }> = ({ i }) => {
  const [bg, fg] = SCHEME[i % 4];
  const w = WORDS[Math.min(i, WORDS.length - 1)];
  const size = Math.min(560, 960 / (w.length * 0.43));
  return (
    <AbsoluteFill style={{ background: bg }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 960 - size * 0.5, textAlign: 'center', fontFamily: F.bebas, fontSize: size, lineHeight: `${size}px`, color: fg, letterSpacing: -2 }}>{w}</div>
      <div style={{ position: 'absolute', left: 70, top: 170, fontFamily: F.mono, fontSize: 28, letterSpacing: 4, color: fg, opacity: 0.7 }}>{String(i + 1).padStart(2, '0')} / {WORDS.length}</div>
      <div style={{ position: 'absolute', right: 70, top: 170, fontFamily: F.mono, fontSize: 28, letterSpacing: 4, color: fg, opacity: 0.7 }}>{DIRS[i % 4].toUpperCase()}</div>
      <div style={{ position: 'absolute', left: 70, bottom: 300, fontFamily: F.mono, fontSize: 26, letterSpacing: 3, color: fg, opacity: 0.5 }}>FOLD ON THE BEAT · 104 BPM</div>
      {/* paper fibre */}
      <AbsoluteFill style={{ background: 'repeating-linear-gradient(90deg, rgba(0,0,0,0.018) 0 2px, transparent 2px 7px)' }} />
    </AbsoluteFill>
  );
};

const HALF: Record<string, string> = { top: 'inset(0 0 50% 0)', bottom: 'inset(50% 0 0 0)', left: 'inset(0 50% 0 0)', right: 'inset(0 0 0 50%)' };
// moving half, staying half, rotation axis and sign (verified: the flap comes toward the camera)
const GEO: Record<Dir, { move: string; stay: string; axis: 'X' | 'Y'; s: number }> = {
  down: { move: 'top', stay: 'bottom', axis: 'X', s: -1 },
  up: { move: 'bottom', stay: 'top', axis: 'X', s: 1 },
  left: { move: 'right', stay: 'left', axis: 'Y', s: -1 },
  right: { move: 'left', stay: 'right', axis: 'Y', s: 1 },
};
const shade = (side: string, a: number) => {
  // shadow on the half about to be covered, strongest by the crease
  const dir = side === 'bottom' ? '180deg' : side === 'top' ? '0deg' : side === 'left' ? '270deg' : '90deg';
  return `linear-gradient(${dir}, rgba(0,0,0,${0.45 * a}) 0%, rgba(0,0,0,${0.12 * a}) 30%, transparent 55%)`;
};

const film: FilmDef = {
  id: 's30', bpm: 104, music: 'music/s30.wav', grain: 0.22, vignette: 0.3,
  shots: [
    {
      from: 0, to: 26, name: 'fold',
      render: ({ t, B }) => {
        // fold k turns page k into page k+1, landing on beat k+1
        const LEAD = 0.42; // beats of fold before the landing
        const kNow = Math.floor(t / B(1) + LEAD) - 1; // which fold is (or was last) running
        const k = Math.max(-1, Math.min(WORDS.length - 2, kNow));
        let content: React.ReactNode;
        let landed = 0;
        if (k < 0) content = <Page i={0} />;
        else {
          const land = B(k + 1);
          const start = land - B(k >= 7 ? 0.34 : LEAD);
          const dir = DIRS[k % 4];
          const g = GEO[dir];
          let a: number;
          if (t < land) a = 180 * INX(lerp(t, start, land, 0, 1, (x) => x));
          else {
            const tau = t - land;
            a = 180 - (k >= 7 ? 16 : 11) * Math.abs(Math.exp(-7 * tau) * Math.sin(2 * Math.PI * 2.4 * tau));
            landed = Math.max(0, 1 - tau / 0.25);
          }
          if (t < start) content = <Page i={k} />;
          else {
            const rot = (deg: number) => `rotate${g.axis}(${g.s * deg}deg)`;
            const sinA = Math.sin((a * Math.PI) / 180);
            content = (
              <AbsoluteFill style={{ perspective: 2600 }}>
                {/* revealed: next page under the moving half */}
                <AbsoluteFill style={{ clipPath: HALF[g.move] }}><Page i={k + 1} /></AbsoluteFill>
                {/* staying half of the old page + the flap's shadow on it */}
                <AbsoluteFill style={{ clipPath: HALF[g.stay] }}>
                  <Page i={k} />
                  <AbsoluteFill style={{ background: shade(g.stay, a < 90 ? sinA : 1 - (a - 90) / 90 * 0.6) }} />
                </AbsoluteFill>
                {/* the flap */}
                {a < 90 ? (
                  <AbsoluteFill style={{ clipPath: HALF[g.move], transform: rot(a), transformOrigin: '50% 50%' }}>
                    <Page i={k} />
                    <AbsoluteFill style={{ background: `rgba(0,0,0,${0.35 * sinA})` }} />
                  </AbsoluteFill>
                ) : (
                  <AbsoluteFill style={{ clipPath: HALF[g.stay], transform: rot(a - 180), transformOrigin: '50% 50%' }}>
                    <Page i={k + 1} />
                    <AbsoluteFill style={{ background: `rgba(255,255,255,${0.25 * sinA})` }} />
                  </AbsoluteFill>
                )}
              </AbsoluteFill>
            );
          }
        }
        return (
          <AbsoluteFill style={{ background: '#0e0d0c' }}>
            <Cam t={t} drift={0.3} shake={landed * (t > B(8) ? 9 : 5)}>
              <Layer>
                <AbsoluteFill style={{ transform: `scale(${mix(0.94, 0.955, landed)})`, boxShadow: '0 40px 120px rgba(0,0,0,0.6)' }}>{content}</AbsoluteFill>
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        ...Array.from({ length: WORDS.length - 1 }, (_, k) => [B(k + 1) - B(k >= 7 ? 0.3 : 0.38), 'page', 0.22] as [number, 'page', number]),
        ...Array.from({ length: WORDS.length - 1 }, (_, k) => [B(k + 1), 'fold', k === 7 ? 0.5 : 0.32] as [number, 'fold', number]),
        [B(4), 'riser', 0.15], [B(8), 'impact', 0.35], [B(16), 'impact', 0.3], [B(23), 'boom', 0.3],
      ],
    },
  ],
};

export const S30PaperFold: React.FC = () => <Film film={film} bg="#0e0d0c" />;
export default film;
