/* S28 · ORGANIC BEAT-MORPH · Generative growth (one generation per beat)
 * A branching structure (a seeded L-system-style tree) that adds exactly one generation on every beat:
 * each tip forks into two (sometimes three) with seeded angles and a length ratio of 0.76, and the new
 * branches draw on with EXPO over 0.7 beat, so the growth "breathes" with the kick. Every new tip gets a
 * bud that pops on its beat. The tree is recomputed every frame from its root, so wind sway (low noise per
 * depth, stronger at the tips) bends the whole thing coherently. On the drop the blossoms open in four
 * waves, left to right, one per beat; then each beat is a gust: a sprung sway impulse and petals letting go.
 * 100 BPM. Beats: 0-8 generations 1..8 · 8-11 blossom waves · 12-16 gusts + falling petals · 16 title · 20 end.
 */
import React from 'react';
import { AbsoluteFill, random } from 'remotion';
import { Cam, FilmDef, Film, Layer, MaskWords, Rise, lerp, EXPO } from '../kit';
import { F } from '../fonts';
import { JELLY, ring, sp, wave } from './organic';

const PAPER = '#f3ede2', INK = '#1d1a17', CORAL = '#ff6b57', LEAF = '#c9b9a3';
type Br = { id: string; g: number; a: number; len: number; w: number; kids: Br[]; side: number };
const GENS = 8;
const build = (id: string, g: number, a: number, len: number, w: number, side: number): Br => {
  const kids: Br[] = [];
  if (g < GENS - 1) {
    const three = random(`k${id}`) > 0.78 && g > 1;
    const spread = 0.32 + random(`s${id}`) * 0.22;
    const lean = (random(`l${id}`) - 0.5) * 0.2;
    const angs = three ? [-spread, 0.02, spread] : [-spread * (0.8 + random(`a${id}`) * 0.4), spread * (0.8 + random(`b${id}`) * 0.4)];
    angs.forEach((da, k) => kids.push(build(`${id}${k}`, g + 1, a + da + lean, len * (0.72 + random(`r${id}${k}`) * 0.1), w * 0.68, g === 0 ? (k === 0 ? -1 : 1) : side)));
  }
  return { id, g, a, len, w, kids, side };
};
const TREE = build('t', 0, -Math.PI / 2, 300, 34, 0);

type Seg = { x1: number; y1: number; x2: number; y2: number; g: number; w: number; id: string; tip: boolean };

