/* S26 · ORGANIC BEAT-MORPH · Ferrofluid (a field that pulls the shape)
 * Not a catalogue of shapes: the morph is a physical response. A chrome magnet snaps to a new place on
 * every beat; the black fluid lags behind it (soft spring), stretches into a teardrop toward it
 * (r(θ) grows by cos²(θ - φ) toward the magnet) and grows sharp spikes on the magnet-facing side, each a
 * cone max(0, 1 - |Δθ|/w)^2.2. The spikes jab out on every kick and relax between kicks; the closer the
 * magnet, the more and the taller. Gloss comes from a radial gradient + a moving specular streak, and a
 * squashed, blurred copy is the reflection on the table. On the drop the power cuts (spikes collapse, the
 * blob slumps, silence for a beat), then everything turns on: a full sea-urchin of spikes on every beat.
 * 110 BPM. Beats: 0-16 magnet hops every beat · 16 power off (slump) · 17 power on (urchin, drop) · 24 end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Flash, Layer, MaskWords, Rise, lerp, mix } from '../kit';
import { F } from '../fonts';
import { BOUNCE, SNAPPY, SOFT, closedPath, morphNum, polar, sp, throb, wave } from './organic';

const PAPER = '#e9e4da', INK = '#0b0b0c', ORANGE = '#ff5b14', MUTED = '#8a8276';
const N = 300, CX = 540, CY = 1060, R0 = 180, TABLE = CY + R0;
const TAU = Math.PI * 2;
// magnet stops, one per beat (0..16): angle around the blob and distance from centre
const STOPS: [number, number][] = [[-90, 620], [-50, 540], [-130, 540], [-90, 470], [0, 540], [-180, 540], [-90, 440], [-20, 520], [-160, 520], [-70, 460], [-110, 460], [-90, 420], [-30, 470], [-150, 470], [-90, 450], [-90, 420], [-90, 720]];
const ON = 17, END = 24;

const film: FilmDef = {
  id: 's26', bpm: 110, music: 'music/s26.wav', grain: 0.16, vignette: 0.35,
  shots: [
    {
      from: 0, to: 26, name: 'ferro',
      render: ({ t, B }) => {
        const EV = STOPS.map((_, i) => B(i));
        const mAng = morphNum(t, EV, (k) => STOPS[k][0], SNAPPY);
        const mDist = morphNum(t, EV, (k) => STOPS[k][1], SNAPPY);
        const ma = (mAng * Math.PI) / 180;
        const mx = CX + Math.cos(ma) * mDist, my = CY + Math.sin(ma) * mDist;
        // fluid lags: its pull angle follows with a softer spring, 70 ms late
        const fAng = (morphNum(t, EV, (k) => STOPS[k][0], SOFT, 0.07) * Math.PI) / 180;
        const fDist = morphNum(t, EV, (k) => STOPS[k][1], SOFT, 0.07);
        const off = t >= B(16) && t < B(ON);
        const power = t < B(16) ? 1 : t < B(ON) ? 1 - lerp(t, B(16), B(16.35), 0, 1) : sp(t - B(ON), BOUNCE);
        const near = Math.max(0, Math.min(1, (700 - fDist) / 280)); // 0 far .. 1 close
        const kick = t >= B(ON) ? throb(t, B, ON, END, 0.3) : throb(t, B, 0, 16, 0.3);
        const urchin = t >= B(ON) ? sp(t - B(ON), BOUNCE) : 0;
        // spike layout
        const count = t < B(ON) ? Math.round(3 + near * 8) : 26;
        const spread = mix(0.9, 1.25, near);
        const spikes: { a: number; h: number; w: number }[] = [];
        for (let j = 0; j < count; j++) {
          if (urchin > 0) spikes.push({ a: (j / count) * TAU + t * 0.25, h: (130 + 40 * wave(j * 1.7, 3)) * urchin, w: 0.19 });
          else {
            const u = count === 1 ? 0 : j / (count - 1) - 0.5;
            const fall = Math.cos(u * Math.PI) ** 1.5;
            spikes.push({ a: fAng + u * spread * 2, h: Math.min(50 + 120 * near, fDist - 70 - R0 * (1 + 0.28 * near)) * fall * (0.85 + 0.15 * wave(j * 2.3 + t, 1)), w: mix(0.2, 0.13, near) });
          }
        }
        const slump = off ? lerp(t, B(16), B(16.5), 0, 1) : t >= B(ON) ? 1 - sp(t - B(ON), SNAPPY) : 0;
        const jab = 0.62 + 0.38 * kick;
        const r: number[] = [];
        for (let i = 0; i < N; i++) {
          const th = (i / N) * TAU;
          const toward = Math.max(0, Math.cos(th - fAng)) ** 2;
          let v = R0 * (1 + 0.28 * near * toward * power) * (1 + 0.025 * wave(th * 3 + t * 2, 2));
          for (const s of spikes) {
            let d = Math.abs(((th - s.a + Math.PI) % TAU + TAU) % TAU - Math.PI);
            const c = Math.max(0, 1 - d / s.w) ** 2.2;
            v += s.h * c * power * jab;
          }
          r.push(v);
        }
        // slump: squash toward the table
        const sx = 1 + 0.35 * slump, sy = 1 - 0.38 * slump;
        const body = polar(r, 0, 0).map(([x, y]) => [CX + x * sx, CY + y * sy + R0 * 0.38 * slump] as [number, number]);
        const d = closedPath(body);
        const spec = 0.5 + 0.5 * Math.sin(t * 1.3);
        return (
          <AbsoluteFill style={{ background: `linear-gradient(180deg, ${PAPER} 0%, #ddd6c9 100%)` }}>
            <Cam t={t} drift={0.45} shake={t >= B(ON) && t < B(ON) + 0.3 ? 18 * (1 - (t - B(ON)) / 0.3) : 0}>
              <Layer>
                {/* table line */}
                <div style={{ position: 'absolute', left: 0, right: 0, top: TABLE, height: 2, background: 'rgba(0,0,0,0.12)' }} />
                <svg width={1080} height={1920} style={{ position: 'absolute', overflow: 'visible' }}>
                  <defs>
                    <radialGradient id="ferro" cx="0.38" cy="0.32" r="0.75">
                      <stop offset="0" stopColor="#4a4a50" />
                      <stop offset="0.35" stopColor="#141416" />
                      <stop offset="1" stopColor={INK} />
                    </radialGradient>
                    <linearGradient id="chrome" x1="0" y1="0" x2="1" y2="1">
                      <stop offset="0" stopColor="#f6f6f6" /><stop offset="0.45" stopColor="#9a9a9a" /><stop offset="0.55" stopColor="#d8d8d8" /><stop offset="1" stopColor="#5a5a5a" />
                    </linearGradient>
                    <filter id="refl"><feGaussianBlur stdDeviation={12} /></filter>
                    <filter id="soft"><feGaussianBlur stdDeviation={18} /></filter>
                  </defs>
                  {/* contact shadow + reflection */}
                  <ellipse cx={CX} cy={TABLE} rx={R0 * 1.3 * sx} ry={26} fill="#000" opacity={0.22} filter="url(#soft)" />
                  <g transform={`translate(0 ${2 * TABLE}) scale(1 -1)`} opacity={0.14} filter="url(#refl)"><path d={d} fill={INK} /></g>
                  {/* field lines from the magnet */}
                  {!off ? [0, 1, 2, 3, 4].map((k) => {
                    const a1 = ma + Math.PI + (k - 2) * 0.32;
                    const ex = CX + Math.cos(a1) * R0 * 0.9, ey = CY + Math.sin(a1) * R0 * 0.9;
                    const bend = (k - 2) * 120;
                    const nx = -Math.sin(ma), ny = Math.cos(ma);
                    return <path key={k} d={`M ${mx} ${my} Q ${(mx + ex) / 2 + nx * bend} ${(my + ey) / 2 + ny * bend} ${ex} ${ey}`} fill="none" stroke={ORANGE} strokeWidth={2.5} strokeDasharray="10 14" strokeDashoffset={-t * 90} opacity={(0.25 + 0.5 * kick) * power} />;
                  }) : null}
                  <path d={d} fill="url(#ferro)" />
                  {/* specular streak */}
                  <ellipse cx={CX - R0 * 0.35 * sx + spec * 30} cy={CY - R0 * 0.42 * sy + R0 * 0.38 * slump} rx={R0 * 0.32} ry={R0 * 0.11} fill="#fff" opacity={0.22} transform={`rotate(-28 ${CX - R0 * 0.35} ${CY - R0 * 0.42})`} filter="url(#refl)" />
                  {/* the magnet */}
                  <g transform={`translate(${mx} ${my}) rotate(${mAng + 90})`} opacity={off ? 0.35 : 1}>
                    <rect x={-70} y={-36} width={140} height={72} rx={12} fill="url(#chrome)" stroke="#444" strokeWidth={2} />
                    <rect x={-70} y={-36} width={140} height={24} rx={10} fill={ORANGE} opacity={off ? 0.3 : 0.95} />
                  </g>
                </svg>
              </Layer>
              <Layer depth={0.25}>
                <div style={{ position: 'absolute', left: 80, top: 170, fontFamily: F.space, fontWeight: 700, fontSize: 88, lineHeight: 1, color: INK, letterSpacing: -3 }}>
                  {t < B(16) ? (
                    <><MaskWords t={t} at={0.2} text="Attraction" by="word" /><br /><span style={{ color: ORANGE }}><MaskWords t={t} at={B(2)} text="is timing." by="word" step={0.08} /></span></>
                  ) : t < B(ON) ? (
                    <span style={{ color: MUTED }}><MaskWords t={t} at={B(16.1)} text="power off." by="word" /></span>
                  ) : (
                    <MaskWords t={t} at={B(ON)} text="Full charge." by="word" step={0.08} />
                  )}
                </div>
                <div style={{ position: 'absolute', left: 80, right: 80, top: 1650, display: 'flex', justifyContent: 'space-between', fontFamily: F.mono, fontSize: 28, color: MUTED, letterSpacing: 3 }}>
                  <span>FIELD {(power * (urchin > 0 ? 1 : 0.3 + 0.7 * near) * 100).toFixed(0).padStart(3, '0')}%</span>
                  <span>SPIKES {String(off ? 0 : count).padStart(2, '0')}</span>
                </div>
                {t >= B(END - 1.5) ? (
                  <div style={{ position: 'absolute', left: 0, right: 0, top: 1460, textAlign: 'center', fontFamily: F.space, fontWeight: 700, fontSize: 76, color: INK, letterSpacing: -2 }}>
                    <Rise t={t} at={B(END - 1.5)} y={30} spring="bouncy">stay magnetic.</Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
            <Flash t={t} at={B(ON)} color={ORANGE} dur={0.22} peak={0.35} />
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        ...Array.from({ length: 16 }, (_, i) => [B(i), i ? 'squish' : 'zap', 0.3] as [number, 'squish', number]),
        ...Array.from({ length: 16 }, (_, i) => [B(i), 'click', 0.12] as [number, 'click', number]),
        [B(13), 'riser', 0.2], [B(16), 'tape-stop', 0.35], [B(ON), 'boom', 0.45], [B(ON), 'zap', 0.3],
        ...Array.from({ length: END - ON - 1 }, (_, i) => [B(ON + 1 + i), 'squish', 0.25] as [number, 'squish', number]),
      ],
    },
  ],
};

export const S26Ferrofluid: React.FC = () => <Film film={film} bg={PAPER} />;
export default film;
