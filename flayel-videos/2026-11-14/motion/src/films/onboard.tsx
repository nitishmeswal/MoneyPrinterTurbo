/* Onboarding feature films, all recorded on the live flayel.com as a signed-out visitor:
 * Speak your project (voice), Draft cards, Your brain in five steps, Memory personalities, Momentum,
 * and One brain · five formats (the landing page's live context builder + the bird injecting). */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { C, Check, Chip, Cream, FilmDef, Flash, Head, MONO, Night, OUTFIT, Pop, Rect, Shot, W, lerp, spr } from '../kit';
import { markAt } from '../takes';
import { ChipStack, RecShot, STD, TopHead, endShot, liftShot, nightHook, nightLine, stingShot } from '../parts';

const ONB: Rect = [140, 150, 1160, 725]; // the voice modal: mic + notes
const COL: Rect = [150, 110, 760, 475]; // the onboarding step column
const WIDE: Rect = [150, 70, 1150, 719]; // step column + brain panel

// ================================================================== SPEAK YOUR PROJECT (126 BPM, 72 beats)

/** The orange mic from the real app, breathing. */
const Mic: React.FC<{ t: number; at: number; out: number }> = ({ t, at, out }) => {
  const p = spr(t, at, 12, 0.8);
  const q = lerp(t, out, out + 0.3);
  const breathe = 1 + Math.sin(t * 5) * 0.04;
  return (
    <div style={{ position: 'absolute', left: 1320, top: 330, width: 340, height: 340, opacity: Math.min(1, p * 1.4) * (1 - q), transform: `scale(${(0.6 + 0.4 * p) * breathe})` }}>
      <div style={{ position: 'absolute', inset: -90, borderRadius: '50%', background: 'radial-gradient(circle, rgba(226,115,58,0.45) 0%, rgba(29,111,224,0.2) 45%, transparent 70%)' }} />
      <div style={{ position: 'absolute', inset: 0, borderRadius: '50%', background: C.orange, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 30px 80px rgba(226,115,58,0.45)' }}>
        <svg width={130} height={130} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
          <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z" />
          <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
          <line x1="12" x2="12" y1="19" y2="22" />
        </svg>
      </div>
    </div>
  );
};

const v = (l: string) => markAt('live-voice', l);

export const voiceFilm: FilmDef = {
  bpm: 126,
  music: 'music/voice.wav',
  tail: 1.6,
  shots: [
    {
      from: 0, to: 8, tone: 'dark', name: 'hook',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <HookTwo t={t} B={B} a="Typing your project" b="into a form ~again?~" c="Rather *talk.*" />
          <Mic t={t} at={B(4)} out={B(7.6)} />
        </AbsoluteFill>
      )
    },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('Just *say* it.') },
    {
      from: 10, to: 20, name: 'speak',
      render: ({ t, dur }) => <RecShot t={t} dur={dur} take="live-voice" from={1.0} rate={1.4} head="Say it like you’d tell a *friend.*" crop={ONB} push={1.05} focus={[700, 560]}><Flash t={t} at={0} /></RecShot>
    },
    {
      from: 20, to: 30, name: 'notes',
      render: ({ t, dur }) => <RecShot t={t} dur={dur} take="live-voice" from={7.7} rate={1.5} head="Flayel takes the *notes* as you speak." crop={[690, 240, 600, 375]} push={1.04} />
    },
    {
      from: 30, to: 40, name: 'writes',
      render: ({ t, dur, B }) => (
        <RecShot t={t} dur={dur} take="live-voice" from={v('done') - 1.6} rate={1.15} head="Then it *writes it down.*" crop={ONB} push={1.05}>
          <ChipStack t={t} x={1640} y={360} out={B(9.5)} items={[{ at: B(5), tone: 'green', node: <><Check size={24} /> Got it</> }]} />
        </RecShot>
      )
    },
    { from: 40, to: 50, name: 'filled', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="live-voice" from={v('use') - 1.3} rate={1.0} head="Every step, *already filled.*" crop={WIDE} push={1.05} /> },
    {
      from: 50, to: 64, tone: 'dark', name: 'line',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <Flash t={t} at={0} />
          <div style={{ position: 'absolute', left: 0, width: W, top: 330 }}>
            <Head t={t} at={0.1} text="Twenty seconds of talking." size={96} align="center" color={C.silver} />
            <div style={{ height: 18 }} />
            <Head t={t} at={B(2.5)} text="*Zero* forms." size={96} align="center" />
          </div>
          <div style={{ position: 'absolute', left: 0, width: W, top: 690, display: 'flex', justifyContent: 'center', gap: 18 }}>
            {['Name', 'Stage', 'Who it’s for', 'Stack', 'What’s next'].map((x, i) => (
              <Pop key={x} t={t} at={B(5 + i * 0.75)}>
                <Chip tone="dark" size={1.25}><Check size={24} color={C.blueSoft} /> {x}</Chip>
              </Pop>
            ))}
          </div>
        </AbsoluteFill>
      )
    },
    { from: 64, to: 72, tone: 'none', name: 'end', render: endShot('Speak your project. It takes a minute.', 'Try it at flayel.com') }
  ],
  sfx: [{ at: 4, src: 'pop', vol: 0.25 }, { at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'mouse-click', vol: 0.4 }, { at: 20, src: 'whip', vol: 0.25 }, { at: 30, src: 'whip', vol: 0.25 }, { at: 35, src: 'ding', vol: 0.25 }, { at: 40, src: 'whip', vol: 0.25 }, { at: 50, src: 'whoosh', vol: 0.3 }, { at: 55, src: 'pop', vol: 0.18 }, { at: 55.75, src: 'pop', vol: 0.18 }, { at: 56.5, src: 'pop', vol: 0.18 }, { at: 57.25, src: 'pop', vol: 0.18 }, { at: 58, src: 'pop', vol: 0.18 }, { at: 64, src: 'page-turn', vol: 0.3 }]
};

