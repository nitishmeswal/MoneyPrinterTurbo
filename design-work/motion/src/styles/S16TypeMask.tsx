/* S16 · B-ROLL · Footage inside type (text matte) + matte expand reveal
 * The b-roll plays INSIDE giant condensed letters: a dark plate with the word cut out of it (an SVG
 * mask) sits over the moving photo, so the image drifts inside the letterforms. On the hit the matte
 * scales up around a point inside a letter until the cut-out covers the frame and the photo becomes
 * full-screen (a reveal with no cut). The second word pairs a filled word with an outlined one (fill vs
 * stroke contrast) over a different photo.
 * 100 BPM. Beats: 0-7 GO WILD (photo pans in the letters) · 7-8.5 matte expands (reveal) · 8-15 full photo + line ·
 *             15.5 black · 16 SLOW / DOWN · 22 end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Flash, Layer, MaskWords, Photo, Rise, lerp, mix, spr, EXPO, INX } from '../kit';
import { F } from '../fonts';

const PLATE = '#0d0d0c', BONE = '#efe8da';

/** A plate with text cut out of it. lines: [text, y-baseline, fontSize]. */
const Matte: React.FC<{ id: string; lines: [string, number, number][]; scale: number; ox: number; oy: number; opacity?: number }> = ({ id, lines, scale, ox, oy, opacity = 1 }) => (
  <svg width={1080} height={1920} style={{ position: 'absolute', opacity }}>
    <defs>
      <mask id={id} maskUnits="userSpaceOnUse" x={-20000} y={-20000} width={40000} height={40000}>
        <rect x={-20000} y={-20000} width={40000} height={40000} fill="white" />
        <g transform={`translate(${ox} ${oy}) scale(${scale}) translate(${-ox} ${-oy})`}>
          {lines.map(([s, y, fs], i) => <text key={i} x={540} y={y} textAnchor="middle" fontFamily={F.anton} fontSize={fs} fill="black" letterSpacing={-4}>{s}</text>)}
        </g>
      </mask>
    </defs>
    <rect x={0} y={0} width={1080} height={1920} fill={PLATE} mask={`url(#${id})`} />
  </svg>
);

const film: FilmDef = {
  id: 's16', bpm: 100, music: 'music/s16.wav', grain: 0.22, vignette: 0.3,
  shots: [
    {
      from: 0, to: 15.5, name: 'go wild',
      render: ({ t, B }) => {
        const intro = spr(t, 0.1, 'soft');
        const grow = lerp(t, B(6.6), B(8.2), 0, 1, INX);
        const k = Math.exp(Math.log(40) * grow) * mix(0.9, 1, intro);
        return (
          <AbsoluteFill style={{ background: PLATE }}>
            <Cam t={t} drift={0.5}>
              <Layer>
                <Photo name="forest-fog" t={t} a={0} b={B(15)} s0={1.35} s1={1.1} y0={160} y1={-60} filter="contrast(1.1) saturate(0.95)" />
              </Layer>
              <Layer>
                {grow < 0.98 ? <Matte id="m1" lines={[['GO', 900, 560], ['WILD', 1400, 520]]} scale={k} ox={430} oy={1200} /> : null}
                <div style={{ position: 'absolute', left: 0, right: 0, top: 300, textAlign: 'center', fontFamily: F.space, fontSize: 36, letterSpacing: 14, color: BONE, opacity: 1 - grow * 4 }}>
                  <MaskWords t={t} at={0.6} text="48 HOURS · NO SIGNAL" by="word" />
                </div>
                <div style={{ position: 'absolute', left: 0, right: 0, top: 1560, textAlign: 'center', fontFamily: F.dmserifI, fontSize: 52, color: BONE, opacity: (1 - grow * 4) * lerp(t, B(3), B(4)) }}>a weekend guide</div>
                <div style={{ position: 'absolute', left: 80, bottom: 260, color: '#fff' }}>
                  <Rise t={t} at={B(9)} y={40} out={B(14.6)}><div style={{ fontFamily: F.anton, fontSize: 150, lineHeight: 0.95, textShadow: '0 10px 40px rgba(0,0,0,0.4)' }}>LEAVE THE<br />PHONE IN<br />THE CAR.</div></Rise>
                  <Rise t={t} at={B(10.5)} y={20} out={B(14.6)}><div style={{ fontFamily: F.space, fontSize: 36, marginTop: 24, letterSpacing: 4 }}>RULE 01 / 05</div></Rise>
                </div>
              </Layer>
            </Cam>
            <Flash t={t} at={B(8.2)} dur={0.2} color="#fff" peak={0.5} />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[0.1, 'thud', 0.3], [0.6, 'swish', 0.2], [B(6.2), 'reverse', 0.35], [B(8), 'boom', 0.45], [B(9), 'swish', 0.25], [B(10.5), 'tick', 0.25], [B(14.8), 'whoosh-soft', 0.25]],
      mb: true,
    },
    {
      from: 15.5, to: 22, name: 'slow down',
      render: ({ t, B }) => {
        const p = spr(t, B(0.5), 'slam');
        return (
          <AbsoluteFill style={{ background: PLATE }}>
            <Cam t={t} drift={0.6} keys={[{ t: 0, s: 1.08 }, { t: B(6.5), s: 1 }]}>
              <Layer>
                <Photo name="wave" t={t} a={0} b={B(6.5)} s0={1.2} s1={1.3} x0={-40} x1={40} />
              </Layer>
              <Layer>
                <Matte id="m2" lines={[['SLOW', 980, 470]]} scale={mix(1.3, 1, p)} ox={540} oy={800} opacity={Math.min(1, p * 3)} />
                <div style={{ position: 'absolute', left: 0, right: 0, top: 1010, textAlign: 'center', fontFamily: F.anton, fontSize: 470, lineHeight: 1, color: 'transparent', WebkitTextStroke: `4px ${BONE}`, letterSpacing: -4, opacity: lerp(t, B(1.5), B(2)) }}>
                  <MaskWords t={t} at={B(1.5)} text="DOWN" step={0.06} />
                </div>
                <div style={{ position: 'absolute', left: 0, right: 0, top: 260, textAlign: 'center', fontFamily: F.space, fontSize: 36, letterSpacing: 14, color: BONE, opacity: lerp(t, B(2.5), B(3.2)) }}>RULE 02 / 05</div>
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[B(0.5), 'impact', 0.4], [B(1.5), 'whoosh-soft', 0.25], [B(2.5), 'tick', 0.25]],
    },
  ],
};

export const S16TypeMask: React.FC = () => <Film film={film} bg={PLATE} />;
export default film;
