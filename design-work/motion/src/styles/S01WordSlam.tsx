/* S01 · HOOK · Kinetic word slam
 * One word per beat, slammed in from 160% scale with a stiff spring, the frame inverting black/white on
 * every word, a 2-frame white flash and a decaying camera shake on each hit. The one word that matters is
 * acid yellow. After the four slams the rhythm opens (half-time), a line types in, and the payoff lands on
 * the drop (beat 16) as a stacked headline.
 * 120 BPM. Beats: 0,1,2,3 slams · 4-8 the "same" tag · 8 hit + subline · 16 drop payoff · 23 end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, Center, FilmDef, Film, Flash, Layer, MaskWords, Rise, Typed, lerp, mix, shakeAt, spr, EXPO } from '../kit';
import { F } from '../fonts';

const INK = '#0b0b0b', BONE = '#f2efe8', ACID = '#e4ff3a';
const WORDS = ['STOP', 'MAKING', 'BORING', 'EDITS.'];

const Slam: React.FC<{ t: number; word: string; i: number }> = ({ t, word, i }) => {
  const dark = i % 2 === 0;
  const p = spr(t, 0, 'slam');
  const s = mix(1.6, 1, p);
  const acid = word === 'BORING';
  return (
    <AbsoluteFill style={{ background: dark ? INK : BONE }}>
      <Cam t={t} drift={0} shake={shakeAt(t, [0], 34, 0.3)}>
        <Layer>
          <Center>
            <div style={{ fontFamily: F.anton, fontSize: Math.min(500, 900 / (0.5 * word.length)), lineHeight: 0.9, letterSpacing: -4, color: acid ? ACID : dark ? BONE : INK, transform: `scale(${s}) rotate(${(1 - p) * (i % 2 ? 4 : -4)}deg)`, filter: p < 0.6 ? `blur(${(1 - p) * 10}px)` : undefined, background: acid ? INK : undefined, padding: acid ? '10px 34px 0' : 0 }}>{word}</div>
          </Center>
        </Layer>
      </Cam>
      <Flash t={t} at={0} dur={0.09} color={dark ? '#fff' : '#000'} peak={0.85} />
    </AbsoluteFill>
  );
};

const film: FilmDef = {
  id: 's01', bpm: 120, music: 'music/s01.wav', grain: 0.22, vignette: 0.18,
  shots: [
    ...WORDS.map((w, i) => ({ from: i, to: i + 1, name: w, render: ({ t }: { t: number }) => <Slam t={t} word={w} i={i} />, sfx: () => [[0, i === 3 ? 'boom' : 'impact', i === 3 ? 0.55 : 0.4]] as any })),
    {
      from: 4, to: 8, name: 'everyone edits the same',
      render: ({ t, B }) => (
        <AbsoluteFill style={{ background: INK }}>
          <Cam t={t} keys={[{ t: 0, s: 1.12 }, { t: B(4), s: 1 }]} drift={0.6}>
            <Layer>
              <Center style={{ gap: 18 }}>
                {['SAME FONT.', 'SAME CUTS.', 'SAME ZOOM.'].map((l, i) => (
                  <Rise key={l} t={t} at={B(i) * 0.9} y={0} x={i % 2 ? 120 : -120} blur={20} dur={0.45}>
                    <div style={{ fontFamily: F.anton, fontSize: 150, color: i === 2 ? INK : BONE, background: i === 2 ? BONE : undefined, padding: i === 2 ? '6px 24px 0' : 0, letterSpacing: -2 }}>{l}</div>
                  </Rise>
                ))}
              </Center>
            </Layer>
          </Cam>
        </AbsoluteFill>
      ),
      sfx: (B) => [[0, 'whoosh-soft', 0.3], [B(0.9), 'whoosh-soft', 0.3], [B(1.8), 'snap', 0.4]],
    },
    {
      from: 8, to: 16, name: 'subline',
      render: ({ t, B }) => {
        const z = lerp(t, B(6.5), B(8), 1, 1.35, (x) => x * x * x);
        return (
          <AbsoluteFill style={{ background: BONE }}>
            <Cam t={t} keys={[{ t: 0, s: 1 }]} shake={shakeAt(t, [0], 26)} drift={0.5}>
              <Layer>
                <AbsoluteFill style={{ padding: '0 90px', justifyContent: 'center', transform: `scale(${z})` }}>
                  <div style={{ fontFamily: F.mono, fontSize: 40, color: '#6b6b6b', letterSpacing: 2, marginBottom: 30 }}>
                    <Typed t={t} at={0.15} text="// what a $10k editor does instead" cps={34} />
                  </div>
                  <div style={{ fontFamily: F.anton, fontSize: 270, lineHeight: 0.92, color: INK, letterSpacing: -3 }}>
                    <MaskWords t={t} at={B(1.5)} text="CUT ON" />
                    <br />
                    <MaskWords t={t} at={B(2.5)} text="THE BEAT" />
                  </div>
                  <div style={{ marginTop: 40, height: 16, width: 900 * lerp(t, B(3.5), B(6), 0, 1, EXPO), background: ACID, outline: `4px solid ${INK}` }} />
                </AbsoluteFill>
              </Layer>
            </Cam>
            <Flash t={t} at={0} dur={0.12} color="#fff" />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[0.15, 'key', 0.2], [0.5, 'key', 0.2], [0.85, 'key', 0.2], [B(1.5), 'swish', 0.3], [B(2.5), 'swish', 0.3], [B(4), 'riser', 0.35]],
    },
    {
      from: 16, to: 24, name: 'payoff',
      render: ({ t, B }) => (
        <AbsoluteFill style={{ background: ACID }}>
          <Cam t={t} keys={[{ t: 0, s: 1.25 }, { t: 0.5, s: 1, ease: EXPO }, { t: B(7), s: 1.06 }]} shake={shakeAt(t, [0], 40, 0.4)}>
            <Layer>
              <Center>
                {['NOT', 'THE', 'CLOCK.'].map((w, i) => {
                  const p = spr(t, B(i * 0.5), 'slam');
                  return t < B(i * 0.5) ? <div key={w} style={{ height: 300 }} /> : (
                    <div key={w} style={{ fontFamily: F.anton, fontSize: 300, lineHeight: 0.96, color: INK, transform: `translateY(${(1 - p) * -200}px) scale(${mix(1.4, 1, p)})` }}>{w}</div>
                  );
                })}
              </Center>
            </Layer>
          </Cam>
          <Flash t={t} at={0} dur={0.2} color="#fff" />
        </AbsoluteFill>
      ),
      sfx: (B) => [[0, 'boom', 0.55], [B(0.5), 'thud', 0.4], [B(1), 'thud', 0.45]],
    },
  ],
};

export const S01WordSlam: React.FC = () => <Film film={film} bg={INK} />;
export default film;