/** Two hook lines and a third that lands after a beat. */
const HookTwo: React.FC<{ t: number; B: (n: number) => number; a: string; b: string; c: string }> = ({ t, B, a, b, c }) => (
  <div style={{ position: 'absolute', left: 140, top: 300 }}>
    <Head t={t} at={0.1} text={a} size={100} out={B(7.6)} />
    <Head t={t} at={B(1)} text={b} size={100} out={B(7.6)} />
    <div style={{ height: 40 }} />
    <Head t={t} at={B(4)} text={c} size={128} out={B(7.6)} />
  </div>
);

// ================================================================== DRAFT CARDS (134 BPM, 64 beats)

/** A big "n draft ideas" counter that ticks on the real card moments. */
const CardCount: React.FC<{ t: number; at: number[] }> = ({ t, at }) => {
  const n = at.filter((a) => t >= a).length;
  const pop = at.reduce((s, a) => (t >= a && t < a + 0.5 ? spr(t, a, 9, 0.6, 220) : s), 1);
  return (
    <div style={{ position: 'absolute', right: 90, top: 330, textAlign: 'right' }}>
      <div style={{ fontFamily: OUTFIT, fontWeight: 800, fontSize: 200, lineHeight: 1, color: C.blue, transform: `scale(${0.9 + 0.1 * pop})`, transformOrigin: '100% 50%' }}>{n}</div>
      <div style={{ fontFamily: MONO, fontSize: 22, letterSpacing: '0.18em', color: C.ink2 }}>{n === 1 ? 'DRAFT IDEA' : 'DRAFT IDEAS'}</div>
    </div>
  );
};

const card = (l: string) => markAt('live-cards', l);

