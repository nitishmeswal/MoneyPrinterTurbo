/* S02 · HOOK · Zoom through the letter (portal transition)
 * The word FOCUS is set huge on deep green. The counter of the "O" is a hole: the next scene (a photo) is
 * already visible through it. The camera pushes slowly, then accelerates exponentially into the O (scale
 * 1 → 22 with a hard ease-in) so the hole swallows the frame: an in-camera transition with no cut.
 * Inside, the photo keeps a Ken Burns drift and the line reveals in masked serif italics. At the end the
 * move runs backwards, the photo shrinks into the O, and the last frame equals the first: a perfect loop.
 * 110 BPM. Beats: 0-6.5 word + push · 6.5-8 zoom-through (riser) · 8 hit · 9/10 headline · 18-22 zoom back out.
 */
import React from 'react';
import { AbsoluteFill, Img } from 'remotion';
import { FilmDef, Film, H, INX, Rise, MaskWords, W, lerp, mix, src, EXPO, INOUT, keys } from '../kit';
import { F } from '../fonts';

const GREEN = '#10362a', CREAM = '#f3ead7', GOLD = '#d9b26a';
const CX = 352, CY = 860; // centre of the O's counter
const ORX = 96, ORY = 112, IRX = 46, IRY = 90;

/** Zoom factor from the camera timeline: 1 at rest, 22 through the hole. */
const zoomAt = (t: number, B: (n: number) => number) => {
  const inn = lerp(t, B(6.5), B(8), 0, 1, INX);
  const out = lerp(t, B(18.5), B(21.5), 0, 1, (x) => 1 - INX(1 - x));
  const k = inn * (1 - out);
  return Math.exp(Math.log(22) * k) * mix(1, 1.06, lerp(t, 0, B(6.5), 0, 1, INOUT) * (1 - out));
};

const Word: React.FC<{ t: number; B: (n: number) => number }> = ({ t, B }) => {
  const z = zoomAt(t, B);
  const id = 'focus-hole';
  return (
    <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: `${CX}px ${CY}px` }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <defs>
          <mask id={id}>
            <rect width={W} height={H} fill="white" />
            <ellipse cx={CX} cy={CY} rx={IRX} ry={IRY} fill="black" />
          </mask>
        </defs>
        <rect width={W} height={H} fill={GREEN} mask={`url(#${id})`} />
        <path d={`M ${CX - ORX} ${CY} a ${ORX} ${ORY} 0 1 0 ${ORX * 2} 0 a ${ORX} ${ORY} 0 1 0 ${-ORX * 2} 0 Z M ${CX - IRX} ${CY} a ${IRX} ${IRY} 0 1 1 ${IRX * 2} 0 a ${IRX} ${IRY} 0 1 1 ${-IRX * 2} 0 Z`} fill={CREAM} fillRule="evenodd" />
      </svg>
      <div style={{ position: 'absolute', right: W - (CX - ORX - 6), top: CY - 170, height: 340, display: 'flex', alignItems: 'center' }}>
        <Rise t={t} at={0.15} y={60} blur={16}><span style={{ fontFamily: F.dmserif, fontSize: 320, color: CREAM, lineHeight: 1 }}>F</span></Rise>
      </div>
      <div style={{ position: 'absolute', left: CX + ORX + 6, top: CY - 170, height: 340, display: 'flex', alignItems: 'center' }}>
        <span style={{ fontFamily: F.dmserif, fontSize: 320, color: CREAM, lineHeight: 1 }}>
          <MaskWords t={t} at={0.3} text="CUS" step={0.07} />
        </span>
      </div>
      <div style={{ position: 'absolute', left: 70, top: CY - 330, fontFamily: F.inter, fontWeight: 500, fontSize: 38, letterSpacing: 6, color: GOLD, textTransform: 'uppercase' }}>
        <Rise t={t} at={0.9} y={20}>The one skill nobody teaches</Rise>
      </div>
      <div style={{ position: 'absolute', left: 70, top: CY + 220, width: 940, fontFamily: F.dmserifI, fontSize: 56, color: CREAM, opacity: 0.8 }}>
        <Rise t={t} at={1.6} y={20}>look closer.</Rise>
      </div>
    </AbsoluteFill>
  );
};

const Inside: React.FC<{ t: number; B: (n: number) => number }> = ({ t, B }) => {
  const z = zoomAt(t, B);
  // the photo is seen through the hole: it counter-scales so it reads as a deeper plane
  const ps = mix(0.32, 1, Math.min(1, Math.log(z) / Math.log(22)));
  const drift = keys(t, [[0, 1.06], [B(24), 1.2]]);
  return (
    <AbsoluteFill style={{ transform: `scale(${ps})`, transformOrigin: `${CX}px ${CY}px` }}>
      <Img src={src('img/summit.jpg')} style={{ width: W, height: H, objectFit: 'cover', transform: `scale(${drift})` }} />
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,0) 45%, rgba(8,20,15,0.75) 100%)' }} />
      <div style={{ position: 'absolute', left: 80, bottom: 260, fontFamily: F.dmserifI, fontSize: 150, lineHeight: 1, color: CREAM }}>
        <MaskWords t={t} at={B(9)} text="one thing," by="word" step={0.12} out={B(17.5)} />
        <br />
        <MaskWords t={t} at={B(10)} text="at a time." by="word" step={0.12} out={B(17.6)} />
      </div>
      <div style={{ position: 'absolute', left: 84, bottom: 200, height: 3, width: 520 * lerp(t, B(11), B(13), 0, 1, EXPO) * (1 - lerp(t, B(17.4), B(18), 0, 1)), background: GOLD }} />
    </AbsoluteFill>
  );
};

const film: FilmDef = {
  id: 's02', bpm: 110, music: 'music/s02.wav', grain: 0.18, vignette: 0.3,
  shots: [
    {
      from: 0, to: 24, name: 'portal',
      render: ({ t, B }) => (
        <AbsoluteFill style={{ background: GREEN }}>
          <Inside t={t} B={B} />
          {zoomAt(t, B) < 21.5 ? <Word t={t} B={B} /> : null}
        </AbsoluteFill>
      ),
      sfx: (B) => [[0.15, 'thud', 0.35], [0.9, 'whoosh-soft', 0.2], [B(6.2), 'reverse', 0.4], [B(8), 'boom', 0.45], [B(9), 'swish', 0.25], [B(10), 'swish', 0.25], [B(18.4), 'whoosh', 0.35], [B(21.5), 'thud', 0.4]],
      mb: true,
    },
  ],
};

export const S02ZoomThrough: React.FC = () => <Film film={film} bg={GREEN} />;
export default film;
