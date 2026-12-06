/* S08 · ANIMATION STYLE · 3D card stack / exploded view (SaaS product motion)
 * Real CSS 3D (preserve-3d): UI cards tilt from flat into an isometric view, stack on top of each other,
 * and on the drop explode apart along Z with labels for each layer (the "how it's built" shot every
 * premium product video has). Then they flip one by one and land flat in a 2×2 grid facing camera.
 * Soft studio shadows that grow with height sell the depth. Motion: spring arrivals, EIO for the big
 * camera-like rotations, everything staggered by 80-120 ms.
 * 120 BPM. Beats: 0-4 first card turns in · 4-8 stack builds · 8 explode (drop) · 16-20 flip to grid · 22-26 push in.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, Draw, FilmDef, Film, Layer, Rise, lerp, mix, spr, EXPO, EIO, MaskWords } from '../kit';
import { F } from '../fonts';

const BG = '#eceae6', INK = '#16181d', BLUE = '#2d5bff', SOFT = '#8b8f98', LINE = '#e6e6ea';
const CW = 620, CH = 400;

const CardFace: React.FC<{ i: number; t: number }> = ({ i, t }) => {
  const base: React.CSSProperties = { width: CW, height: CH, borderRadius: 34, background: '#fff', padding: 40, boxSizing: 'border-box', fontFamily: F.manrope, color: INK, border: `1px solid ${LINE}` };
  if (i === 0) return (
    <div style={base}>
      <div style={{ fontSize: 26, color: SOFT, fontWeight: 600 }}>Revenue · 30 days</div>
      <div style={{ fontSize: 86, fontWeight: 800, letterSpacing: -3 }}>$48.2k</div>
      <svg width={540} height={150}><Draw d="M 0 130 C 60 120, 90 80, 150 95 S 260 40, 320 60 S 450 10, 540 18" p={lerp(t, 0.6, 2.2, 0, 1, EXPO)} stroke={BLUE} width={7} /></svg>
    </div>
  );
  if (i === 1) return (
    <div style={base}>
      <div style={{ fontSize: 26, color: SOFT, fontWeight: 600 }}>Active users</div>
      <div style={{ fontSize: 86, fontWeight: 800, letterSpacing: -3 }}>12,840</div>
      <div style={{ display: 'flex', gap: 14, alignItems: 'flex-end', height: 130 }}>
        {[50, 70, 45, 90, 80, 120, 100, 130].map((h, k) => <div key={k} style={{ width: 52, height: h, borderRadius: 10, background: k === 7 ? BLUE : '#d9dcf3' }} />)}
      </div>
    </div>
  );
  if (i === 2) return (
    <div style={base}>
      <div style={{ fontSize: 26, color: SOFT, fontWeight: 600, marginBottom: 20 }}>Automations</div>
      {['Sync orders', 'Send receipts', 'Weekly report'].map((s, k) => (
        <div key={s} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: 38, fontWeight: 600, padding: '14px 0', borderTop: k ? `1px solid ${LINE}` : undefined }}>
          {s}
          <div style={{ width: 84, height: 48, borderRadius: 24, background: k === 2 ? '#d5d7de' : BLUE, position: 'relative' }}><div style={{ position: 'absolute', top: 5, left: k === 2 ? 5 : 41, width: 38, height: 38, borderRadius: 19, background: '#fff' }} /></div>
        </div>
      ))}
    </div>
  );
  return (
    <div style={{ ...base, background: INK, color: '#fff', border: 'none' }}>
      <div style={{ fontSize: 26, color: '#9aa0ad', fontWeight: 600 }}>Data layer</div>
      <div style={{ fontFamily: F.mono, fontSize: 30, lineHeight: 1.6, marginTop: 18, color: '#c9d2ff' }}>
        <div>orders <span style={{ color: '#7d869a' }}>→</span> 18,204 rows</div>
        <div>users <span style={{ color: '#7d869a' }}>→</span> 12,840 rows</div>
        <div>events <span style={{ color: '#7d869a' }}>→</span> 2.1M rows</div>
      </div>
    </div>
  );
};

const LABELS = ['Interface', 'Insights', 'Logic', 'Data'];

const film: FilmDef = {
  id: 's08', bpm: 120, music: 'music/s08.wav', grain: 0.1,
  shots: [
    {
      from: 0, to: 28, name: 'stack',
      render: ({ t, B }) => {
        const tilt = lerp(t, B(3.5), B(5), 0, 1, EIO); // flat → isometric
        const explode = lerp(t, B(8), B(9), 0, 1, EXPO) * (1 - lerp(t, B(15.5), B(16.5), 0, 1, EIO));
        const grid = lerp(t, B(16), B(19), 0, 1, EIO);
        const orbit = Math.sin(t * 0.6) * 6 * (1 - grid);
        const rx = mix(0, 56, tilt) * (1 - grid);
        const rz = mix(0, -38, tilt) * (1 - grid) + orbit;
        const push = lerp(t, B(22), B(26), 1, 1.12, EIO);
        return (
          <AbsoluteFill style={{ background: BG }}>
            <Cam t={t} drift={0.5}>
              <Layer>
                <AbsoluteFill style={{ perspective: 2600, transform: `scale(${push})`, transformOrigin: '50% 58%' }}>
                  <div style={{ position: 'absolute', left: mix(640, 540, grid), top: 1120, transformStyle: 'preserve-3d', transform: `rotateX(${rx}deg) rotateZ(${rz}deg)` }}>
                    {[3, 2, 1, 0].map((i) => {
                      // arrival: 0 is the first card (top of stack); others rise in from below on beats 5,6,7
                      const at = i === 0 ? 0.2 : B(4 + (4 - i));
                      const a = spr(t, at, 'snap');
                      if (t < at) return null;
                      const layer = 3 - i; // 0 bottom .. 3 top
                      const zStack = layer * 26 + explode * layer * 210 - (1 - a) * 400;
                      const flip = lerp(t, B(16 + layer * 0.35), B(17.4 + layer * 0.35), 0, 1, EIO);
                      // grid targets (2x2), facing camera
                      const gx = ((layer % 2) - 0.5) * 520, gy = (Math.floor(layer / 2) - 0.5) * 380 - 40;
                      const s = mix(1, 0.74, grid);
                      return (
                        <div key={i} style={{ position: 'absolute', left: -CW / 2, top: -CH / 2, transformStyle: 'preserve-3d', transform: `translate3d(${gx * grid}px, ${gy * grid}px, ${zStack * (1 - grid)}px) rotateY(${flip * 360}deg) scale(${s})`, opacity: Math.min(1, a * 2) }}>
                          <div style={{ position: 'absolute', left: 0, top: 0, width: CW, height: CH, borderRadius: 34, background: 'rgba(20,20,40,0.22)', filter: `blur(${18 + zStack * 0.06}px)`, transform: `translate3d(0, 0, ${-zStack - 1}px)`, opacity: 1 - grid * 0.6 }} />
                          <CardFace i={i} t={t - at} />
                        </div>
                      );
                    })}
                  </div>
                  {/* layer labels, in screen space */}
                  {explode > 0.05 ? LABELS.map((l, k) => (
                    <div key={l} style={{ position: 'absolute', left: 60, top: 700 + k * 190, fontFamily: F.manrope, fontWeight: 800, fontSize: 40, color: k === 0 ? BLUE : INK, opacity: explode }}>
                      <Rise t={t} at={B(8.3 + k * 0.4)} x={-40} y={0}><span style={{ borderBottom: `3px solid ${k === 0 ? BLUE : INK}`, paddingBottom: 4 }}>0{4 - k} {l}</span></Rise>
                    </div>
                  )) : null}
                </AbsoluteFill>
                <div style={{ position: 'absolute', left: 80, top: 210, fontFamily: F.manrope, fontWeight: 800, fontSize: 88, lineHeight: 1.02, letterSpacing: -3, color: INK }}>
                  {t < B(16) ? (
                    <><MaskWords t={t} at={B(1)} text="One dashboard." by="word" out={B(15.5)} /><br /><MaskWords t={t} at={B(9)} text="Four layers." by="word" out={B(15.6)} /></>
                  ) : (
                    <><MaskWords t={t} at={B(19)} text="Show the" by="word" /><br /><span style={{ color: BLUE }}><MaskWords t={t} at={B(19.6)} text="layers." by="word" /></span></>
                  )}
                </div>
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [[0.2, 'whoosh-soft', 0.3], [B(3.5), 'slide', 0.3], [B(5), 'thud', 0.3], [B(6), 'thud', 0.3], [B(7), 'thud', 0.35], [B(8), 'impact', 0.45], [B(8.3), 'pop-soft', 0.25], [B(8.7), 'pop-soft', 0.25], [B(9.1), 'pop-soft', 0.25], [B(9.5), 'pop-soft', 0.25], [B(16), 'swish', 0.3], [B(16.35), 'swish', 0.3], [B(16.7), 'swish', 0.3], [B(17.05), 'swish', 0.3], [B(19), 'snap', 0.3], [B(22), 'whoosh-soft', 0.3]],
    },
  ],
};

export const S08CardStack: React.FC = () => <Film film={film} bg={BG} />;
export default film;