export const cardsFilm: FilmDef = {
  bpm: 134,
  music: 'music/cards.wav',
  tail: 1.4,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'You don’t have *one* idea.', beat: 0, size: 104 }, { text: 'You have ~five half-started~ ones.', beat: 3, size: 84, gap: 30 }], 7.6) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('Flayel keeps *every one.*') },
    {
      from: 10, to: 26, name: 'cards',
      render: ({ t, dur }) => {
        const from = 0.6;
        return (
          <RecShot t={t} dur={dur} take="live-cards" from={from} rate={1.0} head="Every idea becomes a *card.*" crop={[150, 80, 980, 612]} box={[240, 210, 1220, 762]} push={1.03}>
            <CardCount t={t} at={[0, card('card2') - from]} />
            <Flash t={t} at={0} />
          </RecShot>
        );
      }
    },
    {
      from: 26, to: 38, name: 'stack',
      render: ({ t, dur }) => {
        const from = 7.8;
        return (
          <RecShot t={t} dur={dur} take="live-cards" from={from} rate={1.1} head="Start another. *Switch* any time." crop={[150, 80, 980, 612]} box={[240, 210, 1220, 762]} push={1.03}>
            <CardCount t={t} at={[-2, -1, (card('card3') - from) / 1.1]} />
          </RecShot>
        );
      }
    },
    { from: 38, to: 48, name: 'safe', render: liftShot('live-cards', [165, 105, 705, 195], 'Kept safe on this device.', { scale: 1.45, dy: -30 }) },
    {
      from: 48, to: 56, tone: 'dark', name: 'line',
      render: nightLine('Sign up, and every card', '*moves into your account.*', 2.5, 92, 'Nothing you start gets lost.')
    },
    { from: 56, to: 64, tone: 'none', name: 'end', render: endShot('Every idea gets a card.') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 21, src: 'pop', vol: 0.25 }, { at: 26, src: 'whip', vol: 0.25 }, { at: 36, src: 'pop', vol: 0.25 }, { at: 38, src: 'whip', vol: 0.25 }, { at: 48, src: 'whoosh', vol: 0.3 }, { at: 56, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== YOUR BRAIN IN FIVE STEPS (128 BPM, 88 beats)

const STEPS = ['Project', 'Memory', 'Personality', 'Momentum', 'Your brain'];

/** The five-step rail along the bottom, lit up to `at`. */
const Rail: React.FC<{ t: number; active: number }> = ({ t, active }) => (
  <div style={{ position: 'absolute', left: 0, width: W, bottom: 34, display: 'flex', justifyContent: 'center', gap: 14, opacity: lerp(t, 0, 0.3) }}>
    {STEPS.map((s, i) => (
      <div key={s} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '10px 20px', borderRadius: 999, background: i === active ? C.blue : i < active ? C.blue50 : 'rgba(19,35,59,0.06)', color: i === active ? '#fff' : i < active ? C.blue : C.ink2, fontFamily: OUTFIT, fontWeight: 600, fontSize: 24 }}>
        <span style={{ fontFamily: MONO, fontSize: 18 }}>{i < active ? '✓' : `0${i + 1}`}</span>
        {s}
      </div>
    ))}
  </div>
);

const st = (l: string) => markAt('live-steps', l);
const stepShot = (i: number, head: string, from: number, crop: Rect, rate = 1) => ({ t, dur }: { t: number; dur: number }) => (
  <RecShot t={t} dur={dur} take="live-steps" from={from} rate={rate} head={head} crop={crop} box={[300, 200, 1320, 825]} push={1.03}>
    <Rail t={t} active={i} />
  </RecShot>
);

