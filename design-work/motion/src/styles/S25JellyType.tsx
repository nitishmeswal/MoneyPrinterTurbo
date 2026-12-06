/* S25 · ORGANIC BEAT-MORPH · Jelly type (squash & stretch letters, one landing per beat)
 * One letter falls per beat and lands exactly ON the kick: stretched while falling (speed), squashed on
 * contact (scaleY 0.58, scaleX 1/scaleY to keep its volume), then it wobbles as a damped oscillator,
 * sy = 1 + Σ aₖ·ring(t - tₖ), skewing as it settles. Every landing also sends a smaller sympathetic wobble to
 * the letters already standing (falling off with distance), so the word behaves like one body of jelly.
 * The floor line bends under each impact. On beat 20 the whole block crouches (anticipation) and jumps,
 * landing on 21 (the drop); after that every letter re-squashes on every beat in an alternating wave.
 * 118 BPM. Beats: 1-6 SQUASH · 7-13 STRETCH · 14-19 SETTLE (a letter per beat) · 20 crouch + jump · 21 land (drop) · 21-26 bounce.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Layer, MaskWords, Rise, lerp, mix } from '../kit';
import { F } from '../fonts';
import { ring } from './organic';

const CREAM = '#f4eee3', INK = '#161412', PINK = '#ff4f8b';
const WORDS = ['SQUASH', 'STRETCH', 'SETTLE'];
const FLOOR = [700, 1100, 1500];
const FS = 186;
const ADV = 0.74 * FS; // letter advance (Montserrat 900 caps, roughly)
type Lt = { ch: string; w: number; i: number; x: number; land: number };
const LETTERS: Lt[] = [];
let beat = 1;
WORDS.forEach((wd, w) => {
  const x0 = 540 - (wd.length * ADV) / 2 + ADV / 2;
  wd.split('').forEach((ch, i) => LETTERS.push({ ch, w, i, x: x0 + i * ADV, land: beat++ }));
});
const JUMP = 20, DROP = 21, END = 26;

const film: FilmDef = {
  id: 's25', bpm: 118, music: 'music/s25.wav', grain: 0.12, vignette: 0.22,
  shots: [
    {
      from: 0, to: 28, name: 'jelly',
      render: ({ t, B }) => {
        const crouch = lerp(t, B(JUMP - 0.5), B(JUMP), 0, 1);
        const air = t >= B(JUMP) && t < B(DROP) ? (t - B(JUMP)) / (B(DROP) - B(JUMP)) : -1;
        const jumpY = air >= 0 ? -4 * 520 * air * (1 - air) : 0;
        const els = LETTERS.map((l) => {
          const tl = B(l.land);
          if (t < tl - B(0.6)) return null;
          let y = 0, sy = 1, skew = 0;
          if (t < tl) {
            const p = (t - (tl - B(0.6))) / B(0.6);
            y = -(1 - p * p) * 380;
            sy = mix(1, 1.28, p);
          } else {
            // impulses on this letter: its own landing, sympathetic wobbles, the jump landing, post-drop beats
            const imp: [number, number][] = [[tl, 0.42]];
            LETTERS.forEach((o) => {
              if (o === l || o.land <= l.land) return;
              const d = Math.abs(o.w - l.w) * 3 + Math.abs(o.i - l.i);
              if (o.w === l.w || d < 4) imp.push([B(o.land), 0.2 * 0.62 ** d]);
            });
            imp.push([B(DROP), 0.4]);
            for (let b = DROP + 1; b < END; b++) imp.push([B(b) + (l.i + l.w) * 0.03, (b + l.i + l.w) % 2 ? 0.3 : 0.14]);
            let v = 0, sk = 0;
            for (const [at, a] of imp) {
              v -= a * ring(t - at, 2.7, 4.6);
              sk += a * 22 * ring(t - at, 2.1, 4.2, Math.PI / 2) * (l.i % 2 ? 1 : -1);
            }
            sy = 1 + v;
            skew = sk;
            if (crouch > 0 && air < 0 && t < B(DROP)) sy *= 1 - 0.3 * crouch;
            if (air >= 0) { y = jumpY; sy = mix(1.25, 1, Math.abs(air - 0.5) * 2); }
          }
          sy = Math.max(0.45, sy);
          const sx = 1 / Math.sqrt(sy) ** 1.6;
          const hot = t >= tl && t < tl + B(0.5);
          const op = t < tl ? Math.min(1, (t - (tl - B(0.6))) / B(0.25)) : 1;
          return { l, y, sy, sx, skew, hot, op };
        });
        // floor bend under the newest impact on each line
        const floorPath = (w: number) => {
          let dip = 0, dx = 540;
          LETTERS.filter((l) => l.w === w).forEach((l) => {
            const tau = t - B(l.land);
            if (tau >= 0 && tau < 1.2) {
              const d = 26 * Math.exp(-5 * tau) * Math.cos(2 * Math.PI * 2.7 * tau);
              if (Math.abs(d) > Math.abs(dip)) { dip = d; dx = l.x; }
            }
          });
          if (t >= B(DROP) && t < B(DROP) + 1.2) dip = Math.max(dip, 40 * Math.exp(-5 * (t - B(DROP))) * Math.cos(2 * Math.PI * 2.7 * (t - B(DROP))));
          const y = FLOOR[w] + 8;
          return `M 60 ${y} Q ${dx} ${y + dip * 2} 1020 ${y}`;
        };
        const lineOn = (w: number) => lerp(t, B(LETTERS.find((l) => l.w === w)!.land - 1), B(LETTERS.find((l) => l.w === w)!.land - 0.4));
        return (
          <AbsoluteFill style={{ background: CREAM }}>
            <Cam t={t} drift={0.4} shake={t >= B(DROP) && t < B(DROP) + 0.3 ? 14 * (1 - (t - B(DROP)) / 0.3) : 0}>
              <Layer>
                <svg width={1080} height={1920} style={{ position: 'absolute' }}>
                  {[0, 1, 2].map((w) => <path key={w} d={floorPath(w)} fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" opacity={lineOn(w)} />)}
                </svg>
                {els.map((e, i) => e ? (
                  <div key={i} style={{ position: 'absolute', left: e.l.x - ADV / 2 - 20, top: FLOOR[e.l.w] - FS * 0.86, width: ADV + 40, height: FS * 0.86, display: 'flex', justifyContent: 'center', alignItems: 'flex-end', transform: `translateY(${e.y}px) scale(${e.sx}, ${e.sy}) skewX(${e.skew}deg)`, transformOrigin: '50% 100%', opacity: e.op }}>
                    <span style={{ fontFamily: F.mont, fontWeight: 900, fontSize: FS, lineHeight: 0.74, color: e.hot ? PINK : INK }}>{e.l.ch}</span>
                  </div>
                ) : null)}
              </Layer>
              <Layer depth={0.2}>
                <div style={{ position: 'absolute', left: 80, top: 200, fontFamily: F.mont, fontWeight: 800, fontSize: 40, color: INK, letterSpacing: 8 }}>
                  <MaskWords t={t} at={0.2} text="THREE RULES OF" by="word" step={0.07} />
                  <span style={{ color: PINK }}> <MaskWords t={t} at={0.45} text="JELLY" by="word" /></span>
                </div>
                <div style={{ position: 'absolute', left: 80, top: 1640, fontFamily: F.mono, fontSize: 28, color: INK, opacity: 0.6, letterSpacing: 2 }}>
                  {t < B(JUMP) ? `LANDING ${String(Math.min(LETTERS.length, Math.max(0, Math.floor(t / B(1))))).padStart(2, '0')} / ${LETTERS.length} · ONE PER BEAT` : 'ALL TOGETHER · EVERY BEAT'}
                </div>
                {t >= B(END) ? (
                  <div style={{ position: 'absolute', left: 0, right: 0, top: 1740, textAlign: 'center', fontFamily: F.mont, fontWeight: 900, fontSize: 64, color: PINK }}>
                    <Rise t={t} at={B(END)} y={30} spring="bouncy">boing.</Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        ...LETTERS.map((l) => [B(l.land), 'boing', 0.3] as [number, 'boing', number]),
        ...LETTERS.map((l) => [B(l.land - 0.45), 'whoosh-soft', 0.08] as [number, 'whoosh-soft', number]),
        [B(JUMP - 0.5), 'slide', 0.25], [B(JUMP), 'whoosh', 0.3], [B(DROP), 'impact', 0.45], [B(DROP), 'boing', 0.4],
        ...Array.from({ length: END - DROP - 1 }, (_, i) => [B(DROP + 1 + i), 'squish', 0.25] as [number, 'squish', number]),
        [B(END), 'pop', 0.35],
      ],
    },
  ],
};

export const S25JellyType: React.FC = () => <Film film={film} bg={CREAM} />;
export default film;
