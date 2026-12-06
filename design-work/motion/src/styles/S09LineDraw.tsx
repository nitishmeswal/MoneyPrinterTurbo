/* S09 · ANIMATION STYLE · Line-art draw-on infographic (explainer)
 * Ink on kraft paper. Every shape is a stroke that draws itself (stroke-dashoffset), with a "line boil":
 * a displacement filter whose noise re-seeds every 3 frames, so lines shimmer like hand-drawn animation
 * on twos/threes. Handwritten labels write on, arrows draw between nodes, a marker highlight swipes
 * under the key word, and the camera follows the pen down the page. Ends with a blue loop arrow back
 * to the top (the idea, and the edit, loops).
 * 104 BPM. Beats: 0 title · 2/6/10 nodes (eye, hourglass, star) · 14 loop arrow · 16 summary · 24 end.
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { Cam, Draw, FilmDef, Film, Layer, lerp, EXPO, INOUT, Typed } from '../kit';
import { F } from '../fonts';

const KRAFT = '#e9dcc4', INK = '#1e1d1a', BLUE = '#1f4fd8', MARK = '#ffd84a';

/** A hand-drawn circle: slightly oval, starts off-axis and overshoots its start. */
const hcircle = (cx: number, cy: number, r: number, k = 0) => {
  const pts: string[] = [];
  for (let i = 0; i <= 44; i++) {
    const a = -1.9 + k + (i / 40) * Math.PI * 2;
    const rr = r * (1 + 0.04 * Math.sin(a * 3 + k)) + i * 0.25;
    pts.push(`${i ? 'L' : 'M'} ${(cx + Math.cos(a) * rr * 1.04).toFixed(1)} ${(cy + Math.sin(a) * rr * 0.97).toFixed(1)}`);
  }
  return pts.join(' ');
};
const star = (cx: number, cy: number, r: number) =>
  Array.from({ length: 11 }, (_, i) => {
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    const rr = i % 2 ? r * 0.42 : r;
    return `${i ? 'L' : 'M'} ${(cx + Math.cos(a) * rr).toFixed(1)} ${(cy + Math.sin(a) * rr).toFixed(1)}`;
  }).join(' ');

const NODES = [
  { y: 600, label: 'HOOK', note: 'stop the thumb · 0.5 s', at: 2 },
  { y: 1060, label: 'HOLD', note: 'open a loop · new shot every beat', at: 6 },
  { y: 1520, label: 'PAYOFF', note: 'close the loop · reward', at: 10 },
];

