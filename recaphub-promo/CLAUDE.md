# RecapHub promo studio (v3)

Briefing for Claude Code sessions that make RecapHub product promo films. The earlier sets stay untouched
for comparison: `recaphub-videos/` (v1, drawn mocks) and `recaphub-videos/2026-11-14/` (v2, real captures,
violet look). This folder is the current one.

Environment: Windows, PowerShell 5.1. Python from the repo `.venv`; Node from `recaphub-promo/motion`
(Remotion 4.0.540, its own node_modules). The PATH ffmpeg is a 2013 build: always use
`.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe`.

## The pipeline (do it in this order)

1. **Brief → script.** One film per topic, each a different format (see README). Hook → problem → product
   → payoff → CTA "Book a demo · recaphub.co". Brand voice: sentence case, no emoji, no exclamation marks,
   no em dashes in our copy, "RecapHub by EventLabs" first, then "RecapHub".
2. **Style frames first** for anything new (Desktop/recaphub-ui-ux-<date>/promo-video/style-frames.html),
   approved before animating.
3. **Beat plan.** Each film is shots of N beats laid end to end by `chain()` (shots overlap by one beat so
   every hand-over is a transition). Put the same tempo and the hook / build / drop / end beats in
   `audio/score.py` TRACKS, and the shot lengths in `review/times.py`.
4. **Build the shots** in `motion/src/films/<Film>.tsx` from the kit (below). Every shot: a stage, a moving
   camera, elements that each arrive on their own, a sound cue for every event.
5. **Review loop** until clean: `stills.mjs sheet` (composition, one still per shot), `stills.mjs strip`
   (8 consecutive frames: easing and blur of a move), `review/compare.ps1` (side by side with Teamble at full
   speed), `review/measure.py` (cuts per minute, motion, still frames vs the reference).
6. **Render.** `render.ps1` (final: motion blur on flagged shots, audio mastered to -16 LUFS) or
   `render.ps1 -Draft` (fast, no blur) for timing checks.

## Commands

```powershell
.\.venv\Scripts\python.exe recaphub-promo\audio\sfx.py              # the 20 synthesised sound effects
.\.venv\Scripts\python.exe recaphub-promo\audio\score.py all        # every soundtrack (or: score.py launch)
.\.venv\Scripts\python.exe recaphub-promo\review\times.py           # review times per film
cd recaphub-promo\motion
.\node_modules\.bin\tsc.cmd --noEmit -p .
node scripts/stills.mjs sheet Launch ../review/launch-sheet.png 2.25 6.0 9.75     # stills, 4 per row
node scripts/stills.mjs strip Launch ../review/strip.png 18.4 8 2 --mb             # motion strip (with blur)
cd ..
powershell -File render.ps1                       # all 12, final
powershell -File render.ps1 -Draft Launch         # one, draft
powershell -File review\compare.ps1 launch 17.5 22.0 4
.\..\.venv\Scripts\python.exe review\measure.py
```

## The kit

| File | What |
|---|---|
| `motion/src/kit.tsx` | Curves (EXPO arrivals, EIO whips/dives/cursor, BACK pops), `lerp`/`spr`/`keys`, `Film` (shots on a beat grid + music + cues), `Blur` (film-camera motion blur, final pass only), `Cam` + `Layer` (camera with parallax depth and a constant slow drift), `Shot` (transitions in/out: whip, wipe, push, zoom, rise, dive, pull), `DirBlur`, `Rise`/`Stagger`/`Pop`/`Count`/`Typed`/`Stream`/`Draw`, `Cursor` (extruded arrow: arcs, leans, squashes, ripples), real media (`Media`, `Region` crop→uncrop, `Lift` depth of field, `Reel`, `Phone`, `Browser`) |
| `motion/src/brand.tsx` | EventLabs × RecapHub brand: tokens `BR`, fonts (League Spartan, Ubuntu; Geist + Crimson Pro only in product UI), `Paper` (off-white + fade-bright, multiply), `Grad` (horizon / card-back images), `Head` (word-by-word; `*accent*` deep-blue, `[key]` white box, `~dim~`), `Swap`, `Steps` (the brand step timeline, animated), `Stat`, `FeatureCards`, `CtaBar`, `Lockup`, `EndCard`, `PillLink`, `Arrow` |
| `motion/src/ui.tsx` | Product fragments in the app's own tokens with internal motion: `StageCard`, `Ingest`, `Controls`, `Transcript`, `ClipsLoader`, `QcList` (the real 9 checks), `PublishDialog`, `Hero`, `LinkBox`, `Treemap`, `Debate`, `QuoteCard`, `Toast`, `McpPill`, `Chat`, `Library`, `Source`, `Bars`, `Curve`, `PreviewTag` |
| `motion/src/shots.tsx` | `chain`, `title` (headline shot), `Scene` (stage + camera + transitions), `Top`, `CapCard` (a real capture as a card), `ToggleOff`, `Label`, `end` |
| `motion/src/assets.ts` | `cap(name)` for the 73 real captures (`shots.json` boxes), hand-measured boxes `BOX`, demos, footage, reels |

## Rules

- **Brand** (claude.ai/artifact/GVbWNRF98qchtLxwniP1Ux): ground on `surface` #f6f3ee; gradients only as the
  brand's image files; deep-blue the one highlight; orange only on the end card's CTA; white boxes; corners
  10–13 px at 1×; no violet outside the app's own UI; no CSS gradients for brand surfaces.
- **Honest product.** Real captures, recordings and reels wherever they exist; fragments use the app's real
  tokens and fixture copy. Fixture people and events only (Northwind Summit 2026). Analytics numbers are
  always tagged "Preview · illustrative numbers" (HOLD until #436). Live: check with Prakhar before it ships.
- **Continuity.** No bare cuts: every hand-over is a whip, wipe, push, dive or zoom on the beat. The camera
  always moves (Cam drift). Teamble: 11 hard cuts in 98 s.
- **Every event has a sound** (`sfx` on each shot, in shot seconds; `B(n)` for beats). Keep cues quiet
  (0.15–0.4); the music sits at 0.85 and the master is -16 LUFS.
- **Camera pushes stay gentle** (scale ≤ 1.08 on product shots) or the headline leaves the frame. Scene adds a
  3.5% creep on top of any keys and Cam floats (16 / 11 px): keep headlines ≥ 140 px from the top edge.
- **Measure after every render** (`review/measure.py`): still frames must stay ≤ ~7% (Teamble 6.1%).
  `review/finals.py 0.9` checks every shot of the finished files at its largest push.
- A camera key that leaves out x/y/s holds the previous value (camAt carries values forward).

## Gotchas

- Remotion props must be serialisable, so each film is its own component (`Root.tsx` `make`).
- `Blur` renders the shot N times (6 samples): only flag `mb` on shots with fast moves; drafts skip it.
- Big camera moves expose stage edges; `Paper`/`Grad` are drawn oversized for that reason.
- Captures at 2× are big: `Region` the element box (`cap(name).el`) rather than the whole page.
- `mcp-tools` rows sit at an 80 px pitch in the source (63 + i·80, 68 px tall).
