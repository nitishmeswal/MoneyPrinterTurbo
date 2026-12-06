/* S13 · B-ROLL · Screen recording with auto-zoom (cursor-follow camera)
 * The look of a premium product demo: the desktop window sits on a soft wallpaper with a deep shadow,
 * and a virtual camera follows the action. Before each click it eases in to 2-2.4× on the target,
 * pans with the cursor while typing, and pulls back out to re-establish context. The cursor scales
 * with the zoom, squashes on click and leaves a ripple; UI responds (modal springs open, row slides in,
 * checkbox fills, progress bar grows). Captions above and below use the vertical frame's spare space.
 * 118 BPM. Beats: 2 zoom to button · 3 click · 4.5-8 type · 8.5 add · 9.5 row in · 12-13 check · 14.5 out · 16 progress · 19 out · 30 end.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, Cursor, FilmDef, Film, Layer, MaskWords, Typed, camAt, lerp, mix, spr, EIO, EXPO } from '../kit';
import { F } from '../fonts';

const WW = 1600, WH = 1000, K = 1000 / WW; // window size, base scale
const INK = '#17171a', SOFT = '#8a8a93', LINE = '#ececf0', ACC = '#ff5a36', OK = '#16a34a';
const TASKS = ['Write the hook', 'Storyboard 6 shots', 'Record voice-over', 'Colour grade'];

const film: FilmDef = {
  id: 's13', bpm: 118, music: 'music/s13.wav', grain: 0.08,
  shots: [
    {
      from: 0, to: 30, name: 'screen',
      render: ({ t, B }) => {
        // the virtual camera: focus point (window px) + zoom
        const cam = camAt(t, [
          { t: 0, x: 800, y: 500, s: 1 },
          { t: B(1.6), x: 800, y: 500, s: 1 },
          { t: B(2.9), x: 1380, y: 128, s: 2.3, ease: EIO },
          { t: B(3.6), x: 1380, y: 128, s: 2.3 },
          { t: B(4.6), x: 760, y: 410, s: 2.0, ease: EIO },
          { t: B(7.6), x: 880, y: 410, s: 2.0 },
          { t: B(8.5), x: 980, y: 500, s: 2.0, ease: EIO },
          { t: B(9.2), x: 980, y: 500, s: 2.0 },
          { t: B(10.4), x: 760, y: 470, s: 1.35, ease: EIO },
          { t: B(11.6), x: 760, y: 470, s: 1.35 },
          { t: B(12.6), x: 560, y: 450, s: 2.4, ease: EIO },
          { t: B(13.8), x: 560, y: 450, s: 2.4 },
          { t: B(15), x: 800, y: 500, s: 1, ease: EIO },
          { t: B(15.8), x: 800, y: 500, s: 1 },
          { t: B(16.8), x: 1330, y: 150, s: 2.2, ease: EIO },
          { t: B(18.6), x: 1330, y: 150, s: 2.2 },
          { t: B(19.8), x: 800, y: 500, s: 1, ease: EIO },
        ]);
        const z = cam.s * K;
        const modal = spr(t, B(3.05), 'snap') * (1 - lerp(t, B(8.55), B(8.9), 0, 1, EIO));
        const added = t >= B(8.6);
        const row = spr(t, B(8.9), 'snap');
        const checked = t >= B(13);
        const check = spr(t, B(13), 'bouncy');
        const done = 3 + (checked ? 1 : 0) + (t >= B(17.3) ? 1 : 0);
        const total = 5;
        const prog = lerp(t, B(13), B(13.6), 3 / total, 4 / total, EXPO) + (t >= B(17.3) ? lerp(t, B(17.3), B(17.9), 0, 1 / total, EXPO) : 0);
        const rows = added ? [...TASKS.slice(0, 2), 'Record launch video', ...TASKS.slice(2)] : TASKS;
        return (
          <AbsoluteFill style={{ background: 'linear-gradient(160deg, #f9d9c6 0%, #f3e6d8 45%, #cfdcef 100%)' }}>
            <Cam t={t} drift={0.25}>
              <Layer depth={0.2}>
                <div style={{ position: 'absolute', left: 80, top: 230, fontFamily: F.inter, fontWeight: 700, fontSize: 76, lineHeight: 1.05, letterSpacing: -2, color: INK, opacity: 1 - lerp(cam.s, 1.05, 1.4, 0, 1) }}>
                  {t < B(15) ? <MaskWords t={t} at={0.2} text="Add a task in 4 seconds." by="word" /> : <MaskWords t={t} at={B(19.8)} text="Zoom on the action." by="word" />}
                </div>
                <div style={{ position: 'absolute', left: 80, top: 1330, fontFamily: F.inter, fontSize: 40, color: '#5b5b63', opacity: 1 - lerp(cam.s, 1.05, 1.4, 0, 1) }}>
                  {t >= B(20.4) ? <MaskWords t={t} at={B(20.4)} text="Not the whole screen." by="word" /> : null}
                </div>
              </Layer>
              <Layer>
                <div style={{ position: 'absolute', left: 0, top: 0, width: WW, height: WH, transformOrigin: '0 0', transform: `translate(${540 - cam.x * z}px, ${900 - cam.y * z}px) scale(${z})` }}>
                  <div style={{ position: 'absolute', inset: 0, borderRadius: 26, background: '#fff', overflow: 'hidden', boxShadow: '0 30px 80px rgba(40,40,60,0.28), 0 4px 12px rgba(40,40,60,0.12)', fontFamily: F.inter, color: INK }}>
                    <div style={{ height: 56, background: '#f6f6f8', borderBottom: `1px solid ${LINE}`, display: 'flex', alignItems: 'center', gap: 10, padding: '0 22px' }}>
                      {['#ff5f57', '#febc2e', '#28c840'].map((c) => <span key={c} style={{ width: 15, height: 15, borderRadius: 8, background: c }} />)}
                      <span style={{ marginLeft: 600, fontSize: 18, color: SOFT }}>Shiplist</span>
                    </div>
                    <div style={{ position: 'absolute', top: 56, left: 0, width: 300, bottom: 0, background: '#fafafb', borderRight: `1px solid ${LINE}`, padding: '34px 26px', fontSize: 22, lineHeight: 2.4, color: '#55555e' }}>
                      <div style={{ fontWeight: 700, color: INK }}>● Launch week</div>
                      <div>○ Inbox</div><div>○ Today</div><div>○ Ideas</div>
                    </div>
                    <div style={{ position: 'absolute', left: 360, top: 96, fontSize: 40, fontWeight: 700, letterSpacing: -1 }}>Launch week</div>
                    <div style={{ position: 'absolute', left: 360, top: 152, fontSize: 20, color: SOFT }}>{done} / {total} done</div>
                    <div style={{ position: 'absolute', left: 1120, top: 140, width: 300, height: 14, borderRadius: 7, background: LINE }}>
                      <div style={{ width: `${prog * 100}%`, height: '100%', borderRadius: 7, background: prog >= 0.99 ? OK : ACC }} />
                    </div>
                    <div style={{ position: 'absolute', left: 1290, top: 72, width: 180, height: 56, borderRadius: 14, background: INK, color: '#fff', fontSize: 22, fontWeight: 600, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${t > B(3) && t < B(3.3) ? 0.94 : 1})` }}>+ New task</div>
                    {rows.map((r, i) => {
                      const isNew = added && i === 2;
                      const shift = added && i > 2 ? (1 - row) * -90 : 0;
                      const tick = (i < 2) || (isNew && checked);
                      return (
                        <div key={r} style={{ position: 'absolute', left: 360, top: 230 + i * 90 + shift, width: 1180, height: 76, display: 'flex', alignItems: 'center', gap: 22, borderBottom: `1px solid ${LINE}`, fontSize: 26, opacity: isNew ? Math.min(1, row * 2) : 1, transform: isNew ? `translateX(${(1 - row) * 60}px)` : undefined, background: isNew ? `rgba(255,90,54,${0.08 * (1 - lerp(t, B(10), B(12), 0, 1))})` : undefined, borderRadius: 10 }}>
                          <div style={{ width: 34, height: 34, borderRadius: 10, border: `2.5px solid ${tick ? OK : '#c6c6cf'}`, background: tick ? OK : '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: isNew && checked ? `scale(${mix(0.6, 1, check)})` : undefined }}>
                            {tick ? <svg width={20} height={20} viewBox="0 0 20 20"><path d="M 4 10 L 8.5 14 L 16 5" stroke="#fff" strokeWidth={3} fill="none" strokeLinecap="round" /></svg> : null}
                          </div>
                          <span style={{ textDecoration: tick ? 'line-through' : undefined, color: tick ? SOFT : INK }}>{r}</span>
                          <span style={{ marginLeft: 'auto', marginRight: 30, fontSize: 18, color: SOFT, background: '#f3f3f5', padding: '6px 14px', borderRadius: 8 }}>{['Script', 'Plan', 'Shoot', 'Audio', 'Grade'][i]}</span>
                        </div>
                      );
                    })}
                    {modal > 0.01 ? (
                      <div style={{ position: 'absolute', inset: 0, background: `rgba(20,20,30,${0.18 * modal})` }}>
                        <div style={{ position: 'absolute', left: 450, top: 300, width: 700, height: 260, borderRadius: 22, background: '#fff', boxShadow: '0 30px 70px rgba(0,0,0,0.25)', padding: 40, boxSizing: 'border-box', transform: `scale(${mix(0.9, 1, modal)})`, opacity: modal }}>
                          <div style={{ fontSize: 20, color: SOFT, fontWeight: 600 }}>New task</div>
                          <div style={{ marginTop: 16, height: 64, borderRadius: 12, border: `2px solid ${ACC}`, display: 'flex', alignItems: 'center', padding: '0 18px', fontSize: 26 }}>
                            <Typed t={t} at={B(5)} text="Record launch video" cps={9} />
                          </div>
                          <div style={{ position: 'absolute', right: 40, bottom: 34, width: 120, height: 50, borderRadius: 12, background: ACC, color: '#fff', fontWeight: 700, fontSize: 22, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>Add</div>
                        </div>
                      </div>
                    ) : null}
                  </div>
                  <Cursor t={t} size={46} edge="#17171a" path={[
                    { t: B(1.4), x: 900, y: 700 },
                    { t: B(2.8), x: 1360, y: 104 }, { t: B(3), x: 1360, y: 104, click: true },
                    { t: B(4.4), x: 700, y: 430 }, { t: B(4.6), x: 700, y: 430, click: true },
                    { t: B(8.2), x: 1060, y: 516 }, { t: B(8.5), x: 1060, y: 516, click: true },
                    { t: B(12.4), x: 378, y: 446 }, { t: B(13), x: 378, y: 446, click: true },
                    { t: B(16.6), x: 1300, y: 190 }, { t: B(20), x: 1250, y: 260 },
                  ]} />
                </div>
              </Layer>
            </Cam>
          </AbsoluteFill>
        );
      },
      sfx: (B) => [
        [B(1.6), 'whoosh-soft', 0.25], [B(3), 'click', 0.45], [B(3.05), 'pop-soft', 0.25], [B(3.6), 'whoosh-soft', 0.2], [B(4.6), 'click', 0.4],
        ...Array.from({ length: 19 }, (_, i) => [B(5) + i / 9, 'key', 0.18] as [number, 'key', number]),
        [B(8.5), 'click', 0.45], [B(8.9), 'slide', 0.3], [B(10.4), 'whoosh-soft', 0.2], [B(13), 'click', 0.45], [B(13.05), 'ding', 0.25], [B(15), 'whoosh-soft', 0.25], [B(17.3), 'chime', 0.3], [B(19.8), 'whoosh-soft', 0.25],
      ],
      mb: true,
    },
  ],
};

export const S13ScreenZoom: React.FC = () => <Film film={film} bg="#f3e6d8" />;
export default film;
