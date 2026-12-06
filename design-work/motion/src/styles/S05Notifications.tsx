/* S05 · HOOK · Notification stack (native-UI hook)
 * The video opens as a phone lock screen, so it looks like the viewer's own phone. Notifications drop in
 * on the beat with a spring and a haptic shake, the cadence accelerating (2 beats → 1 → ½ → ¼) like a
 * drum roll; older cards compress into an iOS-style stack with a growing "+N" count. On the drop the
 * camera dives into the top card, which expands into the payoff screen (the "here's how" card).
 * Generic app names only: never fake a real brand's notification.
 * 118 BPM. Beats: 0..11.75 notifications (accelerating) · 12 dive + expand (drop) · 14-20 payoff · 24 end.
 */
import React from 'react';
import { AbsoluteFill, Img } from 'remotion';
import { Cam, FilmDef, Film, Layer, Rise, W, lerp, mix, shakeAt, spr, src, EXPO, EIO, Count } from '../kit';
import { F } from '../fonts';

const GREEN = '#22c55e';
const TIMES = [0, 2, 4, 5, 6, 7, 7.5, 8, 8.5, 9, 9.5, 9.75, 10, 10.25, 10.5, 10.75, 11, 11.25, 11.5, 11.75];
const AMOUNTS = [49, 129, 49, 249, 49, 49, 129, 49, 249, 49, 129, 49, 49, 249, 129, 49, 49, 129, 249, 49];

