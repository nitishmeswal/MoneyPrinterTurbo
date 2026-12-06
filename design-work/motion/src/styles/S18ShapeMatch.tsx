/* S18 · CUT STYLE · Graphic match cuts (shape continuity)
 * Hard cuts between unrelated images that share one shape in the same place and size: the full moon,
 * an orange, an iris, a record label, and back to the moon (a loop). Each photo is measured (circle
 * centre + radius in source pixels) and transformed so its circle sits exactly at (540, 880) with
 * radius 270, so the circle never jumps while the world around it changes. One continuous camera push
 * runs across all cuts (motion continuity on top of shape continuity), the record spins around its
 * label centre, and a thin guide ring draws on each cut to show the technique.
 * 90 BPM. Cuts on beats 6, 12, 18, 24 (music stabs on the cuts).
 */
import React from 'react';
import { AbsoluteFill, Img } from 'remotion';
import { FilmDef, Film, MaskWords, Draw, lerp, src, EXPO } from '../kit';
import { F } from '../fonts';

const TX = 540, TY = 880, R = 350;
// measured in the 1080×1920 source photos (design-work review: photo circle measurements)
const SHOTS = [
  { img: 'moon', cx: 473, cy: 397, r: 80, word: 'the moon', from: 0, to: 6 },
  { img: 'studio-orange', cx: 583, cy: 621, r: 126, word: 'an orange', from: 6, to: 12 },
  { img: 'eye', cx: 552, cy: 890, r: 333, word: 'an eye', from: 12, to: 18 },
  { img: 'vinyl', cx: 500, cy: 990, r: 236, word: 'a record', from: 18, to: 24, spin: true },
  { img: 'moon', cx: 473, cy: 397, r: 80, word: 'the moon', from: 24, to: 26 },
];

const film: FilmDef = {
  id: 's18', bpm: 90, music: 'music/s18.wav', grain: 0.25, vignette: 0.45,
  shots: SHOTS.map((s, i) => ({
    from: s.from, to: s.to, name: s.img,
    render: ({ t, T, B }) => {
      const k = R / s.r;
      const push = 1 + 0.16 * Math.min(1, T / B(26)); // one push across the whole film
      const rot = s.spin ? t * 40 : 0;
      const ring = lerp(t, 0, 0.6, 0, 1, EXPO);
      const ringOut = lerp(t, 0.6, 1.2, 0, 1);
      return (
        <AbsoluteFill style={{ background: '#000' }}>
          <AbsoluteFill style={{ transform: `scale(${push})`, transformOrigin: `${TX}px ${TY}px` }}>
            <div style={{ position: 'absolute', left: TX - s.cx * k, top: TY - s.cy * k, width: 1080 * k, height: 1920 * k, transform: `rotate(${rot}deg)`, transformOrigin: `${s.cx * k}px ${s.cy * k}px` }}>
              <Img src={src(`img/${s.img}.jpg`)} style={{ width: '100%', height: '100%', filter: 'contrast(1.06)' }} />
            </div>
            {i > 0 && ringOut < 1 ? (
              <svg width={1080} height={1920} style={{ position: 'absolute', opacity: 1 - ringOut }}>
                <Draw d={`M ${TX + R + 18} ${TY} A ${R + 18} ${R + 18} 0 1 1 ${TX + R + 17.9} ${TY - 3}`} p={ring} stroke="#fff" width={3} />
              </svg>
            ) : null}
          </AbsoluteFill>
          <div style={{ position: 'absolute', left: 0, right: 0, top: 1420, textAlign: 'center', fontFamily: F.dmserifI, fontSize: 72, color: '#f5efe4', textShadow: '0 2px 20px rgba(0,0,0,0.6)' }}>
            <MaskWords t={t} at={0.25} text={s.word} by="word" out={B(s.to - s.from) - 0.6} />
          </div>
          <div style={{ position: 'absolute', left: 0, right: 0, top: 220, textAlign: 'center', fontFamily: F.space, fontSize: 32, letterSpacing: 12, color: '#f5efe4', opacity: 0.8 }}>
            {i === 0 ? <MaskWords t={t} at={B(1)} text="SAME SHAPE." by="word" /> : i === 3 ? <MaskWords t={t} at={B(1)} text="NEW WORLD." by="word" /> : null}
          </div>
        </AbsoluteFill>
      );
    },
    sfx: () => (i ? [[0, 'thud', 0.35], [0.02, 'shutter', 0.2]] : [[0.25, 'shimmer', 0.2]]) as [number, 'thud', number][],
  })),
};

export const S18ShapeMatch: React.FC = () => <Film film={film} bg="#000" />;
export default film;
