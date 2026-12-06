/* S12 · B-ROLL · Documentary stills: Ken Burns + film finish + lower thirds
 * How a documentary editor makes still photos feel like footage:
 *  - every still moves (slow push or lateral drift, linear, never eased: real dolly speed is constant)
 *  - a film grade (lifted blacks, warm highlights, slightly desaturated), grain, gate weave (sub-pixel
 *    jitter), vignette
 *  - transitions dip through black with a warm light leak burning across the frame
 *  - a chapter card with letter-spacing that slowly expands, subtitles in a serif, a lower-third name
 *    strap (line draws, name slides out of a mask), and a closing title card
 * 84 BPM. Beats: 0-2 chapter · 2-8 the sea + line · 8-14 portrait + strap · 14-19 fog + line · 19-24 title card.
 */
import React from 'react';
import { AbsoluteFill, random, useCurrentFrame } from 'remotion';
import { FilmDef, Film, MaskWords, Photo, lerp, mix, EXPO, INOUT } from '../kit';
import { F } from '../fonts';

const CREAM = '#f1e7d3';
const GRADE = 'contrast(1.06) saturate(0.82) sepia(0.14) brightness(0.96)';

const Weave: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  const x = (random(`wx${Math.floor(f / 2)}`) - 0.5) * 2.2;
  const y = (random(`wy${Math.floor(f / 2)}`) - 0.5) * 2.2;
  return <AbsoluteFill style={{ transform: `translate(${x}px, ${y}px)` }}>{children}</AbsoluteFill>;
};

/** A warm light leak: two soft blobs that burn across the frame (screen blend). */
const Leak: React.FC<{ t: number; at: number; dur?: number }> = ({ t, at, dur = 1.6 }) => {
  const p = lerp(t, at - dur / 2, at + dur / 2, 0, 1, INOUT);
  if (p <= 0 || p >= 1) return null;
  const o = Math.sin(Math.PI * p);
  return (
    <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: o * 0.9, pointerEvents: 'none' }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 55% 40% at ${mix(-20, 120, p)}% ${mix(30, 60, p)}%, rgba(255,140,40,0.95), rgba(255,60,20,0.35) 45%, transparent 70%)` }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 30% 60% at ${mix(110, 10, p)}% 75%, rgba(255,210,120,0.7), transparent 70%)` }} />
    </AbsoluteFill>
  );
};

/** Dip to black around time `at` (half `d` each side). */
const dip = (t: number, at: number, d = 0.5) => 1 - Math.max(0, 1 - Math.abs(t - at) / d);

const Sub: React.FC<{ t: number; a: number; b: number; text: string }> = ({ t, a, b, text }) => {
  const o = lerp(t, a, a + 0.4) * (1 - lerp(t, b - 0.4, b));
  return o > 0 ? <div style={{ position: 'absolute', left: 90, right: 90, bottom: 330, textAlign: 'center', fontFamily: F.frauncesI, fontSize: 54, lineHeight: 1.3, color: CREAM, opacity: o, textShadow: '0 2px 18px rgba(0,0,0,0.6)' }}>{text}</div> : null;
};