const film: FilmDef = {
  id: 's09', bpm: 104, music: 'music/s09.wav', grain: 0.35, vignette: 0.3,
  shots: [
    {
      from: 0, to: 26, name: 'explainer',
      render: ({ t, B }) => {
        const f = useCurrentFrame();
        const seed = Math.floor(f / 3) % 6;
        const camY = [[0, 80], [B(5), 0], [B(9), -260], [B(13), -420], [B(16), -60]] as [number, number][];
        const y = (() => {
          for (let i = 0; i < camY.length - 1; i++) if (t <= camY[i + 1][0]) return camY[i][1] + (camY[i + 1][1] - camY[i][1]) * INOUT(Math.max(0, (t - camY[i][0]) / (camY[i + 1][0] - camY[i][0])));
          return camY[camY.length - 1][1];
        })();
        const zoom = lerp(t, B(15.5), B(17.5), 1, 0.82, INOUT);
        return (
          <AbsoluteFill style={{ background: KRAFT }}>
            <Cam t={t} drift={0.4} keys={[{ t: 0, y: 0 }]}>
              <Layer>
                <AbsoluteFill style={{ transform: `translateY(${y}px) scale(${zoom})`, transformOrigin: '50% 45%' }}>
                  <svg width={1080} height={2200} style={{ position: 'absolute', overflow: 'visible' }}>
                    <filter id="boil"><feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves={2} seed={seed} /><feDisplacementMap in="SourceGraphic" scale={5} /></filter>
                    <g filter="url(#boil)" fill="none">
                      {/* title underline */}
                      <Draw d="M 90 392 C 300 380, 600 405, 820 384" p={lerp(t, B(1), B(2), 0, 1, EXPO)} stroke={INK} width={6} />
                      {NODES.map((n, i) => {
                        const p = (a: number, b: number) => lerp(t, B(n.at + a), B(n.at + b), 0, 1, EXPO);
                        return (
                          <g key={i}>
                            <Draw d={hcircle(260, n.y, 125, i)} p={p(0, 1)} stroke={INK} width={6} />
                            {i === 0 ? (<>
                              <Draw d={`M 175 ${n.y} Q 260 ${n.y - 72} 345 ${n.y} Q 260 ${n.y + 72} 175 ${n.y} Z`} p={p(0.6, 1.6)} stroke={INK} width={6} />
                              <Draw d={hcircle(260, n.y, 28, 2)} p={p(1.2, 2)} stroke={BLUE} width={10} />
                            </>) : null}
                            {i === 1 ? (<>
                              <Draw d={`M 210 ${n.y - 70} L 310 ${n.y - 70} L 210 ${n.y + 70} L 310 ${n.y + 70} Z`} p={p(0.6, 1.8)} stroke={INK} width={6} />
                              <Draw d={`M 240 ${n.y + 52} L 280 ${n.y + 52}`} p={p(1.6, 2.2)} stroke={BLUE} width={12} />
                            </>) : null}
                            {i === 2 ? <Draw d={star(260, n.y + 6, 80)} p={p(0.6, 1.8)} stroke={INK} width={6} /> : null}
                            {/* arrow to next node */}
                            {i < 2 ? (<>
                              <Draw d={`M 262 ${n.y + 140} C 250 ${n.y + 200}, 275 ${n.y + 260}, 262 ${n.y + 318}`} p={p(2.6, 3.6)} stroke={INK} width={5} />
                              <Draw d={`M 238 ${n.y + 292} L 262 ${n.y + 322} L 288 ${n.y + 294}`} p={p(3.4, 3.9)} stroke={INK} width={5} />
                            </>) : null}
                          </g>
                        );
                      })}
                      {/* the loop: from payoff back up to hook */}
                      <Draw d="M 300 1655 C 520 1800, 1010 1740, 1010 1140 S 920 430, 345 468" p={lerp(t, B(14), B(16), 0, 1, INOUT)} stroke={BLUE} width={8} />
                      <Draw d="M 388 440 L 343 468 L 390 494" p={lerp(t, B(15.7), B(16.2), 0, 1, EXPO)} stroke={BLUE} width={8} />
                    </g>
                  </svg>
                  <div style={{ position: 'absolute', left: 90, top: 170, fontFamily: F.caveat, fontWeight: 700, fontSize: 104, color: INK, lineHeight: 1.02 }}>
                    <Typed t={t} at={0.1} cps={20} text={'Anatomy of a\nscroll-stopper'} caret={false} />
                  </div>
                  {NODES.map((n, i) => (
                    <div key={i} style={{ position: 'absolute', left: 430, top: n.y - 80 }}>
                      <div style={{ position: 'relative', fontFamily: F.caveat, fontWeight: 700, fontSize: 104, color: INK, lineHeight: 1 }}>
                        <div style={{ position: 'absolute', left: -10, top: 54, height: 46, width: 330 * lerp(t, B(n.at + 1.6), B(n.at + 2.2), 0, 1, EXPO), background: MARK, transform: 'skewX(-8deg) rotate(-1deg)', zIndex: 0 }} />
                        <span style={{ position: 'relative' }}><Typed t={t} at={B(n.at + 0.8)} cps={10} text={n.label} caret={false} /></span>
                      </div>
                      <div style={{ fontFamily: F.caveat, fontWeight: 500, fontSize: 52, color: '#4b463d', marginTop: 10, width: 560 }}>
                        <Typed t={t} at={B(n.at + 1.8)} cps={26} text={n.note} caret={false} />
                      </div>
                    </div>
                  ))}
                  <div style={{ position: 'absolute', left: 640, top: 1330, fontFamily: F.caveat, fontWeight: 700, fontSize: 64, color: BLUE, transform: 'rotate(-8deg)' }}>
                    <Typed t={t} at={B(16)} cps={18} text="…then loop it" caret={false} />
                  </div>
                </AbsoluteFill>
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[0.1, 'scribble', 0.35], [B(1), 'scribble', 0.25], ...NODES.flatMap((n) => [[B(n.at), 'scribble', 0.35], [B(n.at + 0.8), 'scribble', 0.3], [B(n.at + 1.6), 'swish', 0.2], [B(n.at + 2.6), 'scribble', 0.25]] as [number, 'scribble', number][]), [B(14), 'whoosh-soft', 0.3], [B(16), 'scribble', 0.35]],
    },
  ],
};

export const S09LineDraw: React.FC = () => <Film film={film} bg={KRAFT} />;
export default film;
