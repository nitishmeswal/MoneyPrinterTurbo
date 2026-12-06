/* Product feature films from the real Flayel app (latest flayel-web, demo account "Beam") and the
 * real bird extension: Project Brain, Thoughts & paper ships, the Crown, Ship Score, Plan my week,
 * the dashboard, the bird, sessions, milestones, the 15-minute context dump and going cold. */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { C, Chip, Count, Cream, Eyebrow, FilmDef, Flash, Head, MONO, Night, OUTFIT, Pop, Rect, Shot, Typed, W, lerp, spr } from '../kit';
import { markAt } from '../takes';
import { RecShot, STD, TopHead, endShot, liftShot, nightHook, nightLine, stingShot } from '../parts';

const MAIN: Rect = [290, 170, 1120, 700]; // the workspace without the sidebar
const SIDE: Rect = [0, 70, 1180, 737]; // the workspace with the sidebar (Ship Score in it)
const AI: Rect = [440, 280, 1000, 625]; // Perplexity's composer, where the bird injects

// ================================================================== PROJECT BRAIN (126 BPM, 80 beats)

const BUCKETS = [
  { name: 'Vision', nick: 'The North Star', click: null as string | null },
  { name: 'Architecture', nick: 'The Blueprint', click: 'Architecture' },
  { name: 'Progress', nick: 'The Pulse', click: 'Progress' },
  { name: 'Decisions', nick: 'The Ledger', click: 'Decisions' },
  { name: 'User Feedback', nick: 'The Voice', click: 'User Feedback' },
  { name: 'Monetization', nick: 'The Engine', click: 'Monetization' }
];

const Nick: React.FC<{ t: number; n: number; name: string; nick: string }> = ({ t, n, name, nick }) => {
  const p = spr(t, 0.1, 15);
  return (
    <div style={{ position: 'absolute', left: 120, bottom: 64, display: 'flex', alignItems: 'baseline', gap: 22, opacity: Math.min(1, p * 1.5), transform: `translateY(${(1 - p) * 26}px)` }}>
      <span style={{ fontFamily: MONO, fontSize: 28, color: C.blue }}>{`0${n}`}</span>
      <span style={{ fontFamily: OUTFIT, fontWeight: 700, fontSize: 58, color: C.ink, letterSpacing: '-0.03em' }}>{name}</span>
      <span style={{ fontFamily: OUTFIT, fontWeight: 400, fontSize: 44, color: C.ink2 }}>{nick}</span>
    </div>
  );
};

const br = (l: string) => markAt('app-brain', l);

