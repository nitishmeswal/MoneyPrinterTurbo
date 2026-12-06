/* Weapon Wars roster as 9:16 story pages (7 weapons per page), same arcade look as the videos.
 * Content stays inside the story safe area (roughly y 240-1660 px) so the story UI never covers it. */
import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Img, continueRender, delayRender, staticFile } from 'remotion';
import { loadFont } from '@remotion/google-fonts/PressStart2P';
import { rnd } from './kit';

const PX = loadFont().fontFamily;
const S = 4;
type W = { id: string; name: string; era: string; power: string; desc: string; glow: string; hp: number; atk: number; df: number; spd: number };

const useRoster = () => {
  const [r, setR] = useState<W[] | null>(null);
  const [h] = useState(() => delayRender('roster'));
  useEffect(() => {
    fetch(staticFile('weapons/roster.json')).then((x) => x.json()).then((j) => { setR(j); continueRender(h); });
  }, [h]);
  return r;
};

const shadow = '1px 0 #000, -1px 0 #000, 0 1px #000, 0 -1px #000, 2px 2px #000';

export const RosterStory: React.FC<{ page: number }> = ({ page }) => {
  const roster = useRoster();
  if (!roster) return null;
  const list = roster.slice((page - 1) * 7, page * 7);
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <div style={{ position: 'absolute', left: 0, top: 0, width: 270, height: 480, transform: `scale(${S})`, transformOrigin: '0 0', overflow: 'hidden' }}>
        {Array.from({ length: 90 }).map((_, i) => (
          <div key={i} style={{ position: 'absolute', left: Math.floor(rnd(i * 3.7) * 270), top: Math.floor(rnd(i * 9.1) * 480), width: 1, height: 1, background: i % 5 ? '#24244A' : '#5A5A9A' }} />
        ))}
        {/* header */}
        <div style={{ position: 'absolute', left: 135 - 44, top: 48, width: 88, height: 13, background: '#FCD000', boxShadow: '2px 2px 0 #D82800' }}>
          <div style={{ fontFamily: PX, fontSize: 8, lineHeight: '13px', textAlign: 'center', color: '#000' }}>NEW SERIES</div>
        </div>
        <div style={{ position: 'absolute', left: 0, width: 270, top: 67, textAlign: 'center', fontFamily: PX, fontSize: 22, lineHeight: '26px', color: '#FCFCFC', textShadow: '3px 3px 0 #D82800' }}>WEAPON WARS</div>
        <div style={{ position: 'absolute', left: 0, width: 270, top: 97, textAlign: 'center', fontFamily: PX, fontSize: 7, lineHeight: '10px', color: '#3CBCFC', textShadow: shadow }}>14 WEAPONS · 1 WHEEL · 1 SURVIVES</div>
        <div style={{ position: 'absolute', left: 0, width: 270, top: 109, textAlign: 'center', fontFamily: PX, fontSize: 7, lineHeight: '10px', color: '#7C7C94', textShadow: shadow }}>{`THE ROSTER  ${page}/2`}</div>

        {/* cards */}
        {list.map((w, i) => {
          const y = 124 + i * 40;
          return (
            <div key={w.id} style={{ position: 'absolute', left: 8, top: y, width: 254, height: 38, background: 'rgba(20,20,44,0.92)', border: `1px solid ${w.glow}`, boxShadow: '2px 2px 0 #000' }}>
              <div style={{ position: 'absolute', left: 1, top: 1, width: 36, height: 36, background: 'radial-gradient(circle, rgba(255,255,255,0.10), rgba(0,0,0,0) 70%)' }} />
              <Img src={staticFile(`weapons/${w.id}.png`)} style={{ position: 'absolute', left: 1, top: 1, width: 36, height: 36, imageRendering: 'pixelated' }} />
              <div style={{ position: 'absolute', left: 40, top: 3, fontFamily: PX, fontSize: 8, lineHeight: '10px', color: w.glow, textShadow: shadow, whiteSpace: 'nowrap' }}>{w.name.toUpperCase()}</div>
              <div style={{ position: 'absolute', right: 4, top: 4, fontFamily: PX, fontSize: 5, lineHeight: '8px', color: '#7C7C94', whiteSpace: 'nowrap' }}>{w.era}</div>
              <div style={{ position: 'absolute', left: 40, top: 14, fontFamily: PX, fontSize: 6, lineHeight: '8px', color: '#FCD000', textShadow: shadow, whiteSpace: 'nowrap' }}>{w.power}</div>
              <div style={{ position: 'absolute', left: 40, top: 23, width: 150, fontFamily: PX, fontSize: 5, lineHeight: '6.5px', color: '#D8D8E8' }}>{w.desc.toUpperCase()}</div>
              {/* stat pips */}
              {([['HP', w.hp], ['ATK', w.atk], ['DEF', w.df], ['SPD', w.spd]] as [string, number][]).map(([l, v], k) => (
                <div key={l} style={{ position: 'absolute', left: 194, top: 13 + k * 5.5, display: 'flex', alignItems: 'center', gap: 1 }}>
                  <div style={{ width: 14, fontFamily: PX, fontSize: 3.5, lineHeight: '4px', color: '#7C7C94' }}>{l}</div>
                  {Array.from({ length: 10 }).map((_, q) => <div key={q} style={{ width: 3, height: 3, background: q < v ? w.glow : '#26264A' }} />)}
                </div>
              ))}
            </div>
          );
        })}

        {/* footer */}
        <div style={{ position: 'absolute', left: 0, width: 270, top: 409, textAlign: 'center', fontFamily: PX, fontSize: 9, lineHeight: '12px', color: '#FCD000', textShadow: shadow }}>{page === 1 ? 'PICK YOUR CHAMPION' : 'WHO WINS IT ALL?'}</div>
        <div style={{ position: 'absolute', left: 0, width: 270, top: 423, textAlign: 'center', fontFamily: PX, fontSize: 6, lineHeight: '9px', color: '#7C7C94', textShadow: shadow }}>@daily.sensory</div>
      </div>
      <AbsoluteFill style={{ backgroundImage: 'repeating-linear-gradient(to bottom, rgba(0,0,0,0) 0px, rgba(0,0,0,0) 2px, rgba(0,0,0,0.3) 2px, rgba(0,0,0,0.3) 4px)' }} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 90% 80% at 50% 48%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.55) 100%)' }} />
    </AbsoluteFill>
  );
};
