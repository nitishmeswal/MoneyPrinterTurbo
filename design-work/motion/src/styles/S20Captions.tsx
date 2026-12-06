/* S20 · CUT STYLE · Word-synced captions + punch-ins + phrase cuts (the talking-head / voice-over edit)
 * A voice-over (edge-tts, word timestamps in s20-words.json) drives everything:
 *  - captions: 1-3 word chunks, centred in the safe zone, heavy uppercase with a hard shadow; the word
 *    being spoken gets a yellow box that slides from word to word; keywords get a colour and a size bump
 *  - punch-ins: on each keyword the frame jumps 1.00 → 1.12 with NO ease (a hard cut zoom, the classic
 *    jump-cut trick that resets attention), then creeps
 *  - b-roll cuts land 0.15 s BEFORE each phrase starts (picture leads the sound, so the cut feels motivated)
 *  - the last keyword lands with a flash + shake, music ducks under the voice and swells for the end card
 * 100 BPM (music only). Voice starts at 0.3 s. End card at beat 16 (9.6 s).
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { Cam, FilmDef, Film, Flash, Layer, MaskWords, Photo, lerp, mix, shakeAt, spr, EXPO } from '../kit';
import { F } from '../fonts';
import WORDS from './s20-words.json';

const VO = 0.3; // voice offset
const YEL = '#ffd60a';
const KEY = new Set(['quit', 'practice', 'reps', 'everything']);
type Wd = { w: string; s: number; e: number };
const words = (WORDS as Wd[]).map((x) => ({ ...x, s: x.s + VO, e: x.e + VO, k: KEY.has(x.w.toLowerCase().replace(/[^a-z]/g, '')) }));
// chunks: break after punctuation, after a keyword, or every 3 words
const chunks: (typeof words)[] = [];
let cur: typeof words = [];
words.forEach((w, i) => {
  cur.push(w);
  const next = words[i + 1];
  if (w.k || cur.length === 3 || !next || next.s - w.e > 0.25 || (next && next.k && cur.length >= 2)) { chunks.push(cur); cur = []; }
});
// phrases -> b-roll (cut 0.15 s before the phrase)
const PH = [
  { at: 0, img: 'runner', s0: 1.05, s1: 1.15, y1: -30 },
  { at: words[7].s - 0.15, img: 'desk', s0: 1.1, s1: 1.18, x1: -40 },
  { at: words[13].s - 0.15, img: 'athlete', s0: 1.08, s1: 1.18, y1: 20 },
  { at: words[18].s - 0.15, img: 'piano', s0: 1.1, s1: 1.2, x1: 30 },
  { at: words[22].s - 0.15, img: 'summit', s0: 1.05, s1: 1.25, y1: 40 },
];
const KEYS = words.filter((w) => w.k).map((w) => w.s);
const END = words[words.length - 1].e + 0.45;

const film: FilmDef = {
  id: 's20', bpm: 100, music: 'music/s20.wav', musicVol: 0.35, grain: 0.15, vignette: 0.4,
  voice: { file: 'voice/s20.mp3', at: VO, vol: 1 },
  shots: [
    {
      from: 0, to: 22, name: 'captions',
      render: ({ t }) => {
        const ph = [...PH].reverse().find((p) => t >= p.at) ?? PH[0];
        const pi = PH.indexOf(ph);
        const nextAt = PH[pi + 1]?.at ?? END;
        // punch-in: hard jump on each keyword inside this phrase, then a slow creep
        const lastKey = [...KEYS].reverse().find((k) => t >= k && k >= ph.at);
        const punch = lastKey !== undefined ? 1.12 + (t - lastKey) * 0.02 : 1;
        const chunk = chunks.find((c) => t >= c[0].s - 0.05 && t < (chunks[chunks.indexOf(c) + 1]?.[0].s ?? END) - 0.05);
        const end = t >= END;
        return (
          <AbsoluteFill style={{ background: '#000' }}>
            {!end ? (
              <Cam t={t} drift={0.3} shake={shakeAt(t, [KEYS[KEYS.length - 1]], 22, 0.4)}>
                <Layer>
                  <AbsoluteFill style={{ transform: `scale(${punch})` }}>
                    <Photo name={ph.img} t={t} a={ph.at} b={nextAt} s0={ph.s0} s1={ph.s1} x1={ph.x1 ?? 0} y1={ph.y1 ?? 0} filter="contrast(1.08) saturate(0.9)" />
                  </AbsoluteFill>
                  <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,0) 45%, rgba(0,0,0,0.45) 75%)' }} />
                </Layer>
                {chunk ? (
                  <div style={{ position: 'absolute', left: 60, right: 60, top: 1180, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '6px 22px', transform: `scale(${mix(0.82, 1, spr(t, chunk[0].s - 0.05, 'snap'))})` }}>
                    {chunk.map((w, i) => {
                      const on = t >= w.s && t < (chunk[i + 1]?.s ?? w.e + 0.4);
                      const said = t >= w.s;
                      return (
                        <span key={i} style={{ position: 'relative', fontFamily: F.mont, fontWeight: 900, fontSize: w.k ? 132 : 104, lineHeight: 1.1, textTransform: 'uppercase', color: on ? '#111' : w.k && said ? YEL : '#fff', textShadow: on ? 'none' : '0 6px 0 rgba(0,0,0,0.55), 0 0 30px rgba(0,0,0,0.4)', padding: '0 14px', letterSpacing: -2, transform: on ? `scale(${mix(1.18, 1.06, lerp(t, w.s, w.s + 0.18, 0, 1, EXPO))}) rotate(-2deg)` : undefined, display: 'inline-block', opacity: said ? 1 : 0.92 }}>
                          {on ? <span style={{ position: 'absolute', inset: '6px 0 0 0', background: YEL, borderRadius: 14, zIndex: -1 }} /> : null}
                          {w.w.replace(/[.,]/g, '')}
                        </span>
                      );
                    })}
                  </div>
                ) : null}
              </Cam>
            ) : (
              <AbsoluteFill style={{ background: YEL, alignItems: 'center', justifyContent: 'center' }}>
                <div style={{ fontFamily: F.mont, fontWeight: 900, fontSize: 70, color: '#111', letterSpacing: 2 }}><MaskWords t={t} at={END + 0.05} text="POST NUMBER" by="word" /></div>
                <div style={{ fontFamily: F.mont, fontWeight: 900, fontSize: 380, color: '#111', lineHeight: 1, letterSpacing: -16, transform: `scale(${mix(1.4, 1, spr(t, END + 0.25, 'slam'))})`, opacity: t > END + 0.25 ? 1 : 0 }}>101</div>
                <div style={{ fontFamily: F.mont, fontWeight: 800, fontSize: 44, color: '#111', marginTop: 20, opacity: lerp(t, END + 0.8, END + 1.1) }}>starts today.</div>
              </AbsoluteFill>
            )}
            <Flash t={t} at={KEYS[KEYS.length - 1]} dur={0.2} color="#fff" peak={0.7} />
            <Flash t={t} at={END} dur={0.15} color="#fff" peak={0.9} />
          </AbsoluteFill>
        );
      },
      sfx: () => [...PH.slice(1).map((p) => [p.at, 'whoosh-soft', 0.18] as [number, 'whoosh-soft', number]), ...KEYS.slice(0, -1).map((k) => [k, 'thud', 0.3] as [number, 'thud', number]), [KEYS[KEYS.length - 1], 'boom', 0.45], [END, 'impact', 0.4], [END + 0.25, 'stamp', 0.4]],
    },
  ],
};

export const S20Captions: React.FC = () => <Film film={film} bg="#000" />;
export default film;
