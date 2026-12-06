/* S17 · CUT STYLE · Whip-pan chain (in-camera transitions)
 * Every shot hands over to the next with a whip pan: the outgoing shot accelerates out of frame with a
 * strong in-out curve while the incoming one arrives from the opposite side, both smeared with a
 * directional blur that peaks mid-move, plus true sub-frame motion blur in the final render. The
 * direction changes each time (left, up, right, down, then a rotational whip) so the eye never settles.
 * Each shot carries one kinetic word and a location/time stamp. Whip SFX lands mid-transition.
 * 128 BPM. Shots of 4 beats, overlapping by ½ beat (the whip). Hits on 0, 8, 16; riser into the end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Layer, Photo, Shot, ShotDef, TIn, TOut, lerp, mix, spr, EXPO } from '../kit';
import { F } from '../fonts';

const SHOTS: { img: string; word: string; stamp: string; tin: TIn; tout: TOut; acc: string }[] = [
  { img: 'city-rain', word: 'LOST', stamp: 'TOKYO · 02:14', tin: 'cut', tout: 'whip-l', acc: '#ff4d3d' },
  { img: 'desert-road', word: 'GONE', stamp: 'NEVADA · 06:40', tin: 'whip-l', tout: 'whip-u', acc: '#ffb020' },
  { img: 'skater', word: 'FLY', stamp: 'LISBON · 19:58', tin: 'whip-u', tout: 'whip-r', acc: '#ff7a1a' },
  { img: 'tower', word: 'RISE', stamp: 'CHICAGO · 20:31', tin: 'whip-r', tout: 'spin', acc: '#3dc4ff' },
  { img: 'summit', word: 'FOUND', stamp: 'DOLOMITES · 05:52', tin: 'spin', tout: 'cut', acc: '#ffd34d' },
];

const film: FilmDef = {
  id: 's17', bpm: 128, music: 'music/s17.wav', grain: 0.2, vignette: 0.35,
  shots: SHOTS.map((s, i): ShotDef => {
    const from = i * 4 - (i ? 0.5 : 0);
    const to = i === SHOTS.length - 1 ? 26 : i * 4 + 4;
    return {
      from, to, name: s.word, mb: true,
      render: ({ t, B, dur }) => {
        const din = i ? B(0.5) : 0, dout = B(0.5);
        const a = t - din; // time since fully in
        const w = spr(t, din, 'slam');
        return (
          <Shot t={t} dur={dur} tin={s.tin} tout={s.tout} din={din} dout={dout} bg="#000">
            <Cam t={t} drift={0.7}>
              <Layer>
                <Photo name={s.img} t={t} a={0} b={dur} s0={1.12} s1={1.22} filter="contrast(1.08) saturate(1.05)" />
                <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,0.25), rgba(0,0,0,0) 30%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.55))' }} />
              </Layer>
              <Layer depth={1.15}>
                <div style={{ position: 'absolute', left: 70, bottom: 260, color: '#fff' }}>
                  <div style={{ fontFamily: F.mono, fontSize: 32, letterSpacing: 4, opacity: lerp(a, 0.05, 0.3), display: 'flex', alignItems: 'center', gap: 14 }}>
                    <span style={{ width: 16, height: 16, borderRadius: 8, background: s.acc }} />{s.stamp}
                  </div>
                  <div style={{ fontFamily: F.bebas, fontSize: 330, lineHeight: 0.9, letterSpacing: 4, transform: `translateX(${(1 - w) * -80}px) scale(${mix(1.25, 1, w)})`, transformOrigin: '0 100%', opacity: Math.min(1, w * 2), textShadow: '0 12px 50px rgba(0,0,0,0.45)' }}>{s.word}</div>
                </div>
              </Layer>
            </Cam>
            {i === SHOTS.length - 1 ? (
              <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', background: `rgba(0,0,0,${0.7 * lerp(t, B(5.5), B(6.5))})` }}>
                <div style={{ fontFamily: F.bebas, fontSize: 120, letterSpacing: 30, color: '#fff', opacity: lerp(t, B(6), B(7), 0, 1, EXPO), marginRight: -30 }}>KEEP MOVING</div>
              </AbsoluteFill>
            ) : null}
          </Shot>
        );
      },
      sfx: (B) => [[i ? B(0.15) : 0, i ? 'whip' : 'impact', i ? 0.5 : 0.4], [B(i ? 0.5 : 0.05), 'thud', 0.25], ...(i === SHOTS.length - 1 ? [[B(6), 'boom', 0.4] as [number, 'boom', number]] : [])],
    };
  }),
};

export const S17WhipPan: React.FC = () => <Film film={film} bg="#000" />;
export default film;
