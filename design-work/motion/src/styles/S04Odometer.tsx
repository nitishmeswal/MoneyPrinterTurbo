/* S04 · HOOK · Odometer counter (big number)
 * A number rolls from 0 to 1,204,883 like a mechanical odometer: each digit is a strip of 0-9 that scrolls,
 * the low digits spin fast and smear with vertical motion blur sized to their speed, the high digits tick
 * over slowly, leading zeros stay hidden until reached. A thin growth line climbs behind it. The count
 * eases into the drop where the number slams (scale + shake), the label underlines, and the "how" list
 * stacks in on the beat.
 * 124 BPM. Beats: 0-4 label + setup (ticks) · 4-12 count (build + riser) · 12 slam (drop) · 14/15/16 list · 24 end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, Draw, FilmDef, Film, Flash, Layer, Rise, lerp, mix, shakeAt, spr, EXPO, BACK } from '../kit';
import { F } from '../fonts';

const BG = '#121110', BONE = '#efe9dd', ORANGE = '#ff5b1f', DIM = '#6e675c';
const VALUE = 1204883;
const DIGITS = 7;
const DH = 160; // digit height

const count = (t: number, a: number, b: number) => {
  const p = Math.max(0, Math.min(1, (t - a) / (b - a)));
  // slow start, rushes, then a long braking into the hit (ease-in-out quint biased to the end)
  const e = p < 0.5 ? 16 * p ** 5 : 1 - Math.pow(-2 * p + 2, 5) / 2;
  return VALUE * e;
};

const Column: React.FC<{ v: number; vPrev: number; place: number }> = ({ v, vPrev, place }) => {
  const p = 10 ** place;
  // a real odometer: the digit sits still until everything below it rolls over (…9→0), then carries
  const below = place === 0 ? 0 : (v % p) / p; // 0..1 progress of the lower digits
  const pos = (Math.floor(v / p) % 10) + Math.max(0, below * 10 - 9);
  const speed = Math.abs(v - vPrev) / p; // digits per frame
  const blur = Math.min(26, speed * 9);
  const shown = v >= p || place === 0;
  return (
    <div style={{ width: DH * 0.6, height: DH, overflow: 'hidden', position: 'relative', opacity: shown ? 1 : 0.0 }}>
      <div style={{ position: 'absolute', left: 0, top: -pos * DH, filter: blur > 0.5 ? `blur(0px) url(#vb${Math.round(blur)})` : undefined }}>
        {[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0].map((d, i) => (
          <div key={i} style={{ height: DH, lineHeight: `${DH}px`, textAlign: 'center' }}>{d}</div>
        ))}
      </div>
    </div>
  );
};

const film: FilmDef = {
  id: 's04', bpm: 124, music: 'music/s04.wav', grain: 0.2, vignette: 0.35,
  shots: [
    {
      from: 0, to: 26, name: 'counter',
      render: ({ t, B }) => {
        const a = B(4), b = B(12);
        const v = Math.round(count(t, a, b));
        const vp = Math.round(count(t - 1 / 30, a, b));
        const land = spr(t, b, 'slam');
        const chart = lerp(t, a, b, 0, 1, (x) => x * x);
        const digits = String(VALUE).length;
        return (
          <AbsoluteFill style={{ background: BG }}>
            <svg width={0} height={0} style={{ position: 'absolute' }}>
              {Array.from({ length: 27 }, (_, i) => <filter key={i} id={`vb${i}`} x="-10%" y="-50%" width="120%" height="200%"><feGaussianBlur stdDeviation={`0 ${i}`} /></filter>)}
            </svg>
            <Cam t={t} keys={[{ t: 0, s: 1.0 }, { t: b - 0.05, s: 1.12, ease: (x) => x * x }, { t: b + 0.4, s: 1.0, ease: EXPO }, { t: B(24), s: 1.04 }]} shake={shakeAt(t, [b], 30, 0.4)}>
              <Layer depth={0.5}>
                <svg width={1080} height={1920} style={{ position: 'absolute', opacity: 0.9 }}>
                  {[0, 1, 2, 3, 4, 5].map((i) => <line key={i} x1={0} x2={1080} y1={500 + i * 220} y2={500 + i * 220} stroke="#2a2724" strokeWidth={2} />)}
                  <Draw d="M -20 1880 C 220 1875, 380 1860, 520 1820 S 760 1720, 860 1590 S 1000 1420, 1100 1330" p={chart} stroke={ORANGE} width={6} />
                </svg>
              </Layer>
              <Layer>
                <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
                  <Rise t={t} at={0.2} y={20}>
                    <div style={{ fontFamily: F.space, fontWeight: 500, fontSize: 40, letterSpacing: 10, color: DIM, marginBottom: 30 }}>ONE EDIT. TOTAL VIEWS</div>
                  </Rise>
                  <div style={{ display: 'flex', fontFamily: F.space, fontWeight: 700, fontSize: DH * 0.92, color: BONE, transform: `scale(${mix(1.18, 1, land)})`, letterSpacing: -6 }}>
                    {Array.from({ length: digits }, (_, i) => {
                      const place = digits - 1 - i;
                      const comma = place > 0 && place % 3 === 0;
                      return (
                        <React.Fragment key={i}>
                          <Column v={v} vPrev={vp} place={place} />
                          {comma ? <div style={{ height: DH, lineHeight: `${DH}px`, width: DH * 0.26, color: ORANGE, opacity: v >= 10 ** place ? 1 : 0 }}>,</div> : null}
                        </React.Fragment>
                      );
                    })}
                  </div>
                  <div style={{ height: 10, width: 760 * lerp(t, b + 0.1, b + 0.6, 0, 1, EXPO), background: ORANGE, marginTop: 24 }} />
                  <div style={{ marginTop: 90, display: 'flex', flexDirection: 'column', gap: 26, width: 820 }}>
                    {['Hook in the first 0.5 s', 'A new shot every 1.2 s', 'The ending loops the start'].map((l, i) => (
                      <Rise key={l} t={t} at={B(14 + i)} x={-80} y={0} spring="snap">
                        <div style={{ display: 'flex', gap: 28, alignItems: 'baseline', fontFamily: F.space, fontSize: 50, color: BONE }}>
                          <span style={{ color: ORANGE, fontWeight: 700, width: 70 }}>0{i + 1}</span>
                          <span>{l}</span>
                        </div>
                      </Rise>
                    ))}
                  </div>
                </AbsoluteFill>
              </Layer>
            </Cam>
            <Flash t={t} at={b} dur={0.18} color={ORANGE} peak={0.5} />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        [0.2, 'whoosh-soft', 0.25],
        ...Array.from({ length: 22 }, (_, i) => [B(4) + B(8) * (0.5 + 0.5 * Math.sin((i / 21 - 0.5) * Math.PI)), 'tick', 0.18] as [number, 'tick', number]),
        [B(12), 'boom', 0.5], [B(14), 'snap', 0.35], [B(15), 'snap', 0.35], [B(16), 'snap', 0.35],
      ],
      mb: true,
    },
  ],
};

export const S04Odometer: React.FC = () => <Film film={film} bg={BG} />;
export default film;