export const brainFilm: FilmDef = {
  bpm: 126,
  music: 'music/brain.wav',
  tail: 1.6,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'Your project lives in', beat: 0, size: 100 }, { text: '~forty-seven chats.~', beat: 1.5, size: 120 }, { text: 'Flayel keeps it in *six buckets.*', beat: 4.5, size: 76, gap: 34 }], 7.6, 290) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('Meet the *Project Brain.*') },
    ...BUCKETS.map((b, i) => ({
      from: 10 + i * 8,
      to: 18 + i * 8,
      name: b.name,
      render: ({ t, dur }: { t: number; dur: number }) => (
        <RecShot t={t} dur={dur} take="app-brain" from={b.click ? br(b.click) - 0.4 : 0} rate={b.click ? 0.45 : 0.25} head={i === 0 ? 'Six buckets. Each with its own *fields.*' : undefined} crop={[290, 215, 1120, 700]} push={1.03}>
          <Nick t={t} n={i + 1} name={b.name} nick={b.nick} />
          {i === 0 ? <Flash t={t} at={0} /> : null}
        </RecShot>
      )
    })),
    { from: 58, to: 72, tone: 'dark', name: 'line', render: nightLine('Every AI tool you use', 'reads from *these six.*', 3, 100, 'Vision · Architecture · Progress · Decisions · User Feedback · Monetization') },
    { from: 72, to: 80, tone: 'none', name: 'end', render: endShot('Your project, remembered in six buckets.') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, ...[10, 18, 26, 34, 42, 50].map((b) => ({ at: b, src: 'switch' as const, vol: 0.25 })), { at: 58, src: 'whoosh', vol: 0.3 }, { at: 72, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== THOUGHTS & PAPER SHIPS (124 BPM, 72 beats)

const cap = (l: string) => markAt('app-captures', l);

export const thoughtsFilm: FilmDef = {
  bpm: 124,
  music: 'music/thoughts.wav',
  tail: 1.6,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'Not every week ships code.', beat: 0, size: 100 }, { text: 'Some weeks you *only think.*', beat: 3, size: 100, gap: 26 }], 7.6) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('Thinking *counts.*') },
    { from: 10, to: 28, name: 'capture', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-captures" from={0.8} rate={0.75} head="Log a *paper ship*: decided, not built yet." crop={[290, 170, 760, 475]} push={1.03} /> },
    { from: 28, to: 40, name: 'fold', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-captures" from={cap('captured') + 0.4} rate={0.85} head="Fold it into the *brain.*" crop={[290, 450, 760, 475]} push={1.03} /> },
    { from: 40, to: 54, name: 'why', render: liftShot('app-captures', [1030, 180, 380, 320], 'Your founding thinking, *in one place.*', { scale: 1.75, dx: -330 }) },
    { from: 54, to: 64, tone: 'dark', name: 'line', render: nightLine('Ask the Crown, and paper ships', 'get *first steps.*', 3, 92) },
    { from: 64, to: 72, tone: 'none', name: 'end', render: endShot('The weeks you only think count too.') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 22, src: 'ding', vol: 0.25 }, { at: 28, src: 'whip', vol: 0.25 }, { at: 40, src: 'whip', vol: 0.25 }, { at: 54, src: 'whoosh', vol: 0.3 }, { at: 64, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== THE CROWN (120 BPM, 76 beats)

export const crownFilm: FilmDef = {
  bpm: 120,
  music: 'music/crown.wav',
  tail: 1.6,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'What if your project had', beat: 0, size: 96 }, { text: 'a *cofounder*', beat: 1.5, size: 130 }, { text: 'who ~actually read everything?~', beat: 4, size: 76, gap: 26 }], 7.6, 280) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('Meet *the Crown.*') },
    { from: 10, to: 24, name: 'read', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-crown" from={0} rate={0.9} head="It reads every bucket, every capture, every session." crop={[290, 400, 900, 562]} push={1.04} /> },
    { from: 24, to: 36, name: 'noticed', render: liftShot('app-crown', [300, 545, 580, 120], 'What Flayel *noticed.*', { scale: 1.8, dx: 200 }) },
    { from: 36, to: 46, name: 'missed', render: liftShot('app-crown', [860, 545, 545, 60], 'What you’re *missing.*', { scale: 1.9, dx: -230 }) },
    { from: 46, to: 58, name: 'todo', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-crown" from={4.6} rate={0.95} head="And what to do *this week.*" crop={[290, 120, 1110, 694]} push={1.04} /> },
    {
      from: 58, to: 68, tone: 'dark', name: 'line',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <Flash t={t} at={0} />
          <div style={{ position: 'absolute', left: 0, width: W, top: 360, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 20, padding: '0 200px' }}>
            {['Remarks', 'Missed potential', 'First steps', 'This week’s todos', 'Sharper memory', 'Ship better'].map((x, i) => (
              <Pop key={x} t={t} at={B(i * 0.6)}>
                <Chip tone="dark" size={1.5}>{x}</Chip>
              </Pop>
            ))}
          </div>
          <div style={{ position: 'absolute', left: 0, width: W, top: 640 }}>
            <Head t={t} at={B(4.5)} text="*One* read." size={110} align="center" />
          </div>
        </AbsoluteFill>
      )
    },
    { from: 68, to: 76, tone: 'none', name: 'end', render: endShot('A cofounder’s read on your project.') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'mouse-click', vol: 0.35 }, { at: 24, src: 'whip', vol: 0.25 }, { at: 36, src: 'whip', vol: 0.25 }, { at: 46, src: 'whip', vol: 0.25 }, { at: 58, src: 'whoosh', vol: 0.3 }, ...[0, 0.6, 1.2, 1.8, 2.4, 3].map((b) => ({ at: 58 + b, src: 'pop' as const, vol: 0.16 })), { at: 68, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== SHIP SCORE (132 BPM, 72 beats)

export const scoreFilm: FilmDef = {
  bpm: 132,
  music: 'music/score.wav',
  tail: 1.4,
  shots: [
    {
      from: 0, to: 8, tone: 'dark', name: 'hook',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <div style={{ position: 'absolute', left: 140, top: 230, opacity: 1 - lerp(t, B(7.6), B(7.9)) }}>
            <div style={{ fontFamily: OUTFIT, fontWeight: 800, fontSize: 320, lineHeight: 1, color: C.white, letterSpacing: '-0.05em' }}>
              <Count t={t} at={0.1} dur={B(3)} to={74} />
              <span style={{ fontSize: 110, color: C.grey, fontWeight: 600 }}>/100</span>
            </div>
          </div>
          <div style={{ position: 'absolute', left: 150, top: 640 }}>
            <Head t={t} at={B(3)} text="A score you *can’t fake.*" size={92} out={B(7.6)} />
          </div>
        </AbsoluteFill>
      )
    },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('The *Ship Score.*') },
    { from: 10, to: 28, name: 'tick', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-tasks" from={0.8} rate={0.85} head="It only moves when *real work* does." crop={SIDE} push={1.03} /> },
    { from: 28, to: 40, name: 'where', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-progress" from={0} rate={0.8} head="See exactly where it *comes from.*" crop={[290, 170, 760, 475]} push={1.03} /> },
    { from: 40, to: 52, name: 'parts', render: liftShot('app-progress', [300, 455, 520, 240], 'Memory · Sessions · Recency · Execution · Progress · *Traction*', { scale: 1.6, dx: 260 }) },
    { from: 52, to: 64, tone: 'dark', name: 'line', render: nightLine('Same work.', '*Same score.* Every time.', 2.5, 104, 'Deterministic. No vibes.') },
    { from: 64, to: 72, tone: 'none', name: 'end', render: endShot('Know how close you are to shipping.') }
  ],
  sfx: [{ at: 0.1, src: 'tick', vol: 0.2 }, { at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 13.5, src: 'ding', vol: 0.22 }, { at: 18, src: 'ding', vol: 0.22 }, { at: 28, src: 'whip', vol: 0.25 }, { at: 40, src: 'whip', vol: 0.25 }, { at: 52, src: 'whoosh', vol: 0.3 }, { at: 64, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== PLAN MY WEEK (128 BPM, 64 beats)

export const weekFilm: FilmDef = {
  bpm: 128,
  music: 'music/week.wav',
  tail: 1.4,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'Seven open todos.', beat: 0, size: 104 }, { text: 'Three projects.', beat: 1.5, size: 104 }, { text: '~One~ week.', beat: 3, size: 104 }], 7.6, 280) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('Let Flayel *lay it out.*') },
    { from: 10, to: 26, name: 'plan', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-week" from={0.4} rate={0.75} head="*Plan my week* with AI." crop={[130, 40, 1300, 812]} push={1.03} /> },
    { from: 26, to: 38, name: 'days', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-tasks" from={5.4} rate={0.9} head="Every todo lands *on a day.*" crop={[930, 160, 500, 312]} box={[400, 220, 1120, 700]} push={1.03} /> },
    { from: 38, to: 48, name: 'focus', render: liftShot('app-tasks-after', [960, 505, 430, 70], 'With a focus, and *the reason why.*', { scale: 2.1, dx: -360, dy: -110 }) },
    { from: 48, to: 56, tone: 'dark', name: 'line', render: nightLine('A plan.', 'Not a *pile.*', 2, 120) },
    { from: 56, to: 64, tone: 'none', name: 'end', render: endShot('A week planned around what ships.') }
  ],
  sfx: [{ at: 0.1, src: 'pop', vol: 0.2 }, { at: 1.5, src: 'pop', vol: 0.2 }, { at: 3, src: 'pop', vol: 0.2 }, { at: 8, src: 'whoosh', vol: 0.45 }, { at: 13, src: 'mouse-click', vol: 0.35 }, { at: 26, src: 'whip', vol: 0.25 }, { at: 38, src: 'whip', vol: 0.25 }, { at: 48, src: 'whoosh', vol: 0.3 }, { at: 56, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== DASHBOARD (124 BPM, 68 beats)

export const dashFilm: FilmDef = {
  bpm: 124,
  music: 'music/dash.wav',
  tail: 1.4,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'Three projects.', beat: 0, size: 104 }, { text: 'Four AI tools.', beat: 1.5, size: 104 }, { text: '~No idea where you left off.~', beat: 3.5, size: 80, gap: 30 }], 7.6, 280) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('One *calm* screen.') },
    { from: 10, to: 26, name: 'dash', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-dash" from={0} rate={0.95} head="Every project, at a glance." crop={[250, 60, 1190, 744]} push={1.04} /> },
    { from: 26, to: 38, name: 'card', render: liftShot('app-dashboard', [270, 395, 370, 210], 'Memory strip. Tagline. *Ship Score.*', { scale: 2.0, dx: 330 }) },
    { from: 38, to: 50, name: 'usage', render: liftShot('app-dashboard', [1016, 90, 256, 220], 'One meter for the app *and* the bird.', { scale: 2.0, dx: -380, dy: 60 }) },
    { from: 50, to: 60, tone: 'dark', name: 'line', render: nightLine('Open Flayel.', '*Know* where you are.', 2.5, 110) },
    { from: 60, to: 68, tone: 'none', name: 'end', render: endShot('All your projects. One calm place.') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 26, src: 'whip', vol: 0.25 }, { at: 38, src: 'whip', vol: 0.25 }, { at: 50, src: 'whoosh', vol: 0.3 }, { at: 60, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== THE BIRD (134 BPM, 88 beats)

export const birdFilm: FilmDef = {
  bpm: 134,
  music: 'music/bird.wav',
  tail: 1.4,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'Your project memory', beat: 0, size: 104 }, { text: 'shouldn’t live ~in one tab.~', beat: 2, size: 104 }], 7.6) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('The bird lives on *every page.*') },
    { from: 10, to: 26, name: 'insight', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="bird-insight" from={0.6} rate={0.95} head="Reading Stripe’s docs? *Ask the bird.*" crop={[560, 300, 880, 550]} push={1.04} focus={[1400, 860]} /> },
    { from: 26, to: 38, name: 'means', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="bird-insight" from={7.0} rate={0.5} head="What this page means for *your* project." crop={[1000, 640, 440, 275]} box={[480, 230, 960, 600]} push={1.02} cursor={false} /> },
    { from: 38, to: 56, name: 'inject', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="bird-inject" from={0.8} rate={0.85} head="On any AI, *inject* Beam’s whole brain." crop={AI} push={1.06} /> },
    { from: 56, to: 68, name: 'bell', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-bell" from={0.6} rate={0.8} head="And it *rings* when it catches something." crop={[880, 0, 560, 350]} box={[460, 230, 1000, 625]} push={1.03} /> },
    {
      from: 68, to: 80, tone: 'dark', name: 'line',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <Flash t={t} at={0} />
          <div style={{ position: 'absolute', left: 0, width: W, top: 330 }}>
            <Head t={t} at={0.1} text="Wherever you build," size={100} align="center" color={C.silver} />
            <Head t={t} at={B(1.5)} text="the bird is *there.*" size={100} align="center" />
          </div>
          <div style={{ position: 'absolute', left: 0, width: W, top: 680, display: 'flex', justifyContent: 'center', gap: 16 }}>
            {['ChatGPT', 'Claude', 'Gemini', 'Cursor', 'Perplexity', 'Lovable'].map((x, i) => (
              <Pop key={x} t={t} at={B(4 + i * 0.5)}>
                <Chip tone="dark" size={1.3}>{x}</Chip>
              </Pop>
            ))}
          </div>
        </AbsoluteFill>
      )
    },
    { from: 80, to: 88, tone: 'none', name: 'end', render: endShot('Add the bird to Chrome.', 'Get the bird') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 26, src: 'whip', vol: 0.25 }, { at: 38, src: 'whip', vol: 0.25 }, { at: 56, src: 'whip', vol: 0.25 }, { at: 58.5, src: 'ding', vol: 0.25 }, { at: 68, src: 'whoosh', vol: 0.3 }, ...[0, 0.5, 1, 1.5, 2, 2.5].map((b) => ({ at: 72 + b, src: 'pop' as const, vol: 0.16 })), { at: 80, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== SESSIONS (126 BPM, 68 beats)

export const sessionsFilm: FilmDef = {
  bpm: 126,
  music: 'music/sessions.wav',
  tail: 1.4,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'You had a great session in Claude.', beat: 0, size: 88 }, { text: 'Where did it ~go?~', beat: 3, size: 120, gap: 30 }], 7.6) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('Into the *log.*') },
    { from: 10, to: 26, name: 'log', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-progress" from={0} rate={0.6} head="Every chat and every update, *logged.*" crop={[840, 170, 600, 375]} box={[420, 220, 1080, 675]} push={1.03} /> },
    { from: 26, to: 40, name: 'count', render: liftShot('app-progress', [505, 235, 320, 62], '10 sessions. 6 updates. *Nothing re-explained.*', { scale: 2.4, dx: 120 }) },
    { from: 40, to: 50, name: 'pickup', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-overview" from={0.2} rate={0.8} head="The last session is where you *pick up.*" crop={[290, 170, 640, 400]} push={1.03} /> },
    { from: 50, to: 60, tone: 'dark', name: 'line', render: nightLine('Claude · Cursor · ChatGPT · Gemini', '*One* log.', 3, 84) },
    { from: 60, to: 68, tone: 'none', name: 'end', render: endShot('Every session, remembered.') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 26, src: 'whip', vol: 0.25 }, { at: 40, src: 'whip', vol: 0.25 }, { at: 50, src: 'whoosh', vol: 0.3 }, { at: 60, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== MILESTONES (130 BPM, 64 beats)

export const milestonesFilm: FilmDef = {
  bpm: 130,
  music: 'music/milestones.wav',
  tail: 1.4,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'First paying user.', beat: 0, size: 104 }, { text: '₹10k MRR.', beat: 1.5, size: 104 }, { text: '~Did anyone notice?~', beat: 3.5, size: 104 }], 7.6, 270) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('*Mark* it.') },
    { from: 10, to: 26, name: 'record', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-milestones" from={0.6} rate={0.8} head="Record the win, *the day it happens.*" crop={[290, 160, 1130, 706]} push={1.04} /> },
    { from: 26, to: 36, name: 'list', render: liftShot('app-milestones-after', [755, 180, 650, 440], 'Every milestone, *dated.*', { scale: 1.4, dx: -330 }) },
    { from: 36, to: 48, tone: 'dark', name: 'count', render: nightLine('Day 12: first paying user.', 'Day 41: *₹10,000 MRR.*', 3, 92, 'Proof you’re moving, in your own Project Brain.') },
    { from: 48, to: 56, tone: 'dark', name: 'line', render: nightLine('Ship it.', '*Mark it.*', 2, 130) },
    { from: 56, to: 64, tone: 'none', name: 'end', render: endShot('Every win, on the record.') }
  ],
  sfx: [{ at: 0.1, src: 'pop', vol: 0.2 }, { at: 1.5, src: 'pop', vol: 0.2 }, { at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 17, src: 'ding', vol: 0.3 }, { at: 26, src: 'whip', vol: 0.25 }, { at: 36, src: 'whoosh', vol: 0.3 }, { at: 48, src: 'whoosh', vol: 0.3 }, { at: 56, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== THE 15-MINUTE CONTEXT DUMP (118 BPM, 84 beats)

const DUMP =
  'Okay, context first. I’m building Beam: invoices that chase themselves, for freelancers and small agencies. Stack is Next.js, Supabase, Stripe and Claude. We’re in beta, 23 paying. Last week I built the Stripe webhook, and tone matching is half done. We decided email first, WhatsApp later, because most clients pay from the email link. Pricing is ₹799 solo and ₹2,499 for agencies. What I need today is the 3-step reminder schedule, and remember the Inngest cron limit I hit, and';

/** A builder typing the same context into a chat box, while a stopwatch runs. */
const Dump: React.FC<{ t: number; B: (n: number) => number }> = ({ t, B }) => {
  const secs = lerp(t, 0, B(22), 0, 15 * 60 - 8, (x) => x * x * 0.4 + x * 0.6);
  const mm = String(Math.floor(secs / 60)).padStart(2, '0');
  const ss = String(Math.floor(secs % 60)).padStart(2, '0');
  return (
    <>
      <div style={{ position: 'absolute', left: 140, top: 150 }}>
        <Head t={t} at={0.1} text="Every new AI chat:" size={72} color={C.silver} out={B(23.4)} />
      </div>
      <div style={{ position: 'absolute', right: 140, top: 136, textAlign: 'right', opacity: 1 - lerp(t, B(23.4), B(23.8)) }}>
        <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 120, color: secs > 600 ? C.orange : C.white, fontVariantNumeric: 'tabular-nums' }}>
          {mm}:{ss}
        </div>
      </div>
      <div style={{ position: 'absolute', left: 140, top: 330, width: 1640, padding: '40px 48px', borderRadius: 26, background: 'rgba(255,255,255,0.06)', border: '1px solid rgba(255,255,255,0.12)', opacity: 1 - lerp(t, B(23.4), B(23.8)) }}>
        <div style={{ fontFamily: OUTFIT, fontSize: 40, lineHeight: 1.45, color: C.silver }}>
          <Typed t={t} at={0.4} text={DUMP} cps={46} />
        </div>
      </div>
      <div style={{ position: 'absolute', left: 0, width: W, top: 900 }}>
        <Head t={t} at={B(14)} text="*Fifteen minutes* of the same context. Again." size={58} align="center" out={B(23.4)} />
      </div>
    </>
  );
};

