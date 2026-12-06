/* S06 · ANIMATION STYLE · Swiss editorial grid
 * International Typographic Style in motion: a visible 6-column grid draws on, every element snaps to it,
 * type is flush-left grotesk at extreme size contrast, lines rise out of masks, and the only colour is one
 * red. Chapters change with a hard black panel that wipes across (clip-path), never a dissolve. Motion is
 * precise: EXPO arrivals, nothing bounces.
 * 116 BPM. Beats: 0-8 "01 Less, but better." · 8-16 "02 Hierarchy" · 16-26 "03 Rhythm" → collapses to a dot.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, H, Layer, MaskWords, W, lerp, mix, EXPO, EIO, INOUT } from '../kit';
import { F } from '../fonts';

const PAPER = '#f1ede4', INK = '#121212', RED = '#e1251b';
const M = 70; // margin
const COL = (W - M * 2) / 6;
const cx = (c: number) => M + c * COL;

const Grid: React.FC<{ t: number; at: number; o?: number }> = ({ t, at, o = 1 }) => (
  <svg width={W} height={H} style={{ position: 'absolute', opacity: o }}>
    {Array.from({ length: 7 }, (_, i) => {
      const p = lerp(t, at + i * 0.05, at + i * 0.05 + 0.9, 0, 1, EXPO);
      return <line key={`v${i}`} x1={cx(i)} x2={cx(i)} y1={0} y2={H * p} stroke={INK} strokeOpacity={0.14} strokeWidth={2} />;
    })}
    {Array.from({ length: 12 }, (_, i) => {
      const p = lerp(t, at + 0.3 + i * 0.03, at + 1.1 + i * 0.03, 0, 1, EXPO);
      return <line key={`h${i}`} x1={0} x2={W * p} y1={160 * i + 80} y2={160 * i + 80} stroke={INK} strokeOpacity={0.08} strokeWidth={2} />;
    })}
  </svg>
);

const Label: React.FC<{ t: number; at: number; n: string; name: string }> = ({ t, at, n, name }) => (
  <div style={{ position: 'absolute', left: cx(0), top: 160, width: W - M * 2, display: 'flex', fontFamily: F.archivo, fontSize: 30, color: INK, letterSpacing: 1 }}>
    <div style={{ width: COL * 2, fontWeight: 800 }}><MaskWords t={t} at={at} text={n} /></div>
    <div style={{ width: COL * 2 }}><MaskWords t={t} at={at + 0.1} text={name} by="word" /></div>
    <div style={{ width: COL * 2, textAlign: 'right' }}><MaskWords t={t} at={at + 0.2} text="Design Notes" by="word" /></div>
  </div>
);

/** A black panel that wipes across left → right, covering then uncovering (the chapter change). */
const Wipe: React.FC<{ t: number; at: number }> = ({ t, at }) => {
  const a = lerp(t, at - 0.35, at, 0, 1, EIO);
  const b = lerp(t, at, at + 0.35, 0, 1, EIO);
  if (a <= 0 || b >= 1) return null;
  return <AbsoluteFill style={{ background: INK, clipPath: `inset(0 ${100 - a * 100}% 0 ${b * 100}%)` }} />;
};

