/* S07 · ANIMATION STYLE · Liquid / gooey morph
 * Metaballs: circles under a "goo" filter (Gaussian blur + alpha threshold) so shapes that touch melt into
 * one surface with surface-tension necks. A drop falls with squash-and-stretch, splashes into droplets
 * that orbit, merges into a pill that carries the headline, splits into three bullet dots for the list,
 * and finally everything is pulled back into one drop that pops. Soft serif type, warm palette.
 * 96 BPM. Beats: 0-3 drop + splash · 3-8 orbit · 8 merge to pill + "smooth." · 12-17 bullets · 18-20 collapse + pop.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, H, Layer, Rise, W, lerp, mix, spr, EXPO, EIO, MaskWords } from '../kit';
import { F } from '../fonts';

const CREAM = '#f6efe6', RED = '#e8432e', PEACH = '#ffb38a', INK = '#2b1d17';
type Blob = { x: number; y: number; r: number; sx?: number; sy?: number };

const Goo: React.FC<{ blobs: Blob[]; color: string; id: string; rects?: { x: number; y: number; w: number; h: number }[] }> = ({ blobs, color, id, rects = [] }) => (
  <svg width={W} height={H} style={{ position: 'absolute' }}>
    <filter id={id} x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur in="SourceGraphic" stdDeviation={26} result="b" />
      <feColorMatrix in="b" mode="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 36 -16" />
    </filter>
    <g filter={`url(#${id})`} fill={color}>
      {blobs.map((b, i) => <ellipse key={i} cx={b.x} cy={b.y} rx={b.r * (b.sx ?? 1)} ry={b.r * (b.sy ?? 1)} />)}
      {rects.map((r, i) => <rect key={`r${i}`} x={r.x} y={r.y} width={r.w} height={r.h} rx={r.h / 2} />)}
    </g>
  </svg>
);

const CX = W / 2, CY = 960;

const film: FilmDef = {
  id: 's07', bpm: 96, music: 'music/s07.wav', grain: 0.12,
  shots: [
    {
      from: 0, to: 22, name: 'liquid',
      render: ({ t, B }) => {
        // 1. drop falls (stretch), hits (squash), splashes
        const fall = lerp(t, 0, B(1.6), 0, 1, (x) => x * x);
        const hit = B(1.6);
        const splash = lerp(t, hit, hit + B(1.4), 0, 1, EXPO);
        // 2. orbit
        const orbitA = (t - hit) * 1.6;
        // 3. merge to pill at beat 8, split to bullets at 12, collapse at 18
        const merge = lerp(t, B(7), B(8.2), 0, 1, EIO);
        const pill = lerp(t, B(8), B(9), 0, 1, EXPO);
        const split = lerp(t, B(11.6), B(12.8), 0, 1, EIO);
        const collapse = lerp(t, B(17.5), B(18.6), 0, 1, EIO);
        const pop = spr(t, B(18.6), 'bouncy');
        const gone = lerp(t, B(19.2), B(19.6), 0, 1);
        const blobs: Blob[] = [];
        const peach: Blob[] = [];
        let rect: { x: number; y: number; w: number; h: number } | null = null;
        if (t < hit) {
          const v = fall;
          blobs.push({ x: CX, y: mix(-200, CY, fall), r: 90, sx: mix(1, 0.75, v), sy: mix(1, 1.4, v) });
        } else if (t < B(7)) {
          const sq = 1 - lerp(t, hit, hit + 0.35, 0, 1, EXPO);
          blobs.push({ x: CX, y: CY, r: 120 * (1 - splash * 0.45), sx: 1 + sq * 0.6, sy: 1 - sq * 0.4 });
          for (let i = 0; i < 6; i++) {
            const a = (i / 6) * Math.PI * 2 + orbitA * (i % 2 ? 1 : -0.7);
            const rr = mix(40, 190 + (i % 3) * 45, splash) * (1 + 0.28 * Math.sin(t * 2.3 + i * 1.7));
            (i % 2 ? peach : blobs).push({ x: CX + Math.cos(a) * rr, y: CY + Math.sin(a) * rr * 1.2, r: mix(70, 70 + (i % 3) * 14, splash) });
          }
        } else if (t < B(11.6)) {
          for (let i = 0; i < 6; i++) {
            const a = (i / 6) * Math.PI * 2 + orbitA * (i % 2 ? 1 : -0.7);
            const rr = mix((190 + (i % 3) * 45) * (1 + 0.28 * Math.sin(t * 2.3 + i * 1.7)), 0, merge);
            blobs.push({ x: CX + Math.cos(a) * rr, y: CY + Math.sin(a) * rr * 1.2, r: mix(70 + (i % 3) * 14, 30, merge) });
          }
          blobs.push({ x: CX, y: CY, r: mix(66, 150, merge) * (1 - pill * 0.2) });
          rect = { x: CX - mix(0, 420, pill), y: CY - 120, w: mix(0, 840, pill), h: 240 };
        } else {
          // three bullets on the left, each with a word; later all pulled into one drop
          for (let i = 0; i < 3; i++) {
            const tx = mix(200, CX, collapse), ty = mix(1180 + i * 200, CY, collapse);
            blobs.push({ x: mix(CX - 300 + i * 300, tx, split), y: mix(CY, ty, split), r: mix(110, 54, split) * (1 - gone) * (collapse > 0 ? mix(1, 1.6, collapse) : 1) * (t > B(18.6) ? mix(1.3, 1, pop) : 1) });
          }
          if (split < 0.9) rect = { x: CX - 420 * (1 - split), y: CY - 120, w: 840 * (1 - split), h: 240 };
        }
        return (
          <AbsoluteFill style={{ background: CREAM }}>
            <Cam t={t} drift={0.5}>
              <Layer>
                <Goo blobs={peach} color={PEACH} id="g2" />
                <Goo blobs={blobs} color={RED} id="g1" rects={rect ? [rect] : []} />
                {/* headline on the pill */}
                {t >= B(8.4) && t < B(12) ? (
                  <div style={{ position: 'absolute', left: 0, top: CY - 110, width: W, textAlign: 'center', fontFamily: F.frauncesI, fontSize: 170, lineHeight: 1.2, color: CREAM, opacity: 1 - lerp(t, B(11.4), B(11.8), 0, 1) }}>
                    <MaskWords t={t} at={B(8.4)} text="smooth." step={0.05} />
                  </div>
                ) : null}
                <div style={{ position: 'absolute', left: 90, top: 300, fontFamily: F.fraunces, fontWeight: 600, fontSize: 84, color: INK, lineHeight: 1.1 }}>
                  <Rise t={t} at={B(3)} y={30} out={B(17.2)}>Motion that feels</Rise>
                  <Rise t={t} at={B(3.5)} y={30} out={B(17.3)}><span style={{ fontFamily: F.frauncesI, fontWeight: 400, color: RED }}>alive</span> has three rules:</Rise>
                </div>
                {t >= B(12.4) ? ['ease in', 'overshoot', 'then settle.'].map((w, i) => (
                  <div key={w} style={{ position: 'absolute', left: 290, top: 1180 + i * 200 - 50, fontFamily: F.fraunces, fontWeight: 600, fontSize: 84, color: INK }}>
                    <Rise t={t} at={B(12.6 + i)} x={-60} y={0} spring="bouncy" out={B(17.4)}>{w}</Rise>
                  </div>
                )) : null}
                {t >= B(19.4) ? (
                  <div style={{ position: 'absolute', left: 0, top: CY - 70, width: W, textAlign: 'center', fontFamily: F.frauncesI, fontSize: 110, color: INK }}>
                    <Rise t={t} at={B(19.4)} spring="bouncy" y={40}>pop.</Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[B(1.6), 'bubble', 0.5], [B(1.6), 'thud', 0.3], [B(3), 'whoosh-soft', 0.2], [B(7), 'slide', 0.25], [B(8.2), 'pop', 0.35], [B(11.6), 'bubble', 0.3], [B(12.6), 'pop-soft', 0.3], [B(13.6), 'pop-soft', 0.3], [B(14.6), 'pop-soft', 0.3], [B(17.5), 'whoosh-soft', 0.25], [B(18.6), 'pop', 0.45]],
    },
  ],
};

export const S07Liquid: React.FC = () => <Film film={film} bg={CREAM} />;
export default film;
