/* S14 · B-ROLL · Animated map route (travel / documentary)
 * A stylised printed map (flat land and sea, hatched coast, paper grain). A dashed route draws itself
 * between cities while a plane rides the path tangent; the camera tracks the plane, tilted and zoomed
 * in, and each city gets a pin drop (spring + ripple) and a typeset label card. A km counter and a day
 * stamp update live. At the end the camera pulls back to reveal the whole journey in one frame.
 * Path maths via @remotion/paths (getPointAtLength / getTangentAtLength), so motion is exact.
 * 110 BPM. Beats: 0-4 open on Lisbon · 4-11 fly to Marrakech · 12-19 fly to Cairo · 20-26 pull back.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { getLength, getPointAtLength, getTangentAtLength } from '@remotion/paths';
import { Cam, Count, FilmDef, Film, Layer, Rise, lerp, mix, spr, EIO, EXPO, INOUT } from '../kit';
import { F } from '../fonts';

const SEA = '#a9cfc8', LAND = '#eadfc6', COAST = '#6f8f86', INK = '#2a2622', RED = '#d2452b';
const CITIES = [
  { name: 'Lisbon', x: 330, y: 560, day: 1, at: 1 },
  { name: 'Marrakech', x: 560, y: 1260, day: 4, at: 11 },
  { name: 'Cairo', x: 1880, y: 1090, day: 9, at: 19 },
];
const LEG1 = `M 330 560 C 120 760, 300 1100, 560 1260`;
const LEG2 = `M 560 1260 C 900 1500, 1500 1350, 1880 1090`;
const L1 = getLength(LEG1), L2 = getLength(LEG2);
const EUROPE = 'M -1400 -1400 L 3600 -1400 L 3600 820 L 2600 820 L 2600 820 C 2300 800, 2100 880, 1900 820 C 1700 760, 1500 820, 1350 700 C 1250 620, 1150 760, 1050 720 C 900 660, 800 700, 700 640 C 640 760, 560 760, 520 700 C 470 640, 380 700, 300 640 C 260 600, 300 520, 260 440 C 220 360, 160 300, -400 300 Z';
const AFRICA = 'M -1400 3900 L 3600 3900 L 3600 1000 L 2600 1000 C 2400 1020, 2200 960, 2000 1010 C 1900 1040, 1820 1000, 1700 1030 C 1500 1080, 1300 990, 1100 960 C 900 930, 760 860, 600 840 C 520 830, 440 860, 380 940 C 320 1020, 260 1140, 200 1300 C 150 1440, 60 1600, -400 1700 Z';

const posAt = (t: number, B: (n: number) => number) => {
  const p1 = lerp(t, B(4), B(11), 0, 1, INOUT);
  const p2 = lerp(t, B(12), B(19), 0, 1, INOUT);
  const [d, L, p] = t < B(12) ? [LEG1, L1, p1] : [LEG2, L2, p2];
  const pt = getPointAtLength(d, p * L) ?? { x: 0, y: 0 };
  const tg = getTangentAtLength(d, Math.max(1, p * L)) ?? { x: 1, y: 0 };
  return { x: pt.x, y: pt.y, a: Math.atan2(tg.y, tg.x), p };
};

const film: FilmDef = {
  id: 's14', bpm: 110, music: 'music/s14.wav', grain: 0.28, vignette: 0.35,
  shots: [
    {
      from: 0, to: 28, name: 'map',
      render: ({ t, B }) => {
        const P = posAt(t, B);
        const pull = lerp(t, B(19.5), B(22.5), 0, 1, EIO);
        const s = mix(1.15, 0.44, pull);
        const fx = mix(P.x, 1100, pull), fy = mix(P.y, 950, pull);
        const tilt = mix(18, 0, pull);
        const d1 = lerp(t, B(4), B(11), 0, 1, INOUT), d2 = lerp(t, B(12), B(19), 0, 1, INOUT);
        const km = d1 * 1080 + d2 * 2790;
        const curDay = t < B(11) ? 1 : t < B(19) ? 4 : 9;
        const flying = (t > B(4) && t < B(11)) || (t > B(12) && t < B(19));
        return (
          <AbsoluteFill style={{ background: SEA }}>
            <Cam t={t} drift={0.4} perspective={1800}>
              <Layer>
                <AbsoluteFill style={{ transform: `rotateX(${tilt}deg)`, transformOrigin: '50% 60%' }}>
                  <svg width={1080} height={1920} style={{ position: 'absolute', overflow: 'visible' }}>
                    <defs>
                      <pattern id="hatch" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><line x1="0" y1="0" x2="0" y2="14" stroke={COAST} strokeWidth="1.2" opacity="0.35" /></pattern>
                    </defs>
                    <g transform={`translate(${540 - fx * s} ${900 - fy * s}) scale(${s})`}>
                      {Array.from({ length: 30 }, (_, i) => <path key={i} d={`M -400 ${i * 110 - 300} q 60 -14 120 0 t 120 0 t 120 0`} stroke="#fff" strokeOpacity={0.18} fill="none" strokeWidth={3} transform={`translate(${(i % 4) * 600 + ((t * 10) % 120)} 0)`} />)}
                      {[EUROPE, AFRICA].map((d, i) => (
                        <g key={i}>
                          <path d={d} fill="url(#hatch)" stroke={COAST} strokeWidth={30} strokeOpacity={0.18} />
                          <path d={d} fill={LAND} stroke={COAST} strokeWidth={4} />
                        </g>
                      ))}
                      <text x={900} y={420} fontFamily={F.frauncesI} fontSize={64} fill={COAST} opacity={0.7}>Iberia</text>
                      <text x={980} y={980} fontFamily={F.frauncesI} fontSize={58} fill="#fff" opacity={0.8} letterSpacing={18}>MEDITERRANEAN</text>
                      <text x={900} y={1760} fontFamily={F.frauncesI} fontSize={64} fill={COAST} opacity={0.7}>Sahara</text>
                      {/* route: full path faint, drawn part solid-dashed */}
                      {[[LEG1, d1, L1], [LEG2, d2, L2]].map(([d, p, L], i) => (
                        <g key={i}>
                          <path d={d as string} fill="none" stroke={INK} strokeOpacity={0.12} strokeWidth={5} strokeDasharray="4 16" strokeLinecap="round" />
                          <path d={d as string} fill="none" stroke={RED} strokeWidth={7} strokeDasharray={`18 14`} strokeLinecap="round" style={{ clipPath: undefined }} mask={`url(#m${i})`} />
                          <mask id={`m${i}`}><path d={d as string} fill="none" stroke="#fff" strokeWidth={20} strokeDasharray={`${(p as number) * (L as number)} 99999`} /></mask>
                        </g>
                      ))}
                      {CITIES.map((c, i) => {
                        const pin = spr(t, B(c.at), 'bouncy');
                        const rip = lerp(t, B(c.at), B(c.at) + 0.8, 0, 1, EXPO);
                        if (t < B(c.at)) return <circle key={i} cx={c.x} cy={c.y} r={10} fill={INK} opacity={0.4} />;
                        return (
                          <g key={i}>
                            <circle cx={c.x} cy={c.y} r={20 + rip * 90} fill="none" stroke={RED} strokeWidth={4} opacity={1 - rip} />
                            <ellipse cx={c.x} cy={c.y + 4} rx={22} ry={8} fill={INK} opacity={0.25} />
                            <g transform={`translate(${c.x} ${c.y - (1 - Math.min(1, pin)) * 160}) scale(${0.6 + 0.4 * pin})`}>
                              <path d="M 0 0 C -8 -24, -36 -40, -36 -68 A 36 36 0 1 1 36 -68 C 36 -40, 8 -24, 0 0 Z" fill={RED} stroke="#fff" strokeWidth={4} />
                              <circle cx={0} cy={-70} r={13} fill="#fff" />
                            </g>
                          </g>
                        );
                      })}
                      {flying || (t > B(3) && t < B(20)) ? (
                        <g transform={`translate(${P.x} ${P.y}) rotate(${(P.a * 180) / Math.PI}) scale(${1 + 0.25 * Math.sin(Math.PI * (P.p ?? 0))})`}>
                          <ellipse cx={-14} cy={30} rx={40} ry={12} fill={INK} opacity={0.18} />
                          <path d="M 44 0 L 8 -8 L -10 -44 L -22 -44 L -12 -8 L -36 -6 L -46 -22 L -54 -22 L -48 0 L -54 22 L -46 22 L -36 6 L -12 8 L -22 44 L -10 44 L 8 8 Z" fill={INK} />
                        </g>
                      ) : null}
                    </g>
                  </svg>
                </AbsoluteFill>
              </Layer>
              <Layer depth={0}>
                {/* HUD: day stamp + odometer */}
                <div style={{ position: 'absolute', left: 70, top: 180, display: 'flex', gap: 20, alignItems: 'center', fontFamily: F.space }}>
                  <div style={{ background: INK, color: '#f6efe1', padding: '14px 26px', borderRadius: 8, fontWeight: 700, fontSize: 36, letterSpacing: 2 }}>DAY {curDay}</div>
                  <div style={{ background: 'rgba(246,239,225,0.92)', color: INK, padding: '14px 26px', borderRadius: 8, fontWeight: 500, fontSize: 36 }}><Count t={t} at={0} dur={0.01} from={km} to={km} fmt={(n) => `${Math.round(n).toLocaleString('en-US')} km`} /></div>
                </div>
                {CITIES.map((c, i) => (
                  <div key={i} style={{ position: 'absolute', left: 70, bottom: 200, fontFamily: F.fraunces }}>
                    <Rise t={t} at={B(c.at) + 0.15} out={i === 0 ? B(5) : i === 1 ? B(14) : undefined} y={40}>
                      <div style={{ background: '#f6efe1', padding: '30px 40px', borderRadius: 6, boxShadow: '0 20px 50px rgba(0,0,0,0.2)', borderLeft: `10px solid ${RED}` }}>
                        <div style={{ fontFamily: F.space, fontSize: 28, letterSpacing: 4, color: RED, fontWeight: 700 }}>STOP 0{i + 1} · DAY {c.day}</div>
                        <div style={{ fontSize: 104, fontWeight: 900, color: INK, lineHeight: 1, marginTop: 6 }}>{c.name}</div>
                      </div>
                    </Rise>
                  </div>
                ))}
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[B(1), 'pop', 0.4], [B(1.1), 'thud', 0.3], [B(4), 'whoosh', 0.35], [B(11), 'pop', 0.4], [B(11.1), 'stamp', 0.35], [B(12), 'whoosh', 0.35], [B(19), 'pop', 0.4], [B(19.1), 'stamp', 0.35], [B(19.5), 'whoosh-soft', 0.3]],
      mb: true,
    },
  ],
};

export const S14MapRoute: React.FC = () => <Film film={film} bg={SEA} />;
export default film;