const film: FilmDef = {
  id: 's06', bpm: 116, music: 'music/s06.wav', grain: 0.15,
  shots: [
    {
      from: 0, to: 28, name: 'swiss',
      render: ({ t, B }) => {
        const c1 = t < B(8), c2 = t >= B(8) && t < B(16), c3 = t >= B(16);
        const roll = lerp(t, B(2.5), B(4.5), 0, 1, EXPO);
        return (
          <AbsoluteFill style={{ background: PAPER }}>
            <Cam t={t} drift={0.35}>
              <Layer>
                <Grid t={t} at={0} o={c3 ? 1 - lerp(t, B(24), B(25), 0, 1) : 1} />
                {c1 ? (
                  <>
                    <Label t={t} at={0.4} n="01" name="Principle" />
                    <div style={{ position: 'absolute', left: cx(0) - 8, top: 420, fontFamily: F.archivo, fontWeight: 900, fontSize: 250, lineHeight: 0.86, letterSpacing: -12, color: INK }}>
                      <MaskWords t={t} at={B(1)} text="Less," /><br />
                      <MaskWords t={t} at={B(1.5)} text="but" /><br />
                      <MaskWords t={t} at={B(2)} text="better." />
                    </div>
                    <div style={{ position: 'absolute', left: mix(W + 50, cx(3) + COL / 2, roll) - 170, top: 1180, width: 340, height: 340, borderRadius: '50%', background: RED, transform: `rotate(${(1 - roll) * 360}deg)` }} />
                    <div style={{ position: 'absolute', left: cx(0), top: 1300, width: COL * 3 - 30, fontFamily: F.archivo, fontSize: 32, lineHeight: 1.35, color: INK }}>
                      <MaskWords t={t} at={B(4)} text="Remove until it breaks." by="word" step={0.05} /><br />
                      <MaskWords t={t} at={B(4.4)} text="Then add one thing back." by="word" step={0.05} />
                    </div>
                    <div style={{ position: 'absolute', left: cx(0), top: 1700, width: W - 2 * M, height: 4, background: INK, transform: `scaleX(${lerp(t, B(5), B(7), 0, 1, EXPO)})`, transformOrigin: '0 0' }} />
                  </>
                ) : null}
                {c2 ? (
                  <>
                    <Label t={t} at={B(8.2)} n="02" name="Hierarchy" />
                    <div style={{ position: 'absolute', left: cx(0) - 10, top: 380, fontFamily: F.archivo, fontWeight: 900, fontSize: 420, lineHeight: 0.8, letterSpacing: -22, color: INK }}>
                      <MaskWords t={t} at={B(8.6)} text="BIG" step={0.06} />
                    </div>
                    <div style={{ position: 'absolute', left: cx(4), top: 760, fontFamily: F.archivo, fontSize: 30, color: INK }}>
                      <MaskWords t={t} at={B(9.4)} text="small." />
                    </div>
                    {[0, 1, 2, 3, 4, 5].map((i) => {
                      const p = lerp(t, B(10 + i * 0.25), B(10.8 + i * 0.25), 0, 1, EXPO);
                      const h = [520, 360, 260, 180, 120, 80][i];
                      return <div key={i} style={{ position: 'absolute', left: cx(i) + 6, top: 1700 - h * p, width: COL - 12, height: h * p, background: i === 0 ? RED : INK }} />;
                    })}
                    <div style={{ position: 'absolute', left: cx(0), top: 900, width: COL * 4, fontFamily: F.archivo, fontWeight: 600, fontSize: 64, lineHeight: 1.05, color: INK }}>
                      <MaskWords t={t} at={B(11.5)} text="Make one thing" by="word" /><br />
                      <MaskWords t={t} at={B(12)} text="obviously first." by="word" />
                    </div>
                  </>
                ) : null}
                {c3 ? (() => {
                  const collapse = lerp(t, B(23), B(24.5), 0, 1, EIO);
                  return (
                    <>
                      <Label t={t} at={B(16.2)} n="03" name="Rhythm" />
                      {Array.from({ length: 12 }, (_, i) => {
                        const beat = Math.floor((t - B(17)) / B(0.5));
                        const on = (i + beat) % 3 === 0;
                        const p = lerp(t, B(16.6 + i * 0.12), B(17.4 + i * 0.12), 0, 1, EXPO);
                        const w = on ? COL * 0.9 : COL * 0.28;
                        const x = mix(cx((i % 6)) + (COL - w) / 2, W / 2 - 50, collapse);
                        const y = mix(420 + Math.floor(i / 6) * 620, 910, collapse);
                        return <div key={i} style={{ position: 'absolute', left: x, top: y + (1 - p) * 80, width: mix(w, 100, collapse), height: mix(560 * p, 100, collapse), borderRadius: collapse * 50, background: on || collapse > 0.5 ? RED : INK, opacity: p }} />;
                      })}
                      <div style={{ position: 'absolute', left: cx(0), top: 1680, fontFamily: F.archivo, fontWeight: 800, fontSize: 64, color: INK, opacity: 1 - collapse }}>
                        <MaskWords t={t} at={B(19)} text="Repeat. Vary. Repeat." by="word" />
                      </div>
                    </>
                  );
                })() : null}
              </Layer>
            </Cam>
            <Wipe t={t} at={B(8)} />
            <Wipe t={t} at={B(16)} />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        [0, 'slide', 0.25], [B(1), 'snap', 0.3], [B(1.5), 'snap', 0.3], [B(2), 'snap', 0.3], [B(2.5), 'whoosh-soft', 0.25], [B(4.5), 'thud', 0.3],
        [B(7.7), 'whip', 0.35], [B(8.6), 'stamp', 0.4], [B(10), 'tick', 0.2], [B(10.5), 'tick', 0.2], [B(11), 'tick', 0.2],
        [B(15.7), 'whip', 0.35], ...Array.from({ length: 12 }, (_, i) => [B(17 + i * 0.5), 'tick', 0.14] as [number, 'tick', number]), [B(23), 'whoosh-soft', 0.3], [B(24.5), 'pop', 0.35],
      ],
    },
  ],
};

export const S06Swiss: React.FC = () => <Film film={film} bg={PAPER} />;
export default film;