export const dumpFilm: FilmDef = {
  bpm: 118,
  music: 'music/dump.wav',
  tail: 1.6,
  shots: [
    { from: 0, to: 24, tone: 'dark', name: 'dump', render: ({ t, B }) => <AbsoluteFill><Night t={t} /><Dump t={t} B={B} /></AbsoluteFill> },
    { from: 24, to: 26, tone: 'none', name: 'sting', render: stingShot('Or *one click.*') },
    {
      from: 26, to: 44, name: 'inject',
      render: ({ t, dur }) => (
        <RecShot t={t} dur={dur} take="bird-inject" from={0.9} rate={0.75} head="The bird drops in Beam’s *whole brain.*" crop={AI} push={1.06}>
          <div style={{ position: 'absolute', right: 110, top: 64 }}>
            <Pop t={t} at={3.2}>
              <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 60, color: C.blue, fontVariantNumeric: 'tabular-nums' }}>00:01</div>
            </Pop>
          </div>
        </RecShot>
      )
    },
    { from: 44, to: 56, name: 'what', render: liftShot('bird-injected', [500, 340, 660, 300], 'Stage. Stack. Last session. *Next action.*', { scale: 1.5 }) },
    {
      from: 56, to: 66, tone: 'dark', name: 'math',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <Flash t={t} at={0} />
          <div style={{ position: 'absolute', left: 0, width: W, top: 330 }}>
            <Head t={t} at={0.1} text="Four new chats a day?" size={92} align="center" color={C.silver} />
            <div style={{ height: 24 }} />
            <Head t={t} at={B(2.5)} text="That’s *an hour* back. Every day." size={104} align="center" />
          </div>
        </AbsoluteFill>
      )
    },
    { from: 66, to: 76, tone: 'dark', name: 'line', render: nightLine('Your AI tools forget.', '*Flayel* remembers.', 3, 110) },
    { from: 76, to: 84, tone: 'none', name: 'end', render: endShot('Stop re-explaining your project.') }
  ],
  sfx: [{ at: 0.5, src: 'key', vol: 0.18 }, { at: 4, src: 'key', vol: 0.15 }, { at: 8, src: 'key', vol: 0.15 }, { at: 12, src: 'key', vol: 0.15 }, { at: 16, src: 'key', vol: 0.15 }, { at: 20, src: 'key', vol: 0.15 }, { at: 24, src: 'whoosh', vol: 0.45 }, { at: 26, src: 'whip', vol: 0.25 }, { at: 32, src: 'ding', vol: 0.3 }, { at: 44, src: 'whip', vol: 0.25 }, { at: 56, src: 'whoosh', vol: 0.3 }, { at: 66, src: 'whoosh', vol: 0.3 }, { at: 76, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== GOING COLD (122 BPM, 76 beats)

export const coldFilm: FilmDef = {
  bpm: 122,
  music: 'music/cold.wav',
  tail: 1.6,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'Projects don’t die loudly.', beat: 0, size: 100 }, { text: 'They go ~quiet.~', beat: 3, size: 140, gap: 26 }], 7.6) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('Flayel *notices.*') },
    { from: 10, to: 24, name: 'dash', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-dash" from={0.3} rate={0.9} head="It tells you when one is *going cold.*" crop={[250, 300, 1190, 744]} push={1.04} /> },
    { from: 24, to: 36, name: 'cold', render: liftShot('app-dashboard', [270, 333, 1137, 42], 'Indie Tribe Hub. *Nine days* quiet.', { scale: 1.12, dy: -60 }) },
    { from: 36, to: 52, name: 'pickup', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="app-overview" from={0} rate={0.85} head="Open it, and *pick up here.*" crop={[290, 170, 640, 400]} push={1.03} /> },
    { from: 52, to: 60, name: 'card', render: liftShot('app-overview', [300, 180, 615, 195], 'Last session. Next action. *One card.*', { scale: 1.6 }) },
    { from: 60, to: 68, tone: 'dark', name: 'line', render: nightLine('Come back in nine days. Or ninety.', 'It *remembers.*', 3, 88) },
    { from: 68, to: 76, tone: 'none', name: 'end', render: endShot('No project goes quiet on you again.') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 24, src: 'whip', vol: 0.25 }, { at: 36, src: 'whip', vol: 0.25 }, { at: 41.5, src: 'mouse-click', vol: 0.35 }, { at: 52, src: 'whip', vol: 0.25 }, { at: 60, src: 'whoosh', vol: 0.3 }, { at: 68, src: 'page-turn', vol: 0.3 }]
};

export { Cream, Eyebrow, Shot, STD, TopHead };
