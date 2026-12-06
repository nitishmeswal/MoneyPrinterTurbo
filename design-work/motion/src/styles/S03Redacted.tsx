/* S03 · HOOK · Redacted reveal (curiosity gap)
 * A dossier page. The question types in, the answer is hidden behind a black redaction bar, a red
 * CLASSIFIED stamp slams on (scale 2.4 → 1, rotate, ink bleed), and a ticking 3-2-1 holds the viewer.
 * On the hit the bar peels off right-to-left while a highlighter sweeps in behind the revealed answer,
 * and the camera snaps in. Then a small diagram draws to explain the answer: payoff + proof.
 * 100 BPM. Beats: 0 type · 4 bar · 6 stamp · 9-13 countdown (ticks) · 14 hit/reveal · 16 diagram · 21 end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, Draw, FilmDef, Film, Layer, Rise, Typed, lerp, mix, shakeAt, spr, EXPO, EIO, BACK } from '../kit';
import { F } from '../fonts';

const PAPER = '#ece8de', INK = '#1a1a1a', RED = '#c8261c', HI = '#ffe14d', MUTE = '#8a857a';

const film: FilmDef = {
  id: 's03', bpm: 100, music: 'music/s03.wav', grain: 0.3, vignette: 0.25,
  shots: [
    {
      from: 0, to: 22, name: 'dossier',
      render: ({ t, B }) => {
        const reveal = B(14);
        const peel = lerp(t, reveal, reveal + 0.45, 0, 1, EIO);
        const hl = lerp(t, reveal + 0.15, reveal + 0.75, 0, 1, EXPO);
        const stamp = spr(t, B(6), 'slam');
        const stampOut = lerp(t, reveal - 0.1, reveal + 0.2, 0, 1);
        const n = t >= B(9) && t < reveal ? 3 - Math.floor((t - B(9)) / B(1.5)) : null;
        return (
          <AbsoluteFill style={{ background: PAPER }}>
            <Cam t={t} keys={[{ t: 0, s: 1 }, { t: B(13.6), s: 1.1, y: -60 }, { t: reveal + 0.35, s: 1.22, y: -40, ease: EXPO }, { t: B(16), s: 1.0, y: 0 }]} shake={shakeAt(t, [B(6), reveal], 18)}>
              <Layer>
                <AbsoluteFill style={{ padding: '200px 90px', fontFamily: F.mono, color: INK }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 30, letterSpacing: 3, color: MUTE }}>
                    <Rise t={t} at={0} y={10}>FILE Nº 07 / EDITING</Rise>
                    <Rise t={t} at={0.1} y={10}>EYES ONLY</Rise>
                  </div>
                  <div style={{ height: 3, background: INK, width: `${100 * lerp(t, 0.1, 0.9, 0, 1, EXPO)}%`, marginTop: 20 }} />
                  <div style={{ fontSize: 62, lineHeight: 1.3, marginTop: 120, fontWeight: 500 }}>
                    <Typed t={t} at={0.4} cps={30} text="The one setting every pro editor changes before they cut a single frame:" caret={t < B(4)} />
                  </div>
                  <div style={{ position: 'relative', marginTop: 90, height: 230 }}>
                    {/* the answer, under the bar */}
                    <div style={{ position: 'absolute', left: -10, top: 20, height: 190, width: 900 * hl, background: HI, transform: 'skewX(-6deg)' }} />
                    <div style={{ position: 'absolute', left: 0, top: 0, whiteSpace: 'nowrap', opacity: t > B(4) + 0.45 ? 1 : 0, fontFamily: F.tight, fontWeight: 900, fontSize: 142, lineHeight: '230px', letterSpacing: -4, transform: `scale(${mix(0.94, 1, lerp(t, reveal, reveal + 0.6, 0, 1, BACK))})`, transformOrigin: '0 50%' }}>Shutter angle.</div>
                    {/* the redaction bar: grows in, then peels right-to-left */}
                    {t >= B(4) && peel < 1 ? (
                      <div style={{ position: 'absolute', left: -14, top: 26, height: 180, width: 940 * lerp(t, B(4), B(4) + 0.5, 0, 1, EIO), background: INK, transformOrigin: '0 50%', transform: `scaleX(${1 - peel})`, boxShadow: '0 2px 0 rgba(0,0,0,0.3)' }} />
                    ) : null}
                    {t >= B(6) && stampOut < 1 ? (
                      <div style={{ position: 'absolute', left: 300, top: -30, padding: '8px 26px', border: `8px solid ${RED}`, color: RED, fontFamily: F.tight, fontWeight: 900, fontSize: 92, letterSpacing: 6, transform: `rotate(-9deg) scale(${mix(2.4, 1, stamp)})`, opacity: Math.min(1, stamp * 3) * (1 - stampOut) * 0.92, mixBlendMode: 'multiply', filter: 'url(#rough)' }}>CLASSIFIED</div>
                    ) : null}
                  </div>
                  <div style={{ marginTop: 60, height: 120, fontSize: 44, color: MUTE }}>
                    {n !== null && n > 0 ? (
                      <span>declassifying in <span style={{ color: RED, fontWeight: 700, fontSize: 64, display: 'inline-block', transform: `scale(${mix(1.6, 1, spr(t, B(9) + (3 - n) * B(1.5), 'snap'))})` }}>{n}</span></span>
                    ) : null}
                    {t >= reveal + 0.5 ? (
                      <Rise t={t} at={reveal + 0.5} y={20}>
                        <span style={{ color: INK }}>180° = the motion blur your eye expects.</span>
                      </Rise>
                    ) : null}
                  </div>
                  {/* the proof: a shutter diagram drawing itself */}
                  {t >= B(16) ? (
                    <div style={{ display: 'flex', gap: 60, alignItems: 'center', marginTop: 30 }}>
                      <svg width={300} height={300} viewBox="-150 -150 300 300">
                        <Draw d="M 0 -120 A 120 120 0 1 1 0 120 A 120 120 0 1 1 0 -120" p={lerp(t, B(16), B(17.5), 0, 1, EXPO)} stroke={INK} width={5} />
                        <path d={`M 0 0 L 0 -120 A 120 120 0 0 1 ${120 * Math.sin(Math.PI * lerp(t, B(16.5), B(18), 0, 1, EXPO))} ${-120 * Math.cos(Math.PI * lerp(t, B(16.5), B(18), 0, 1, EXPO))} Z`} fill={HI} stroke={INK} strokeWidth={4} />
                      </svg>
                      <div style={{ fontSize: 40, lineHeight: 1.5 }}>
                        <Rise t={t} at={B(17)} y={16}><div>shutter = 1 / (2 × fps)</div></Rise>
                        <Rise t={t} at={B(17.6)} y={16}><div style={{ color: RED, fontWeight: 700 }}>30 fps → 1/60 s</div></Rise>
                      </div>
                    </div>
                  ) : null}
                </AbsoluteFill>
              </Layer>
            </Cam>
            <svg width={0} height={0} style={{ position: 'absolute' }}>
              <filter id="rough"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={3} /><feDisplacementMap in="SourceGraphic" scale={6} /></filter>
            </svg>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        ...Array.from({ length: 26 }, (_, i) => [0.4 + i * 0.09, 'key', 0.12] as [number, 'key', number]),
        [B(4), 'slide', 0.35], [B(6), 'stamp', 0.6], [B(9), 'tick', 0.5], [B(10.5), 'tick', 0.5], [B(12), 'tick', 0.5],
        [B(14), 'impact', 0.5], [B(14) + 0.15, 'scribble', 0.4], [B(16), 'scribble', 0.3], [B(17), 'pop-soft', 0.3],
      ],
    },
  ],
};

export const S03Redacted: React.FC = () => <Film film={film} bg={PAPER} />;
export default film;