const Card: React.FC<{ amount: number; ago: string; style?: React.CSSProperties }> = ({ amount, ago, style }) => (
  <div style={{ width: 960, borderRadius: 46, padding: '30px 34px', display: 'flex', gap: 26, alignItems: 'center', background: 'rgba(250,250,250,0.78)', backdropFilter: 'blur(28px) saturate(1.6)', boxShadow: '0 10px 40px rgba(0,0,0,0.18)', fontFamily: F.inter, ...style }}>
    <div style={{ width: 92, height: 92, borderRadius: 22, background: GREEN, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff', fontSize: 58, fontWeight: 800 }}>$</div>
    <div style={{ flex: 1 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 32, color: '#111', fontWeight: 600 }}>
        <span>Payouts</span><span style={{ color: '#7a7a7a', fontWeight: 400, fontSize: 28 }}>{ago}</span>
      </div>
      <div style={{ fontSize: 34, color: '#111', marginTop: 4 }}>New sale: <b>${amount}.00</b> · Template pack</div>
    </div>
  </div>
);

const film: FilmDef = {
  id: 's05', bpm: 118, music: 'music/s05.wav', grain: 0.12, vignette: 0.2,
  shots: [
    {
      from: 0, to: 12.6, name: 'lock screen',
      render: ({ t, B }) => {
        const hits = TIMES.map(B);
        const arrived = hits.filter((h) => t >= h).length;
        const dive = lerp(t, B(11.9), B(12.6), 0, 1, EIO);
        return (
          <AbsoluteFill style={{ background: '#000' }}>
            <Cam t={t} drift={0.4} shake={shakeAt(t, hits, 9, 0.18)} keys={[{ t: 0, s: 1 }, { t: B(11.9), s: 1.05 }]}>
              <Layer depth={0.6}>
                <Img src={src('img/city-rain.jpg')} style={{ width: 1080, height: 1920, objectFit: 'cover', filter: `blur(${mix(2, 30, dive)}px) brightness(0.75)`, transform: 'scale(1.08)' }} />
              </Layer>
              <Layer>
                <div style={{ position: 'absolute', top: 150, width: W, textAlign: 'center', color: '#fff', fontFamily: F.inter }}>
                  <div style={{ fontSize: 40, fontWeight: 500, opacity: 0.9 }}>Saturday, 21 November</div>
                  <div style={{ fontSize: 230, fontWeight: 700, letterSpacing: -6, lineHeight: 1.05 }}>9:41</div>
                </div>
                {/* the stack: the newest card on top, older ones tuck behind it */}
                <div style={{ position: 'absolute', top: 560, left: 60, transform: `scale(${mix(1, 1.7, dive)}) translateY(${-dive * 120}px)`, transformOrigin: '480px 0', opacity: 1 - lerp(dive, 0.6, 1, 0, 1) }}>
                  {hits.map((h, i) => {
                    if (t < h) return null;
                    const depth = arrived - 1 - i; // 0 = newest
                    if (depth > 3) return null;
                    const p = spr(t, h, 'snap');
                    const y = depth * 26 + (1 - p) * -240;
                    const s = 1 - depth * 0.05;
                    return (
                      <div key={i} style={{ position: 'absolute', top: 0, left: 0, transform: `translateY(${y}px) scale(${s})`, transformOrigin: '50% 100%', opacity: depth >= 3 ? 0 : Math.min(1, p * 2) * (1 - depth * 0.2), zIndex: 100 - depth }}>
                        <Card amount={AMOUNTS[i]} ago={depth === 0 ? 'now' : `${depth}m ago`} />
                      </div>
                    );
                  })}
                  {arrived > 3 ? (
                    <div style={{ position: 'absolute', top: 250, left: 0, width: 960, textAlign: 'center', fontFamily: F.inter, color: '#fff', fontSize: 34, fontWeight: 600 }}>
                      <span style={{ background: 'rgba(255,255,255,0.22)', padding: '10px 26px', borderRadius: 30 }}>+{arrived - 1} more from Payouts</span>
                    </div>
                  ) : null}
                </div>
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [...TIMES.map((b, i) => [B(b), i < 6 ? 'ding' : 'pop-soft', i < 6 ? 0.3 : 0.25] as [number, 'ding', number]), ...[0, 2, 4].map((b) => [B(b), 'buzz', 0.3] as [number, 'buzz', number]), [B(11.9), 'whoosh', 0.4]],
      mb: true,
    },
    {
      from: 12, to: 24, name: 'payoff',
      render: ({ t, B }) => {
        const open = lerp(t, 0, 0.55, 0, 1, EXPO);
        return (
          <AbsoluteFill style={{ background: '#0c0c0c' }}>
            <Cam t={t} drift={0.6} shake={shakeAt(t, [0], 20)}>
              <Layer>
                <div style={{ position: 'absolute', left: mix(60, 0, open), top: mix(560, 0, open), width: mix(960, 1080, open), height: mix(152, 1920, open), borderRadius: mix(46, 0, open), background: '#f7f7f5', overflow: 'hidden' }}>
                  <div style={{ padding: '260px 90px', fontFamily: F.inter, color: '#111', opacity: lerp(t, 0.3, 0.6) }}>
                    <div style={{ display: 'flex', gap: 22, alignItems: 'center' }}>
                      <div style={{ width: 76, height: 76, borderRadius: 18, background: GREEN, color: '#fff', fontSize: 48, fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>$</div>
                      <span style={{ fontSize: 36, color: '#666', fontWeight: 500 }}>Payouts · overnight</span>
                    </div>
                    <div style={{ fontSize: 210, fontWeight: 800, letterSpacing: -8, marginTop: 50, lineHeight: 1 }}>
                      $<Count t={t} at={0.35} dur={1.4} to={2264} fmt={(n) => Math.round(n).toLocaleString('en-US')} />
                    </div>
                    <Rise t={t} at={B(2)} y={30}><div style={{ fontSize: 54, fontWeight: 600, marginTop: 30, lineHeight: 1.2 }}>20 sales while I slept.</div></Rise>
                    <Rise t={t} at={B(3)} y={30}><div style={{ fontSize: 54, fontWeight: 400, color: '#666', lineHeight: 1.2 }}>Here's the 3-step funnel.</div></Rise>
                    <div style={{ marginTop: 80, display: 'flex', flexDirection: 'column', gap: 22 }}>
                      {['Free template → email', 'Email → $49 pack', '$49 pack → $249 bundle'].map((s, i) => (
                        <Rise key={s} t={t} at={B(5 + i * 1.5)} x={60} y={0} spring="snap">
                          <div style={{ fontSize: 44, padding: '28px 34px', borderRadius: 26, background: i === 2 ? '#111' : '#ebebe7', color: i === 2 ? '#fff' : '#111', fontWeight: 600 }}>{s}</div>
                        </Rise>
                      ))}
                    </div>
                  </div>
                </div>
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[0, 'impact', 0.45], [0.35, 'riser', 0.15], [B(2), 'pop', 0.3], [B(5), 'click', 0.35], [B(6.5), 'click', 0.35], [B(8), 'chime', 0.35]],
    },
  ],
};

export const S05Notifications: React.FC = () => <Film film={film} bg="#000" />;
export default film;
