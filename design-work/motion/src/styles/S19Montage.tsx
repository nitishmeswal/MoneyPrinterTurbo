/* S19 · CUT STYLE · Beat montage: accelerating cut rate + punches + flash frames + speed ramp
 * The cut rate follows the music: 4 beats per shot in the intro, 1 beat in the build, ½ beat on the drop.
 * Every cut lands ON the beat with a zoom punch (1.18 → 1.0 in 150 ms, expo). On the drop: white flash
 * frames every other cut, an RGB split that decays after each downbeat, horizontal glitch slices on some
 * cuts, and camera shake. Then one speed-ramped hero shot (fast push → slow-motion float → fast push
 * out) carries the second hit, and the title stamps letter-by-letter on ¼ beats.
 * 140 BPM. Beats: 0-8 intro (2 shots) · 8-16 build (8 shots) · 16-24 drop (16 shots) · 24-28.5 ramp · 28.5-36 title.
 */
import React from 'react';
import { AbsoluteFill, random } from 'remotion';
import { Cam, FilmDef, Film, Flash, Layer, Photo, RGBSplit, keys, lerp, mix, shakeAt, EXPO, INX, OUTQ } from '../kit';
import { F } from '../fonts';

const INTRO = ['coffee-pour', 'desk'];
const BUILD = ['runner', 'athlete', 'piano', 'market', 'city-rain', 'tower', 'wave', 'skater'];
const DROP = ['athlete', 'desert-road', 'runner', 'eye', 'tower', 'skater', 'city-rain', 'coffee-pour', 'wave', 'market', 'piano', 'forest-fog', 'vinyl', 'runner', 'athlete', 'desert-road'];
type Clip = { img: string; a: number; b: number; zone: 0 | 1 | 2 };
const CLIPS: Clip[] = [
  ...INTRO.map((img, i): Clip => ({ img, a: i * 4, b: i * 4 + 4, zone: 0 })),
  ...BUILD.map((img, i): Clip => ({ img, a: 8 + i, b: 9 + i, zone: 1 })),
  ...DROP.map((img, i): Clip => ({ img, a: 16 + i * 0.5, b: 16.5 + i * 0.5, zone: 2 })),
];
const WORD = 'MOMENTUM.';

