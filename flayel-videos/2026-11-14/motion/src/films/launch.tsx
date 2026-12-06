/* The three launch films: Teaser (20 s), Meet Flayel (intro, 46 s) and the flagship (Hero, 56 s).
 * Every product moment is a real recording: the voice take on flayel.com, the real bird injecting
 * Beam's context into Perplexity, the app's Crown, tasks and dashboard. */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { BirdSting, C, Card, Check, EndCard, Eyebrow, FilmDef, Flash, Head, MONO, Night, OUTFIT, Pop, Rec, Shot, Swap, lerp, spr } from '../kit';
import { ChipStack, Chapter, HookLines, RecShot, STD, TopHead } from '../parts';

// ================================================================== TEASER (132 BPM, 44 beats)

/** "New chat." buttons cascading: every AI tool starting from zero. */
const NewChats: React.FC<{ t: number; at: number; step: number; out: number }> = ({ t, at, step, out }) => {
  const tools = ['Claude', 'ChatGPT', 'Cursor', 'Gemini'];
  const q = lerp(t, out, out + 0.35);
  return (
    <div style={{ position: 'absolute', left: 1080, top: 260, display: 'flex', flexDirection: 'column', gap: 26, opacity: 1 - q }}>
      {tools.map((tool, i) => {
        const p = spr(t, at + i * step, 14, 0.7, 170);
        if (t < at + i * step) return null;
        return (
          <div key={tool} style={{ display: 'flex', alignItems: 'center', gap: 22, transform: `translateX(${(1 - p) * 120}px) rotate(${(i % 2 ? 1 : -1) * 1.5}deg)`, opacity: Math.min(1, p * 1.5) }}>
            <div style={{ width: 540, padding: '24px 30px', borderRadius: 18, background: 'rgba(255,255,255,0.06)', border: '1px solid rgba(255,255,255,0.12)', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
              <span style={{ fontFamily: OUTFIT, fontWeight: 600, fontSize: 40, color: C.silver }}>+ New chat</span>
              <span style={{ fontFamily: MONO, fontSize: 22, color: 'rgba(220,226,236,0.55)', letterSpacing: '0.12em' }}>{tool.toUpperCase()}</span>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const teaserFilm: FilmDef = {
  bpm: 132,
  music: 'music/teaser.wav',
  tail: 1.4,
  shots: [
    {
      from: 0, to: 8, tone: 'dark', name: 'hook',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <HookLines t={t} lines={[{ text: 'Your AI tools', at: 0.1, out: B(7.5) }, { text: '*forget.*', at: B(1), out: B(7.5), size: 150 }, { text: '~Every chat starts from zero.~', at: B(4.5), out: B(7.5), size: 54, gap: 40 }]} />
          <NewChats t={t} at={B(2)} step={B(0.5)} out={B(7.5)} />
        </AbsoluteFill>
      )
    },
    {
      from: 8, to: 10, tone: 'none', name: 'sting',
      render: ({ t }) => (
        <AbsoluteFill>
          <Night t={t} glow={1.4} />
          <div style={{ position: 'absolute', left: 0, width: 1920, top: 820, display: 'flex', justifyContent: 'center' }}>
            <Head t={t} at={0.35} text="Flayel *remembers.*" size={84} align="center" />
          </div>
          <BirdSting t={t} at={0} />
        </AbsoluteFill>
      )
    },
    { from: 10, to: 14, name: 'speak', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="live-voice" from={1.2} rate={2.2} head="Say it *once.*" crop={[140, 150, 1160, 725]} push={1.07} focus={[760, 560]}><Flash t={t} at={0} /></RecShot> },
    { from: 14, to: 18, name: 'brain', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="live-steps" from={22.6} rate={1.4} head="Flayel builds the *brain.*" crop={[150, 120, 760, 475]} push={1.06} /> },
    {
      from: 18, to: 22, name: 'inject',
      render: ({ t, dur }) => <RecShot t={t} dur={dur} take="bird-inject" from={2.6} rate={1.1} head="Every AI *knows* your project." crop={[470, 300, 720, 450]} push={1.06} />
    },
    { from: 22, to: 26, name: 'crown', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-crown" from={0.3} rate={1.3} head="It thinks *with* you." crop={[290, 400, 900, 562]} push={1.06} /> },
    { from: 26, to: 30, name: 'ship', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-tasks" from={1.2} rate={1.35} head="And you *ship.*" crop={[290, 170, 900, 562]} push={1.06} /> },
    {
      from: 30, to: 36, tone: 'dark', name: 'line',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <Flash t={t} at={0} />
          <div style={{ position: 'absolute', left: 0, width: 1920, top: 440 }}>
            <Swap t={t} at={0.1} swapAt={B(3)} from="Your AI tools ~forget.~" to="*Flayel* remembers." size={110} align="center" />
          </div>
        </AbsoluteFill>
      )
    },
    { from: 36, to: 44, tone: 'none', name: 'end', render: ({ t }) => <EndCard t={t} line="Project memory for AI builders." /> }
  ],
  sfx: [
    { at: 2, src: 'pop', vol: 0.2 }, { at: 2.5, src: 'pop', vol: 0.2 }, { at: 3, src: 'pop', vol: 0.2 }, { at: 3.5, src: 'pop', vol: 0.2 },
    { at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.3 }, { at: 14, src: 'whip', vol: 0.25 }, { at: 18, src: 'whip', vol: 0.25 },
    { at: 22, src: 'whip', vol: 0.25 }, { at: 26, src: 'whip', vol: 0.25 }, { at: 30, src: 'whoosh', vol: 0.3 }, { at: 36, src: 'page-turn', vol: 0.3 }
  ]
};

// ================================================================== MEET FLAYEL (intro, 124 BPM, 96 beats)

const LOOPS: { n: string; title: string; head: string; take: string; from: number; rate: number; focus: [number, number]; crop: [number, number, number, number] }[] = [
  { n: '01', title: 'Capture', head: 'Say what you’re *building.*', take: 'live-voice', from: 1.0, rate: 1.45, focus: [700, 560], crop: [140, 150, 1160, 725] },
  { n: '02', title: 'Remember', head: 'Six buckets every AI *reads.*', take: 'app-brain', from: 1.0, rate: 1.55, focus: [960, 520], crop: [290, 215, 1120, 700] },
  { n: '03', title: 'Restore', head: 'Inject it into *any* AI.', take: 'bird-inject', from: 0.8, rate: 1.0, focus: [960, 560], crop: [440, 280, 1000, 625] },
  { n: '04', title: 'Think', head: 'The Crown reads it *all.*', take: 'app-crown', from: 0.2, rate: 1.15, focus: [960, 640], crop: [290, 400, 900, 562] },
  { n: '05', title: 'Ship', head: 'Real work moves the *score.*', take: 'app-tasks', from: 1.0, rate: 1.15, focus: [860, 520], crop: [0, 90, 1180, 737] }
];

export const introFilm: FilmDef = {
  bpm: 124,
  music: 'music/intro.wav',
  tail: 1.6,
  shots: [
    {
      from: 0, to: 12, tone: 'dark', name: 'hook',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <HookLines t={t} top={300} lines={[{ text: 'You build with', at: 0.1, out: B(11.4), size: 104 }, { text: '*Claude, ChatGPT, Cursor.*', at: B(1), out: B(11.4), size: 104 }, { text: 'Every one of them ~forgets~', at: B(5), out: B(11.4), size: 76, gap: 50 }, { text: 'what you’re building.', at: B(6.5), out: B(11.4), size: 76 }]} />
        </AbsoluteFill>
      )
    },
    {
      from: 12, to: 18, tone: 'none', name: 'meet',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} glow={1.3} />
          <div style={{ position: 'absolute', left: 0, width: 1920, top: 400 }}>
            <Head t={t} at={0.4} text="Meet *Flayel.*" size={150} align="center" />
            <div style={{ height: 30 }} />
            <Head t={t} at={B(2.5)} text="The memory under every AI tool you use." size={46} weight={500} align="center" color={C.silver} />
          </div>
          <BirdSting t={t} at={0} />
        </AbsoluteFill>
      )
    },
    ...LOOPS.map((l, i) => ({
      from: 18 + i * 14,
      to: 32 + i * 14,
      name: l.title.toLowerCase(),
      render: ({ t, dur }: { t: number; dur: number }) => (
        <RecShot t={t} dur={dur} take={l.take} from={l.from} rate={l.rate} head={l.head} crop={l.crop} push={1.05} focus={l.focus}>
          <Chapter t={t} at={0.15} n={l.n} title={l.title} />
          {i === 0 ? <Flash t={t} at={0} /> : null}
        </RecShot>
      )
    })),
    { from: 88, to: 96, tone: 'none', name: 'end', render: ({ t }) => <EndCard t={t} line="Your AI tools forget. Flayel remembers." /> }
  ],
  sfx: [
    { at: 12, src: 'whoosh', vol: 0.45 }, { at: 18, src: 'whip', vol: 0.3 }, { at: 32, src: 'whip', vol: 0.3 }, { at: 46, src: 'whip', vol: 0.3 },
    { at: 60, src: 'whip', vol: 0.3 }, { at: 74, src: 'whip', vol: 0.3 }, { at: 88, src: 'page-turn', vol: 0.3 }
  ]
};

// ================================================================== THE FLAGSHIP (hero, 128 BPM, 120 beats)

export const heroFilm: FilmDef = {
  bpm: 128,
  music: 'music/hero.wav',
  tail: 1.6,
  shots: [
    {
      from: 0, to: 8, tone: 'dark', name: 'monday',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <div style={{ position: 'absolute', left: 140, top: 300 }}>
            <Eyebrow color={C.blueSoft} size={1.3} style={{ opacity: lerp(t, 0, 0.4) }}>Monday · 9:04 AM</Eyebrow>
            <div style={{ height: 36 }} />
            <Swap t={t} at={0.25} swapAt={B(3.5)} from="New chat." to={'Explain the whole\nproject. ~Again.~'} size={128} out={B(7.6)} />
          </div>
        </AbsoluteFill>
      )
    },
    {
      from: 8, to: 14, tone: 'dark', name: 'blank-ai',
      render: ({ t, B }) => {
        const p = spr(t, 0, 18, 0.9);
        return (
          <AbsoluteFill>
            <Night t={t} />
            <div style={{ opacity: Math.min(1, p * 1.5) }}>
              <Card x={760} y={190} w={1040} h={650} ry={-12 * (1 - lerp(t, 0, B(5)))} rx={4} rz={-1}>
                <Shot name="bird-ai-empty" box={[0, 0, 1040, 650]} radius={0} shadow="none" />
              </Card>
            </div>
            <div style={{ position: 'absolute', left: 140, top: 380, width: 600 }}>
              <Head t={t} at={0.2} text={'Your AI knows\n~nothing~ about\nyour project.'} size={86} out={B(5.6)} />
            </div>
          </AbsoluteFill>
        );
      }
    },
    {
      from: 14, to: 17, tone: 'none', name: 'sting',
      render: ({ t }) => (
        <AbsoluteFill>
          <Night t={t} glow={1.4} />
          <div style={{ position: 'absolute', left: 0, width: 1920, top: 830 }}>
            <Head t={t} at={0.4} text="Unless it remembers *for* you." size={66} align="center" />
          </div>
          <BirdSting t={t} at={0} />
        </AbsoluteFill>
      )
    },
    {
      from: 17, to: 33, name: 'voice',
      render: ({ t, dur, B }) => (
        <RecShot t={t} dur={dur} take="live-voice" from={1.0} rate={1.45} head="Speak your project. *Flayel takes notes.*" crop={[140, 150, 1160, 725]} push={1.05} focus={[1000, 520]}>
          <Flash t={t} at={0} />
          <ChipStack t={t} x={1630} y={330} size={1.05} out={B(15)} items={[
            { at: B(4), tone: 'green', node: <><Check size={24} /> Beam</> },
            { at: B(6), tone: 'green', node: <><Check size={24} /> Beta</> },
            { at: B(8), tone: 'blue', node: 'For: freelancers' },
            { at: B(10), tone: 'blue', node: 'Stack: Next.js' }
          ]} />
        </RecShot>
      )
    },
    { from: 33, to: 45, name: 'brain', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="live-steps" from={22.6} rate={1.0} head="A minute later, Beam has a *brain.*" crop={[150, 120, 1150, 719]} push={1.05} /> },
    {
      from: 45, to: 59, name: 'inject',
      render: ({ t, dur }) => <RecShot t={t} dur={dur} take="bird-inject" from={0.9} rate={1.0} head="One click. Your AI *knows* Beam." crop={[440, 280, 1000, 625]} push={1.1} focus={[960, 560]} />
    },
    { from: 59, to: 71, name: 'crown', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-crown" from={0.2} rate={1.25} head="Then it reads Beam like a *cofounder.*" crop={[290, 400, 900, 562]} push={1.06} /> },
    { from: 71, to: 83, name: 'ship', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-tasks" from={1.0} rate={1.2} head="Tick a task. The *Ship Score* moves." crop={[0, 90, 1180, 737]} push={1.04} /> },
    { from: 83, to: 95, name: 'dash', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-dash" from={0} rate={1.15} head="Every project. *Nothing* goes cold." crop={[250, 60, 1190, 744]} push={1.05} /> },
    {
      from: 95, to: 110, tone: 'dark', name: 'line',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <Flash t={t} at={0} />
          <div style={{ position: 'absolute', left: 0, width: 1920, top: 400 }}>
            <Head t={t} at={0.15} text="Your AI tools forget." size={112} align="center" color={C.silver} />
            <div style={{ height: 22 }} />
            <Head t={t} at={B(3)} text="*Flayel* remembers." size={112} align="center" />
            <div style={{ height: 40 }} />
            <Head t={t} at={B(7)} text="Capture · Remember · Restore · Think · Ship" size={40} weight={500} align="center" color={C.grey} />
          </div>
        </AbsoluteFill>
      )
    },
    { from: 110, to: 120, tone: 'none', name: 'end', render: ({ t }) => <EndCard t={t} line="Free to start. Your first brain takes a minute." /> }
  ],
  sfx: [
    { at: 0.5, src: 'key', vol: 0.25 }, { at: 3.5, src: 'whoosh', vol: 0.25 }, { at: 14, src: 'whoosh', vol: 0.45 }, { at: 17, src: 'whip', vol: 0.3 },
    { at: 21, src: 'pop', vol: 0.2 }, { at: 23, src: 'pop', vol: 0.2 }, { at: 25, src: 'pop', vol: 0.2 }, { at: 27, src: 'pop', vol: 0.2 },
    { at: 33, src: 'whip', vol: 0.3 }, { at: 45, src: 'whip', vol: 0.3 }, { at: 59, src: 'whip', vol: 0.3 }, { at: 71, src: 'whip', vol: 0.3 },
    { at: 83, src: 'whip', vol: 0.3 }, { at: 95, src: 'whoosh', vol: 0.3 }, { at: 110, src: 'page-turn', vol: 0.3 }
  ]
};
