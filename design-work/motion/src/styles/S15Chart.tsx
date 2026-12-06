/* S15 · B-ROLL · Data story: chart with tracking camera + callouts (finance / explainer style)
 * An editorial chart on paper. The line draws itself while the camera tracks its head (the chart is
 * wider than the frame), a live value tag rides the head, and annotations fire as the head passes
 * each event: a circle draws around the moment, a leader line draws to a note card. On the drop the
 * camera pulls back to the whole chart, the area fills, and the big stat lands.
 * 120 BPM. Beats: 0-4 title + axes · 4-20 draw (callouts at months 3, 6, 9) · 20 pull back (drop) + stat · 26 end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { getLength, getPointAtLength } from '@remotion/paths';
import { Cam, Count, Draw, FilmDef, Film, Layer, MaskWords, Rise, lerp, mix, EIO, EXPO } from '../kit';
import { F } from '../fonts';

const PAPER = '#f4f1ea', INK = '#151515', GREEN = '#0e9f6e', RED = '#d63b2f', GRID = '#dcd6ca', MUTED = '#77716a';
const VALS = [1.2, 1.4, 1.5, 1.3, 1.6, 1.5, 3.2, 5.8, 9.4, 41, 38, 52];
const X = (i: number) => 140 + i * 170;
const Y = (v: number) => 1500 - (v / 55) * 820;
const PTS = VALS.map((v, i) => [X(i), Y(v)] as [number, number]);
const smooth = (p: [number, number][]) => {
  let d = `M ${p[0][0]} ${p[0][1]}`;
  for (let i = 0; i < p.length - 1; i++) {
    const p0 = p[Math.max(0, i - 1)], p1 = p[i], p2 = p[i + 1], p3 = p[Math.min(p.length - 1, i + 2)];
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += ` C ${c1[0]} ${c1[1]}, ${c2[0]} ${c2[1]}, ${p2[0]} ${p2[1]}`;
  }
  return d;
};
const LINE = smooth(PTS);
const LEN = getLength(LINE);
const CALLOUTS = [
  { i: 3, title: 'Posted daily for 90 days', note: 'followers: flat', color: MUTED, dy: -330 },
  { i: 6, title: 'Rewrote every hook', note: 'first 0.5 s only', color: GREEN, dy: -420 },
  { i: 9, title: 'One video: 4.1M views', note: '+31.6k in a week', color: RED, dy: -180 },
];

const film: FilmDef = {
  id: 's15', bpm: 120, music: 'music/s15.wav', grain: 0.18, vignette: 0.2,
  shots: [
    {
      from: 0, to: 28, name: 'chart',
      render: ({ t, B }) => {
        const draw = lerp(t, B(4), B(19.5), 0, 1, (x) => x);
        const head = getPointAtLength(LINE, Math.max(0.1, draw * LEN)) ?? { x: PTS[0][0], y: PTS[0][1] };
        const pull = lerp(t, B(19.6), B(21), 0, 1, EIO);
        const s = mix(1.25, 0.5, pull);
        const fx = mix(Math.max(450, head.x), 1075, pull), fy = mix(Math.min(1250, head.y + 120), 1180, pull);
        const val = ((1500 - head.y) / 820) * 55;
        const fill = lerp(t, B(20), B(21.5), 0, 1, EXPO);
        return (
          <AbsoluteFill style={{ background: PAPER }}>
            <Cam t={t} drift={0.35}>
              <Layer>
                <svg width={1080} height={1920} style={{ position: 'absolute', overflow: 'visible' }}>
                  <defs>
                    <linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={GREEN} stopOpacity={0.35} /><stop offset="1" stopColor={GREEN} stopOpacity={0} /></linearGradient>
                  </defs>
                  <g transform={`translate(${540 - fx * s} ${960 - fy * s}) scale(${s})`}>
                    {[0, 10, 20, 30, 40, 50].map((v, k) => (
                      <g key={v} opacity={lerp(t, 0.3 + k * 0.08, 0.9 + k * 0.08)}>
                        <line x1={100} x2={2060} y1={Y(v)} y2={Y(v)} stroke={GRID} strokeWidth={2} />
                        <text x={100} y={Y(v) - 14} fontFamily={F.mono} fontSize={30} fill={MUTED}>{v}k</text>
                      </g>
                    ))}
                    {VALS.map((_, i) => <text key={i} x={X(i)} y={1560} textAnchor="middle" fontFamily={F.mono} fontSize={28} fill={MUTED} opacity={lerp(t, 0.6 + i * 0.04, 1.2 + i * 0.04)}>M{i + 1}</text>)}
                    <path d={`${LINE} L ${X(11)} 1500 L ${X(0)} 1500 Z`} fill="url(#area)" opacity={fill} />
                    <Draw d={LINE} p={draw} stroke={INK} width={7} />
                    {CALLOUTS.map((c) => {
                      const at = B(4) + (B(15.5) * (X(c.i) - X(0))) / (X(11) - X(0));
                      const [px, py] = PTS[c.i];
                      const ring = lerp(t, at, at + 0.5, 0, 1, EXPO);
                      const lead = lerp(t, at + 0.2, at + 0.7, 0, 1, EXPO);
                      if (t < at) return null;
                      return (
                        <g key={c.i}>
                          <Draw d={`M ${px + 46} ${py} A 46 46 0 1 1 ${px + 45.9} ${py - 4}`} p={ring} stroke={c.color} width={5} />
                          <Draw d={`M ${px} ${py - 50} L ${px} ${py + c.dy + 80}`} p={lead} stroke={c.color} width={3} />
                        </g>
                      );
                    })}
                    {/* the head: dot + pulse */}
                    {draw > 0 && draw < 1 ? (
                      <g>
                        <circle cx={head.x} cy={head.y} r={14} fill={INK} />
                        <circle cx={head.x} cy={head.y} r={14 + ((t * 2) % 1) * 30} fill="none" stroke={INK} strokeWidth={3} opacity={1 - ((t * 2) % 1)} />
                      </g>
                    ) : null}
                  </g>
                </svg>
                {/* screen-space callout cards and value tag follow the chart transform */}
                <AbsoluteFill style={{ transform: `translate(${540 - fx * s}px, ${960 - fy * s}px) scale(${s})`, transformOrigin: '0 0' }}>
                  {CALLOUTS.map((c) => {
                    const at = B(4) + (B(15.5) * (X(c.i) - X(0))) / (X(11) - X(0));
                    const [px, py] = PTS[c.i];
                    return (
                      <div key={c.i} style={{ position: 'absolute', left: px - 20, top: py + c.dy - 40, fontFamily: F.plex }}>
                        <Rise t={t} at={at + 0.5} y={20} spring="snap">
                          <div style={{ background: '#fff', borderTop: `8px solid ${c.color}`, padding: '20px 26px', boxShadow: '0 14px 40px rgba(0,0,0,0.12)', whiteSpace: 'nowrap' }}>
                            <div style={{ fontWeight: 700, fontSize: 36, color: INK }}>{c.title}</div>
                            <div style={{ fontFamily: F.mono, fontSize: 28, color: c.color, marginTop: 4 }}>{c.note}</div>
                          </div>
                        </Rise>
                      </div>
                    );
                  })}
                  {draw > 0.01 && draw < 1 ? (
                    <div style={{ position: 'absolute', left: head.x + 30, top: head.y - 30, fontFamily: F.mono, fontWeight: 700, fontSize: 34, color: '#fff', background: INK, padding: '6px 14px', borderRadius: 6 }}>{val.toFixed(1)}k</div>
                  ) : null}
                </AbsoluteFill>
              </Layer>
              <Layer depth={0.2}>
                <div style={{ position: 'absolute', left: -60, right: -60, top: -60, height: 520, background: `linear-gradient(180deg, ${PAPER} 78%, rgba(244,241,234,0))` }} />
                <div style={{ position: 'absolute', left: 80, top: 190, fontFamily: F.plex }}>
                  <div style={{ fontFamily: F.mono, fontSize: 30, color: MUTED, letterSpacing: 3 }}><MaskWords t={t} at={0.2} text="FOLLOWERS · 12 MONTHS" by="word" /></div>
                  <div style={{ fontWeight: 700, fontSize: 78, lineHeight: 1.05, color: INK, marginTop: 14, letterSpacing: -2 }}>
                    {t < B(20) ? (<><MaskWords t={t} at={B(1)} text="What actually" by="word" /><br /><MaskWords t={t} at={B(1.6)} text="moved the line?" by="word" /></>) : (<><MaskWords t={t} at={B(20.4)} text="Not consistency." by="word" /><br /><span style={{ color: GREEN }}><MaskWords t={t} at={B(21)} text="Better hooks." by="word" /></span></>)}
                  </div>
                </div>
                {t >= B(21.5) ? (
                  <div style={{ position: 'absolute', left: 80, top: 1560, fontFamily: F.plex }}>
                    <Rise t={t} at={B(21.5)} y={30} spring="snap">
                      <div style={{ fontWeight: 700, fontSize: 170, color: GREEN, letterSpacing: -6, lineHeight: 1 }}>+<Count t={t} at={B(21.5)} dur={1} to={4233} fmt={(n) => Math.round(n).toLocaleString('en-US')} />%</div>
                      <div style={{ fontFamily: F.mono, fontSize: 30, color: MUTED }}>month 1 → month 12</div>
                    </Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[0.2, 'tick', 0.3], [B(1), 'swish', 0.25], [B(4), 'whoosh-soft', 0.2], ...CALLOUTS.map((c) => [B(4) + (B(15.5) * (X(c.i) - X(0))) / (X(11) - X(0)) + 0.5, 'pop', 0.35] as [number, 'pop', number]), [B(19.6), 'whoosh', 0.3], [B(20), 'impact', 0.4], [B(21.5), 'riser', 0.2], [B(22.5), 'ding', 0.3]],
      mb: true,
    },
  ],
};

export const S15Chart: React.FC = () => <Film film={film} bg={PAPER} />;
export default film;