export const stepsFilm: FilmDef = {
  bpm: 128,
  music: 'music/steps.wav',
  tail: 1.6,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightLine('Setting up a project tool', 'takes ~an afternoon.~', 3.5, 100) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('This one takes *a minute.*') },
    { from: 10, to: 16, name: 'project', render: stepShot(0, '*01* · What you’re building', 0, COL) },
    { from: 16, to: 32, name: 'memory', render: stepShot(1, '*02* · The first three buckets', st('memory') - 0.4, COL) },
    { from: 32, to: 44, name: 'personality', render: stepShot(2, '*03* · How Flayel should think', st('personality') - 0.2, COL) },
    { from: 44, to: 56, name: 'momentum', render: stepShot(3, '*04* · What to aim for next', st('momentum') - 0.1, COL) },
    { from: 56, to: 70, name: 'brain', render: stepShot(4, '*05* · Beam’s brain is ready', st('brain') - 0.3, WIDE) },
    { from: 70, to: 80, tone: 'dark', name: 'line', render: nightLine('Five steps. *One minute.*', undefined, 3, 104, 'No account needed until you save.') },
    { from: 80, to: 88, tone: 'none', name: 'end', render: endShot('Build your Project Brain in a minute.') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 16, src: 'switch', vol: 0.3 }, { at: 32, src: 'switch', vol: 0.3 }, { at: 44, src: 'switch', vol: 0.3 }, { at: 56, src: 'ding', vol: 0.3 }, { at: 70, src: 'whoosh', vol: 0.3 }, { at: 80, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== MEMORY PERSONALITIES (122 BPM, 72 beats)

// the six personalities exactly as flayel.com serves them (GET /v1/public/personalities)
const PERSONAS = [
  { name: 'The Launcher', who: 'Solo builders who want paying users fast', tier: 'Free' },
  { name: 'The Explorer', who: 'Side projects, building because it’s fun', tier: 'Free' },
  { name: 'The Grower', who: 'Businesses paid for by their customers', tier: 'Pro' },
  { name: 'The Scaler', who: 'Startups going after a big market', tier: 'Pro' },
  { name: 'The Artisan', who: 'Products that win on quality and care', tier: 'Max' },
  { name: 'The Operator', who: 'Agencies turning client work into product', tier: 'Max' }
];

const PersonaGrid: React.FC<{ t: number; B: (n: number) => number }> = ({ t, B }) => (
  <div style={{ position: 'absolute', left: 190, top: 250, width: 1540, display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 26 }}>
    {PERSONAS.map((p, i) => {
      const a = B(1 + i * 0.75);
      const s = spr(t, a, 15, 0.8);
      const chosen = i === 0 && t > B(10);
      const c = spr(t, B(10), 12, 0.7);
      return (
        <div key={p.name} style={{ height: 260, borderRadius: 22, background: '#fff', padding: '34px 36px', boxShadow: chosen ? `0 0 0 4px ${C.blue}, 0 30px 70px rgba(29,111,224,0.25)` : '0 2px 6px rgba(19,35,59,0.06), 0 20px 50px rgba(19,35,59,0.10)', opacity: Math.min(1, s * 1.4) * (t > B(10) && !chosen ? 0.45 : 1), transform: `translateY(${(1 - s) * 40}px) scale(${chosen ? 1 + 0.04 * c : 1})` }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontFamily: OUTFIT, fontWeight: 700, fontSize: 44, color: C.ink, letterSpacing: '-0.02em' }}>{p.name}</span>
            <span style={{ fontFamily: MONO, fontSize: 18, letterSpacing: '0.14em', color: p.tier === 'Free' ? C.green : C.ink2, border: '1px solid currentColor', borderRadius: 8, padding: '4px 10px' }}>{p.tier.toUpperCase()}</span>
          </div>
          <div style={{ marginTop: 18, fontFamily: OUTFIT, fontSize: 30, lineHeight: 1.3, color: C.ink2 }}>{p.who}</div>
        </div>
      );
    })}
  </div>
);