const film: FilmDef = {
  id: 's19', bpm: 140, music: 'music/s19.wav', grain: 0.25, vignette: 0.4,
  shots: [
    {
      from: 0, to: 28.5, name: 'montage', mb: true,
      render: ({ t, B }) => {
        const beat = t / B(1);
        const c = CLIPS.find((k) => beat >= k.a && beat < k.b);
        const ramp = beat >= 24;
        let body: React.ReactNode = null;
        let split = 0;
        let slices = 0;
        if (c && !ramp) {
          const lt = t - B(c.a);
          const punch = c.zone === 0 ? mix(1.06, 1.16, lt / B(4)) : 1 + 0.18 * (1 - lerp(lt, 0, 0.15, 0, 1, EXPO));
          const idx = CLIPS.indexOf(c);
          if (c.zone === 2) {
            split = 22 * Math.max(0, 1 - (beat % 2) / 0.5);
            slices = random(`g${idx}`) > 0.6 && lt < 0.1 ? 1 : 0;
          }
          body = (
            <AbsoluteFill style={{ transform: `scale(${punch}) rotate(${c.zone === 2 ? (random(`r${idx}`) - 0.5) * 3 : 0}deg)` }}>
              <Photo name={c.img} t={lt} a={0} b={B(c.b - c.a)} s0={1.1} s1={1.18} x0={(random(`x${idx}`) - 0.5) * 60} filter={c.zone === 2 ? 'contrast(1.2) saturate(1.15)' : 'contrast(1.05)'} />
            </AbsoluteFill>
          );
        } else if (ramp) {
          // speed ramp: fast push, slow-motion float, fast push out (keys on scale), blur only on the fast parts
          const s = keys(beat, [[24, 1.0], [24.6, 1.4, OUTQ], [27.6, 1.48, (x) => x], [28.5, 2.6, INX]]);
          const fast = beat < 24.6 ? 1 - (beat - 24) / 0.6 : beat > 27.6 ? (beat - 27.6) / 0.9 : 0;
          body = (
            <AbsoluteFill style={{ transform: `scale(${s})`, filter: fast > 0.05 ? `blur(${fast * 8}px)` : undefined }}>
              <Photo name="summit" t={0} a={0} b={1} s0={1.05} s1={1.05} />
            </AbsoluteFill>
          );
        }
        const stampBeats = [8, 16, 24];
        const shakeHits = CLIPS.filter((k) => k.zone === 2 && k.a % 1 === 0).map((k) => B(k.a));
        return (
          <AbsoluteFill style={{ background: '#000' }}>
            <Cam t={t} drift={0.3} shake={shakeAt(t, [...shakeHits, ...stampBeats.map(B)], 16, 0.22)}>
              <Layer>
                <RGBSplit amount={split}>{body}</RGBSplit>
                {slices ? [0, 1, 2, 3].map((k) => (
                  <AbsoluteFill key={k} style={{ clipPath: `inset(${300 + k * 380}px 0 ${1920 - 300 - k * 380 - 70}px 0)`, transform: `translateX(${(random(`s${k}${Math.floor(beat * 2)}`) - 0.5) * 160}px)` }}>{body}</AbsoluteFill>
                )) : null}
              </Layer>
              <Layer depth={0}>
                {beat < 16 ? (
                  <div style={{ position: 'absolute', left: 70, top: 220, fontFamily: F.mono, fontSize: 40, color: '#fff', letterSpacing: 6, textShadow: '0 2px 12px rgba(0,0,0,0.6)' }}>
                    DAY {beat < 8 ? 1 + Math.floor(beat / 4) : 3 + Math.floor(beat - 8)}
                  </div>
                ) : null}
                {beat >= 16 && beat < 24 ? (
                  <div style={{ position: 'absolute', left: 0, right: 0, top: 820, textAlign: 'center', fontFamily: F.anton, fontSize: 200, color: '#fff', mixBlendMode: 'difference' }}>
                    {['EVERY', 'SINGLE', 'DAY'][Math.floor((beat - 16) / 1) % 3]}
                  </div>
                ) : null}
              </Layer>
            </Cam>
            {CLIPS.filter((k) => k.zone === 2).map((k, i) => (i % 2 === 0 ? <Flash key={i} t={t} at={B(k.a)} dur={0.07} peak={0.9} /> : null))}
            <Flash t={t} at={B(16)} dur={0.25} />
            <Flash t={t} at={B(24)} dur={0.3} />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        [0, 'whoosh-soft', 0.25], [B(4), 'shutter', 0.3],
        ...BUILD.map((_, i) => [B(8 + i), 'snap', 0.2] as [number, 'snap', number]),
        ...DROP.map((_, i) => [B(16 + i * 0.5), i % 2 ? 'click' : 'snap', 0.2] as [number, 'snap', number]),
        [B(16), 'boom', 0.45], [B(20), 'glitch', 0.3], [B(23), 'glitch', 0.3], [B(24), 'impact', 0.45], [B(24.6), 'tape-stop', 0.3], [B(27.6), 'reverse', 0.3],
      ],
    },
    {
      from: 28.5, to: 36, name: 'title',
      render: ({ t, B }) => (
        <AbsoluteFill style={{ background: '#0b0b0b', alignItems: 'center', justifyContent: 'center' }}>
          <Cam t={t} drift={0.4} shake={shakeAt(t, [...WORD].map((_, i) => B(0.5 + i * 0.25)), 10, 0.15)}>
            <Layer>
              <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
                <div style={{ display: 'flex', fontFamily: F.anton, fontSize: 196, color: '#f4f0e8', letterSpacing: -2 }}>
                  {[...WORD].map((ch, i) => {
                    const at = B(0.5 + i * 0.25);
                    const p = lerp(t, at, at + 0.12, 0, 1, EXPO);
                    return <span key={i} style={{ opacity: t >= at ? 1 : 0, transform: `scale(${mix(1.8, 1, p)})`, display: 'inline-block', color: i === WORD.length - 1 ? '#ff4d3d' : undefined }}>{ch}</span>;
                  })}
                </div>
                <div style={{ fontFamily: F.mono, fontSize: 34, color: '#8b857b', letterSpacing: 8, marginTop: 30, opacity: lerp(t, B(3.5), B(4.2)) }}>IS BUILT ON BORING DAYS</div>
              </AbsoluteFill>
            </Layer>
          </Cam>
        </AbsoluteFill>
      ),
      sfx: (B) => [...[...WORD].map((_, i) => [B(0.5 + i * 0.25), 'stamp', 0.22] as [number, 'stamp', number]), [B(3.5), 'riser', 0.15]],
    },
  ],
};

export const S19Montage: React.FC = () => <Film film={film} bg="#000" />;
export default film;