const film: FilmDef = {
  id: 's28', bpm: 100, music: 'music/s28.wav', grain: 0.18, vignette: 0.25,
  shots: [
    {
      from: 0, to: 22, name: 'growth',
      render: ({ t, B }) => {
        const segs: Seg[] = [];
        const gusts = [12, 13, 14, 15].map(B);
        const gust = gusts.reduce((m, at) => m + 0.11 * ring(t - at, 1.3, 1.6, -Math.PI / 2), 0);
        const walk = (b: Br, x: number, y: number) => {
          const grow = lerp(t, B(b.g), B(b.g + 0.7), 0, 1, EXPO);
          if (grow <= 0) return;
          const sway = (0.025 * wave(t * 0.9 + b.g * 0.7, 1) + gust) * (b.g + 1) * 0.35;
          const a = b.a + sway;
          const L = b.len * grow;
          const x2 = x + Math.cos(a) * L, y2 = y + Math.sin(a) * L;
          segs.push({ x1: x, y1: y, x2, y2, g: b.g, w: b.w, id: b.id, tip: b.kids.length === 0 });
          b.kids.forEach((k) => walk(k, x2, y2));
        };
        walk(TREE, 540, 1620);
        const tips = segs.filter((s) => s.tip);
        const wave4 = (x: number) => Math.min(3, Math.max(0, Math.floor((x - 60) / 240)));
        return (
          <AbsoluteFill style={{ background: PAPER }}>
            <Cam t={t} drift={0.4} keys={[{ t: 0, s: 1.25, y: 260 }, { t: B(8), s: 1, y: 0, ease: EXPO }]}>
              <Layer>
                <svg width={1080} height={1920} style={{ position: 'absolute', overflow: 'visible' }}>
                  <ellipse cx={540} cy={1630} rx={260} ry={22} fill="#000" opacity={0.07} />
                  <line x1={120} x2={960} y1={1622} y2={1622} stroke={INK} strokeWidth={3} opacity={0.5} />
                  {segs.map((s, i) => <line key={i} x1={s.x1} y1={s.y1} x2={s.x2} y2={s.y2} stroke={INK} strokeWidth={Math.max(1.5, s.w)} strokeLinecap="round" />)}
                  {/* buds: every newest tip pops on its beat */}
                  {segs.filter((s) => s.g === Math.min(GENS - 1, Math.floor(t / B(1)))).map((s, i) => {
                    const p = sp(t - B(s.g + 0.5), JELLY);
                    return p > 0 && t < B(8.2) ? <circle key={`b${i}`} cx={s.x2} cy={s.y2} r={Math.max(0, 5 + 5 * (1 - s.g / GENS)) * p} fill={LEAF} /> : null;
                  })}
                  {/* blossoms in four waves, left to right */}
                  {tips.map((s, i) => {
                    const at = B(8 + wave4(s.x2)) + random(`d${s.id}`) * 0.12;
                    const p = sp(t - at, JELLY);
                    if (p <= 0) return null;
                    // after the gusts start, some petals fall
                    const fallAt = B(12 + Math.floor(random(`f${s.id}`) * 4)) + random(`g${s.id}`) * 0.2;
                    const falls = random(`p${s.id}`) > 0.55 && t > fallAt;
                    const ft = falls ? t - fallAt : 0;
                    const fx = falls ? ft * 60 + Math.sin(ft * 3 + i) * 30 : 0, fy = falls ? ft * ft * 120 + ft * 80 : 0;
                    const r = (10 + random(`z${s.id}`) * 9) * p;
                    return (
                      <g key={`f${i}`} transform={`translate(${s.x2 + fx} ${s.y2 + fy}) rotate(${(random(`o${s.id}`) * 72 + ft * 140).toFixed(1)})`} opacity={falls ? Math.max(0, 1 - ft / 2.5) : 1}>
                        {[0, 1, 2, 3, 4].map((k) => <ellipse key={k} cx={0} cy={-r * 0.7} rx={r * 0.5} ry={r * 0.75} fill={CORAL} transform={`rotate(${k * 72})`} opacity={0.92} />)}
                        <circle r={r * 0.28} fill="#fff4ea" />
                      </g>
                    );
                  })}
                </svg>
              </Layer>
              <Layer depth={0.2}>
                <div style={{ position: 'absolute', left: 80, top: 170, fontFamily: F.dmserif, fontSize: 90, lineHeight: 1.02, color: INK }}>
                  {t < B(8) ? (
                    <><MaskWords t={t} at={0.2} text="Grow one" by="word" step={0.08} /><br /><span style={{ fontFamily: F.dmserifI, color: CORAL }}><MaskWords t={t} at={B(1)} text="beat at a time." by="word" step={0.08} /></span></>
                  ) : t < B(16) ? (
                    <><MaskWords t={t} at={B(8)} text="Then it" by="word" step={0.08} /><br /><span style={{ fontFamily: F.dmserifI, color: CORAL }}><MaskWords t={t} at={B(8.4)} text="blooms." by="word" /></span></>
                  ) : null}
                </div>
                <div style={{ position: 'absolute', left: 80, right: 80, top: 1700, display: 'flex', justifyContent: 'space-between', fontFamily: F.manrope, fontWeight: 600, fontSize: 30, color: INK, opacity: 0.55, letterSpacing: 4 }}>
                  <span>GEN {String(Math.min(GENS, Math.floor(t / B(1)) + 1)).padStart(2, '0')}</span>
                  <span>{segs.length} BRANCHES</span>
                </div>
                {t >= B(16) ? (
                  <div style={{ position: 'absolute', left: 80, top: 170, fontFamily: F.dmserifI, fontSize: 96, lineHeight: 1.02, color: INK }}>
                    <Rise t={t} at={B(16)} y={40}>compound</Rise>
                    <Rise t={t} at={B(16.5)} y={40}><span style={{ color: CORAL }}>everything.</span></Rise>
                  </div>
                ) : null}
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        ...Array.from({ length: 8 }, (_, g) => [B(g), g < 4 ? 'tick' : 'pop-soft', 0.25 + g * 0.02] as [number, 'tick', number]),
        ...Array.from({ length: 8 }, (_, g) => [B(g + 0.5), 'bubble', 0.12] as [number, 'bubble', number]),
        [B(4), 'riser', 0.15], [B(8), 'impact', 0.3],
        ...[8, 9, 10, 11].map((b) => [B(b), 'shimmer', 0.22] as [number, 'shimmer', number]),
        ...[12, 13, 14, 15].map((b) => [B(b), 'whoosh-soft', 0.28] as [number, 'whoosh-soft', number]),
        [B(16), 'chime', 0.3],
      ],
    },
  ],
};

export const S28Growth: React.FC = () => <Film film={film} bg={PAPER} />;
export default film;