export const personalityFilm: FilmDef = {
  bpm: 122,
  music: 'music/personality.wav',
  tail: 1.6,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'Two founders. Same idea.', beat: 0, size: 100 }, { text: 'Completely ~different~ priorities.', beat: 3, size: 84, gap: 30 }], 7.6) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('Flayel thinks like *you.*') },
    { from: 10, to: 22, name: 'pick', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="live-steps" from={st('personality') - 0.2} rate={0.9} head="Pick a *memory personality.*" crop={COL} box={[300, 200, 1320, 825]} push={1.04} /> },
    {
      from: 22, to: 46, name: 'six',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Cream t={t} />
          <TopHead t={t} at={0.05} text="Six ways to *think* about a project." out={B(9.6)} />
          <TopHead t={t} at={B(10.1)} text="Beam is a *Launcher*: small, shipping, first sale." />
          <PersonaGrid t={t} B={B} />
        </AbsoluteFill>
      )
    },
    { from: 46, to: 56, name: 'lens', render: liftShot('app-brain', [295, 318, 710, 26], 'Every bucket reads through *that lens.*', { scale: 1.7, dy: -60 }) },
    { from: 56, to: 64, tone: 'dark', name: 'line', render: nightLine('Change your mind?', '*Switch* any time.', 2.5, 100) },
    { from: 64, to: 72, tone: 'none', name: 'end', render: endShot('Memory that thinks the way you build.') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 22, src: 'whip', vol: 0.25 }, ...[1, 1.75, 2.5, 3.25, 4, 4.75].map((b) => ({ at: 22 + b, src: 'pop' as const, vol: 0.18 })), { at: 32, src: 'ding', vol: 0.25 }, { at: 46, src: 'whip', vol: 0.25 }, { at: 56, src: 'whoosh', vol: 0.3 }, { at: 64, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== MOMENTUM (130 BPM, 68 beats)

export const momentumFilm: FilmDef = {
  bpm: 130,
  music: 'music/momentum.wav',
  tail: 1.4,
  shots: [
    {
      from: 0, to: 8, tone: 'dark', name: 'hook',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <div style={{ position: 'absolute', left: 140, top: 270 }}>
            {['Today?', 'This week?', 'This month?'].map((w, i) => (
              <Head key={w} t={t} at={B(i) + 0.1} text={w} size={120} out={B(7.6)} />
            ))}
            <div style={{ height: 30 }} />
            <Head t={t} at={B(4)} text="What are you ~actually~ shipping next?" size={60} out={B(7.6)} />
          </div>
        </AbsoluteFill>
      )
    },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('Flayel *picks the rhythm* with you.') },
    { from: 10, to: 26, name: 'read', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="live-steps" from={st('momentum') - 0.1} rate={0.9} head="It reads where Beam *is* right now." crop={COL} box={[300, 200, 1320, 825]} push={1.04} /> },
    { from: 26, to: 40, name: 'options', render: liftShot('live-step-momentum', [165, 367, 705, 135], 'Today. This week. *This month.*', { scale: 1.9, dy: 20 }) },
    { from: 40, to: 52, name: 'target', render: liftShot('live-step-momentum', [165, 555, 705, 60], 'A target, *with a date.*', { scale: 2.0, dy: 40 }) },
    { from: 52, to: 60, tone: 'dark', name: 'line', render: nightLine('Momentum isn’t a mood.', 'It’s a *target with a date.*', 2.5, 96) },
    { from: 60, to: 68, tone: 'none', name: 'end', render: endShot('Know what to ship next.') }
  ],
  sfx: [{ at: 0.1, src: 'pop', vol: 0.2 }, { at: 1, src: 'pop', vol: 0.2 }, { at: 2, src: 'pop', vol: 0.2 }, { at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 26, src: 'whip', vol: 0.25 }, { at: 40, src: 'whip', vol: 0.25 }, { at: 52, src: 'whoosh', vol: 0.3 }, { at: 60, src: 'page-turn', vol: 0.3 }]
};

// ================================================================== ONE BRAIN · FIVE FORMATS (136 BPM, 88 beats)

const fm = (l: string) => markAt('live-formats', l);
const FORMATS = ['Claude (XML)', 'ChatGPT', 'Cursor', 'Gemini', 'Universal'];

