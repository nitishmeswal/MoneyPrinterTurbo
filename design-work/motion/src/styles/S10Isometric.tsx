/* S10 · ANIMATION STYLE · Isometric build
 * A 2.5D isometric world assembled piece by piece: ground tiles ripple in from the centre (distance-based
 * stagger), buildings drop from above with a squash on landing and a contact shadow that tightens as they
 * fall, then the details pop (trees, windows) and a pin lands on the tallest tower. Flat 3-tone shading
 * (top / left / right faces) is what makes iso read as "designed". Slow orbit-like drift on the camera.
 * 112 BPM. Beats: 0-3 ground ripple · 3-12 buildings drop (on the beat) · 12-15 details · 16 pin + title · 26 end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Layer, MaskWords, lerp, mix, spr, EXPO } from '../kit';
import { F } from '../fonts';

const BG = '#f3efe6', INK = '#22313a';
const S = 62; // tile size
const OX = 540, OY = 980;
const iso = (x: number, y: number, z: number) => [OX + (x - y) * S * 0.866, OY + (x + y) * S * 0.5 - z * S] as const;
const poly = (pts: (readonly [number, number])[]) => pts.map((p) => p.join(',')).join(' ');

type Pal = { top: string; left: string; right: string };
const CORAL: Pal = { top: '#ffd9cc', left: '#f4a38c', right: '#e1765e' };
const TEAL: Pal = { top: '#d4f0e8', left: '#7fc8b8', right: '#4fa393' };
const MUST: Pal = { top: '#fff1c7', left: '#f3c95f', right: '#d9a93a' };
const GROUND: Pal = { top: '#cfe8dc', left: '#a9cfbd', right: '#8dbaa6' };

const Box: React.FC<{ x: number; y: number; z: number; w?: number; d?: number; h: number; pal: Pal; windows?: number }> = ({ x, y, z, w = 1, d = 1, h, pal, windows = 0 }) => {
  const A = iso(x, y, z + h), Bp = iso(x + w, y, z + h), C = iso(x + w, y + d, z + h), D = iso(x, y + d, z + h);
  const C0 = iso(x + w, y + d, z), D0 = iso(x, y + d, z), B0 = iso(x + w, y, z);
  return (
    <g>
      <polygon points={poly([D, C, C0, D0])} fill={pal.left} />
      <polygon points={poly([C, Bp, B0, C0])} fill={pal.right} />
      <polygon points={poly([A, Bp, C, D])} fill={pal.top} />
      {Array.from({ length: windows }, (_, k) => {
        const zz = z + 0.4 + k * 0.7;
        const p1 = iso(x + 0.25, y + d, zz), p2 = iso(x + 0.75, y + d, zz), p3 = iso(x + 0.75, y + d, zz + 0.35), p4 = iso(x + 0.25, y + d, zz + 0.35);
        return <polygon key={k} points={poly([p1, p2, p3, p4])} fill="#fff" opacity={0.75} />;
      })}
    </g>
  );
};

const BUILDINGS = [
  { x: 1, y: 1, h: 2, pal: CORAL, at: 3 }, { x: 3, y: 0, h: 4.5, pal: TEAL, at: 4 }, { x: 0, y: 3, h: 1.5, pal: MUST, at: 5 },
  { x: 4, y: 3, h: 3, pal: CORAL, at: 6 }, { x: 2, y: 3, h: 6, pal: TEAL, at: 7 }, { x: 4, y: 1, h: 1.2, pal: MUST, at: 8 },
  { x: 1, y: 5, h: 2.5, pal: TEAL, at: 9 }, { x: 5, y: 5, h: 2, pal: MUST, at: 10 }, { x: 3, y: 5, h: 3.5, pal: CORAL, at: 11 },
];
const TREES = [[0.2, 0.3], [5.4, 0.2], [0.3, 5.4], [2.5, 1.6], [5.5, 2.4], [1.6, 2.6]];

const film: FilmDef = {
  id: 's10', bpm: 112, music: 'music/s10.wav', grain: 0.12, vignette: 0.15,
  shots: [
    {
      from: 0, to: 28, name: 'iso town',
      render: ({ t, B }) => {
        const items: { k: number; el: React.ReactNode }[] = [];
        for (let gx = 0; gx < 6; gx++) for (let gy = 0; gy < 6; gy++) {
          const dist = Math.hypot(gx - 2.5, gy - 2.5);
          const p = spr(t, 0.1 + dist * 0.12, 'snap');
          if (p <= 0) continue;
          items.push({ k: gx + gy - 10, el: <g key={`g${gx}${gy}`} transform={`translate(0 ${(1 - p) * 80})`} opacity={Math.min(1, p * 2)}><Box x={gx} y={gy} z={-0.25} h={0.25} pal={GROUND} /></g> });
        }
        BUILDINGS.forEach((b, i) => {
          const at = B(b.at);
          if (t < at - 0.5) return;
          const fall = lerp(t, at - 0.5, at, 0, 1, (x) => x * x);
          const land = t > at ? spr(t, at, 'bouncy') : 0;
          const squash = t > at ? 1 - 0.22 * Math.sin(Math.min(1, land) * Math.PI) * (1 - lerp(t, at, at + 0.6)) : 1;
          const z = mix(14, 0, fall);
          const [sx, sy] = iso(b.x + 0.5, b.y + 0.5, 0);
          items.push({
            k: b.x + b.y + 0.5,
            el: (
              <g key={`b${i}`}>
                <ellipse cx={sx} cy={sy} rx={S * mix(0.2, 0.75, fall)} ry={S * mix(0.1, 0.38, fall)} fill={INK} opacity={0.18 * fall} />
                <g transform={`translate(${sx} ${sy}) scale(${2 - squash} ${squash}) translate(${-sx} ${-sy})`}>
                  <Box x={b.x + 0.1} y={b.y + 0.1} z={z} w={0.8} d={0.8} h={b.h} pal={b.pal} windows={t > B(12 + i * 0.15) ? Math.floor(b.h / 0.7) : 0} />
                </g>
              </g>
            ),
          });
        });
        TREES.forEach(([x, y], i) => {
          const p = spr(t, B(12.5 + i * 0.3), 'bouncy');
          if (p <= 0) return;
          const [cx, cy] = iso(x + 0.2, y + 0.2, 0);
          items.push({ k: x + y + 0.4, el: (
            <g key={`t${i}`} transform={`translate(${cx} ${cy}) scale(${p}) translate(${-cx} ${-cy})`}>
              <rect x={cx - 4} y={cy - 30} width={8} height={30} fill="#8a6a4f" />
              <circle cx={cx} cy={cy - 52} r={30} fill="#5fae86" />
              <circle cx={cx - 9} cy={cy - 60} r={12} fill="#8fd1ad" />
            </g>
          ) });
        });
        items.sort((a, b) => a.k - b.k);
        const pin = spr(t, B(16), 'bouncy');
        const [px, py] = iso(2.5, 3.5, 6);
        return (
          <AbsoluteFill style={{ background: BG }}>
            <Cam t={t} drift={0.6} keys={[{ t: 0, s: 1.25, y: 120 }, { t: B(12), s: 1.0, y: 0 }, { t: B(26), s: 1.06 }]}>
              <Layer>
                <svg width={1080} height={1920} style={{ position: 'absolute' }}>
                  {items.map((i) => i.el)}
                  {t >= B(16) ? (
                    <g transform={`translate(${px} ${py - mix(300, 0, Math.min(1, pin))})`}>
                      <path d="M 0 0 C -10 -30, -46 -50, -46 -86 A 46 46 0 1 1 46 -86 C 46 -50, 10 -30, 0 0 Z" fill={INK} />
                      <circle cx={0} cy={-88} r={18} fill={BG} />
                    </g>
                  ) : null}
                </svg>
              </Layer>
              <Layer depth={0.3}>
                <div style={{ position: 'absolute', left: 80, top: 250, fontFamily: F.syne, fontWeight: 800, fontSize: 104, lineHeight: 0.98, color: INK, letterSpacing: -3 }}>
                  <MaskWords t={t} at={B(1)} text="Build it" by="word" /><br />
                  <MaskWords t={t} at={B(16.4)} text="block by block." by="word" />
                </div>
                <div style={{ position: 'absolute', left: 84, top: 1560, fontFamily: F.space, fontSize: 38, color: '#5c6a70', opacity: lerp(t, B(18), B(19)) }}>9 blocks · 6 trees · 1 idea</div>
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[0.1, 'shimmer', 0.25], ...BUILDINGS.map((b) => [B(b.at), 'thud', 0.4] as [number, 'thud', number]), ...TREES.map((_, i) => [B(12.5 + i * 0.3), 'pop-soft', 0.25] as [number, 'pop-soft', number]), [B(16), 'pop', 0.4], [B(16.4), 'swish', 0.25]],
    },
  ],
};

export const S10Isometric: React.FC = () => <Film film={film} bg={BG} />;
export default film;