const film: FilmDef = {
  id: 's12', bpm: 84, music: 'music/s12.wav', grain: 0.5, vignette: 0.6,
  shots: [
    {
      from: 0, to: 24, name: 'documentary',
      render: ({ t, B }) => {
        const scene = t < B(2) ? 0 : t < B(8) ? 1 : t < B(14) ? 2 : t < B(19) ? 3 : 4;
        const black = Math.min(dip(t, B(2)), dip(t, B(8), 0.35), dip(t, B(14), 0.35), dip(t, B(19)));
        const strap = lerp(t, B(9.5), B(10.3), 0, 1, EXPO) * (1 - lerp(t, B(13), B(13.5), 0, 1));
        return (
          <AbsoluteFill style={{ background: '#000' }}>
            <Weave>
              {scene === 1 ? <Photo name="wave" t={t} a={B(1.5)} b={B(8.5)} s0={1.25} s1={1.1} y0={-40} y1={30} filter={GRADE} /> : null}
              {scene === 2 ? <Photo name="fisherman" t={t} a={B(7.5)} b={B(14.5)} s0={1.08} s1={1.24} origin="50% 32%" filter={GRADE} /> : null}
              {scene === 3 ? <Photo name="forest-fog" t={t} a={B(13.5)} b={B(19.5)} s0={1.15} s1={1.15} x0={50} x1={-50} filter={GRADE} /> : null}
              {scene === 4 ? <Photo name="fisherman" t={t} a={B(18.5)} b={B(24)} s0={1.3} s1={1.12} origin="50% 32%" filter={`${GRADE} brightness(0.55) blur(2px)`} /> : null}
            </Weave>
            <AbsoluteFill style={{ background: '#000', opacity: 1 - black }} />
            {scene === 0 ? (
              <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', color: CREAM, fontFamily: F.fraunces }}>
                <div style={{ fontSize: 34, letterSpacing: mix(10, 22, lerp(t, 0, B(2), 0, 1, (x) => x)), opacity: lerp(t, 0.1, 0.6) * (1 - lerp(t, B(1.6), B(2))) }}>CHAPTER ONE</div>
                <div style={{ fontFamily: F.frauncesI, fontSize: 92, marginTop: 20, opacity: lerp(t, 0.3, 0.9) * (1 - lerp(t, B(1.6), B(2))) }}>The Sea</div>
              </AbsoluteFill>
            ) : null}
            <Sub t={t} a={B(3)} b={B(7.7)} text="“My father fished these waters for forty years.”" />
            <Sub t={t} a={B(15)} b={B(18.7)} text="“Now the boats leave before the fog lifts.”" />
            {strap > 0 ? (
              <div style={{ position: 'absolute', left: 80, bottom: 300, color: CREAM }}>
                <div style={{ height: 4, width: 420 * strap, background: '#e6a64d', marginBottom: 18 }} />
                <div style={{ overflow: 'hidden' }}><div style={{ fontFamily: F.fraunces, fontWeight: 600, fontSize: 66, transform: `translateY(${(1 - strap) * 100}%)` }}>Kenji Mori</div></div>
                <div style={{ overflow: 'hidden' }}><div style={{ fontFamily: F.space, fontSize: 32, letterSpacing: 4, opacity: 0.85, transform: `translateY(${(1 - Math.min(strap, lerp(t, B(9.8), B(10.6), 0, 1, EXPO))) * 100}%)` }}>FISHERMAN, 71 · HOKKAIDO</div></div>
              </div>
            ) : null}
            {scene === 4 ? (
              <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', color: CREAM, textAlign: 'center' }}>
                <div style={{ fontFamily: F.space, fontSize: 30, letterSpacing: 14, opacity: lerp(t, B(19.6), B(20.4)) }}>A FILM ABOUT WAITING</div>
                <div style={{ fontFamily: F.fraunces, fontWeight: 900, fontSize: 150, lineHeight: 0.95, marginTop: 30, letterSpacing: -2 }}>
                  <MaskWords t={t} at={B(20)} text="The Last" by="word" step={0.2} dur={1} /><br />
                  <MaskWords t={t} at={B(20.4)} text="Catch" by="word" dur={1} />
                </div>
              </AbsoluteFill>
            ) : null}
            <Leak t={t} at={B(2)} />
            <Leak t={t} at={B(14)} dur={1.2} />
            <Leak t={t} at={B(19)} />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[0.1, 'shimmer', 0.2], [B(2), 'whoosh-soft', 0.2], [B(8), 'shutter', 0.25], [B(9.5), 'slide', 0.15], [B(14), 'whoosh-soft', 0.2], [B(19), 'reverse', 0.25], [B(20), 'impact', 0.3]],
    },
  ],
};

export const S12Documentary: React.FC = () => <Film film={film} bg="#000" />;
export default film;