/** The format label that changes with the real clicks in the recording. */
const FormatLabel: React.FC<{ t: number; from: number; rate: number }> = ({ t, from, rate }) => {
  const tt = from + t * rate;
  const cur = [...FORMATS].reverse().find((f) => tt >= fm(`format:${f}`)) ?? 'Universal';
  const at = (fm(`format:${cur}`) - from) / rate;
  const p = spr(t, at, 11, 0.6, 200);
  return (
    <div style={{ position: 'absolute', left: 120, top: 470, transform: `scale(${0.85 + 0.15 * p})`, transformOrigin: '0 50%' }}>
      <div style={{ fontFamily: MONO, fontSize: 22, letterSpacing: '0.2em', color: C.ink2 }}>FORMAT</div>
      <div style={{ marginTop: 10, fontFamily: OUTFIT, fontWeight: 800, fontSize: 64, color: C.blue, letterSpacing: '-0.02em' }}>{cur}</div>
    </div>
  );
};

export const formatsFilm: FilmDef = {
  bpm: 136,
  music: 'music/formats.wav',
  tail: 1.4,
  shots: [
    { from: 0, to: 8, tone: 'dark', name: 'hook', render: nightHook([{ text: 'Claude likes *XML.*', beat: 0, size: 104 }, { text: 'Cursor likes *rules.*', beat: 2, size: 104 }, { text: 'You like ~not retyping it.~', beat: 4, size: 84, gap: 30 }], 7.6, 280) },
    { from: 8, to: 10, tone: 'none', name: 'sting', render: stingShot('One brain. *Every format.*') },
    { from: 10, to: 26, name: 'type', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="live-formats" from={1.2} rate={0.85} head="Write your project *once.* Watch the context build." crop={[40, 395, 880, 550]} push={1.04} /> },
    {
      from: 26, to: 46, name: 'flip',
      render: ({ t, dur }) => (
        <RecShot t={t} dur={dur} take="live-formats" from={fm('format:Claude (XML)') + 1.6} rate={1.0} head="Flip the format. *It rewrites itself.*" crop={[720, 60, 580, 362]} box={[640, 230, 1180, 737]} push={1.02}>
          <FormatLabel t={t} from={fm('format:Claude (XML)') + 1.6} rate={1.0} />
        </RecShot>
      )
    },
    { from: 46, to: 62, name: 'inject', render: ({ t, dur }) => <RecShot t={t} dur={dur} take="bird-inject" from={0.9} rate={1.0} head="Then the bird *injects* it for you." crop={[440, 280, 1000, 625]} push={1.08} /> },
    {
      from: 62, to: 80, tone: 'dark', name: 'line',
      render: ({ t, B }) => (
        <AbsoluteFill>
          <Night t={t} />
          <Flash t={t} at={0} />
          <div style={{ position: 'absolute', left: 0, width: W, top: 330 }}>
            <Head t={t} at={0.1} text="Same memory." size={104} align="center" color={C.silver} />
            <Head t={t} at={B(2)} text="*Five* ways to say it." size={104} align="center" />
          </div>
          <div style={{ position: 'absolute', left: 0, width: W, top: 680, display: 'flex', justifyContent: 'center', gap: 16 }}>
            {FORMATS.map((x, i) => (
              <Pop key={x} t={t} at={B(5 + i * 0.5)}>
                <Chip tone="dark" size={1.3}>{x}</Chip>
              </Pop>
            ))}
          </div>
        </AbsoluteFill>
      )
    },
    { from: 80, to: 88, tone: 'none', name: 'end', render: endShot('Your context, in every AI’s language.') }
  ],
  sfx: [{ at: 8, src: 'whoosh', vol: 0.45 }, { at: 10, src: 'whip', vol: 0.25 }, { at: 26, src: 'whip', vol: 0.25 }, { at: 46, src: 'whip', vol: 0.25 }, { at: 62, src: 'whoosh', vol: 0.3 }, ...[0, 0.5, 1, 1.5, 2].map((b) => ({ at: 67 + b, src: 'pop' as const, vol: 0.18 })), { at: 80, src: 'page-turn', vol: 0.3 }]
};

export { Shot, STD };
