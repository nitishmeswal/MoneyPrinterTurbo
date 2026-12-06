# Launch films: how this pipeline works

Briefing for Claude sessions that make more launch films. A launch film is a 16:9 SaaS product film cut to music: no voiceover, kinetic typography, a clicking cursor, 3D-tilted UI cards and a finishing pass. The reference style is `Best-SaaS-Product-SnapYT.App.mp4`.

The pipeline:

```
music track
  -> beatmap.py      (real beats, sections, hits)
  -> musicedit.py    (optional: cut breakdowns out on bar lines)
  -> <film>.json     (timeline: scenes placed on beat numbers + the beat grid)
  -> <Film>.tsx      (Remotion scenes; every timing in beats via B(n))
  -> stills.mjs      (contact sheet review before any full render)
  -> remotion render -> out/launch/<film>-raw.mp4
  -> polish.py       (EffectCraft finishing pass + loudness master) -> out/launch/<film>-launch.mp4
```

Run Python from the `MoneyPrinterTurbo` folder with `.\.venv\Scripts\python.exe`, and Node from `flayel-videos\motion`. The OS is Windows and the shell is PowerShell 5.1.

## Files

| Path | Role |
|---|---|
| `beatmap.py` | Analyses a track using numpy only. A dynamic-programming beat tracker finds every real beat, then it finds downbeats, labels sections (intro, groove, drop, breakdown, build, outro) and picks out accents (the strongest hits). `--png` draws the map. `--timeline x.json` writes `grid`, `accents` and `musicOffset` into a film timeline. |
| `musicedit.py` | Cuts a track down to chosen bar ranges (`--bars 6-12,32-46,51-60`). Each splice gets a 25 ms crossfade that ends exactly on the kept downbeat, so the hit stays intact. It writes a `.wav` and carries the exact beat grid into the timeline. |
| `motion/src/launch/kit.tsx` | The shared toolkit for every film (details below). |
| `motion/src/launch/<film>.json` | The timeline: music path, `grid`, `accents`, `lead`, `pulse`, `flashBeats`, `tail`, and `scenes` as `{id, beat, beats, exit, cue}`. |
| `motion/src/launch/FlayelLaunch.tsx`, `RecapHubLaunch.tsx` | One file per film. Each scene is a function `({t, B, dur, hits, hit}) => JSX`, plus a `RENDER` map and an `sfx()` list. |
| `motion/src/Root.tsx` | Registers each film as a Composition at 1920x1080, 30 fps, with length `totalSec(tl)`. |
| `motion/scripts/stills.mjs` | Renders a contact sheet of chosen seconds: `node scripts/stills.mjs <Comp> <sheet.png> 1 5 9.5 ...` |
| `motion/public/launch/` | Music, `sfx/*.wav` (whoosh, whip, mouse-click, switch, ding, page-turn) and logos. |
| `polish.py` | Builds an EffectCraft project (`out/launch/<film>-launch.ecproj`, which opens in EffectCraft for tweaking) and renders it. It adds a light sweep on `leak` cues, an exposure flash on `flash` cues and `flashBeats`, plus curves, sharpening, optional glow, vignette and grain. It then masters the audio with ffmpeg loudnorm to -14 LUFS. Per-brand looks live in `LOOKS`. |
| `effectcraft-bin/` | The prebuilt EffectCraft CLI, which does the rendering. |
| `remotion/`, `effectcraft/` | The cloned source repos, for reference only. |

## kit.tsx

**Timing**
- `beatTime(tl, b)`: film seconds of any fractional beat, interpolated over the real beat grid.
- `sceneStart(tl, id)` and `sceneBeats(tl, id)`: a scene's start time and its own beat clock.

**Scenes**
- `Scene`: a Sequence per scene. Its entrance is paired with the previous scene's exit: `zoom`, `push`, `whip`, `cut` or `end`, with an overlap of `OVER` = 0.42 s.
- With `lead: true`, transitions start slightly early so they land on the beat.
- With `pulse`, the picture punches in on each accent of strength 0.4 or more.

**Type**
- `TypeOn`: type-on text with a caret.
- `typed`: typing with backspaces.
- `WordPush`: words push the line open.
- `WordSwap` and `Reveal`.

**Motion and UI**
- `Cursor`: a real macOS pointer that arcs, clicks and ripples. `clicksOf(path)` returns its click times for sound effects.
- `Tilt` (3D card), `Keycap`, `Ring`, `Orbit`, `Blob`, `count`.
- `spr` (spring from a time), `lerp` (eased, clamped).

**Sound**
- `Soundtrack`: music plus a list of sound effects.
- `transitionSfx`: automatic whooshes on moving exits.

## Making a new film

1. **Read the track.** Run `python flayel-videos/beatmap.py track.mp3 --png out/map.png`, then look at the PNG. Bar numbers are drawn on it, sections are coloured, and orange dots mark the hits.
2. **Cut the dips.** If the film should never sag (the user's default: fast, upbeat, hooking), drop breakdowns and long intros with `musicedit.py --bars ...`, using only phrase-aligned bar ranges. Aim for 55–67 s. Then re-run `beatmap.py` on the edited file to confirm the beat is continuous across the splices.
3. **Map the story to the song.** Put the problem or hook before the first drop, the brand reveal on the biggest hit, and the product features in the dense groove. A payoff action (send, publish, score) goes on the second drop, and the logo and URL go on the outro. Scenes are usually 8 beats; use 12 for a busy UI demo. Place scenes with `beat`/`beats` and choose cut beats where the map shows hits.
4. **Write the timeline JSON.** Run `beatmap.py --timeline` (or `musicedit.py --timeline`) to fill in the grid. Set `lead: true`, `pulse` between 0.012 (editorial) and 0.018 (energetic), `tail` (the outro hold in seconds), and `cue` per scene (`flash` for big hits, `leak` for a light sweep).
5. **Write the scenes.** Give every timing in beats, as `B(n)`, never raw seconds, so the scene follows the music. Put words, clicks, card reveals and key presses on integer beats or on the accent positions from the map (for example `[0, 0.75, 1.5]` for a stab pattern). Put sound effects on the same beat constants as the picture (see `sfx()` in either film).
6. **Type-check:** `npx tsc --noEmit -p .` in `motion`.
7. **Review stills** of about 30 key moments with `stills.mjs`. Check for text overlaps, empty frames and cursor targets, and fix them before rendering.
8. **Render:** `npx remotion render src/index.ts <Comp> ..\out\launch\<film>-raw.mp4 --codec h264 --crf 14`. This takes about 3 minutes.
9. **Polish:** `$env:PYTHONIOENCODING='utf-8'; python flayel-videos/polish.py <film>`. This takes about 5 minutes. Add a new brand to `LOOKS` first.
10. **Verify** the final file: a 1 fps contact sheet, loudness (around -15 dB mean), and an audio cross-correlation against the music. The offset must be constant, which means no drift.

## Brand rules

- **Flayel**
  - Cream stage, with the small bird badge always on screen. The shiny-bird sting (`BirdSting`) plays once, at the problem-to-Flayel turn.
  - Fonts: Outfit, Instrument Serif and JetBrains Mono. The domain is always **flayel.com**.
  - Only claim what is in `FACTS` in `build_batches.py`. Every video is a distinct concept.
- **RecapHub** (recaphub_3.0 DESIGN.md)
  - Warm stone `#FAFAF9`, ink `#1A1714`, and brand blue `#4361EE` for action only. The logo mark is `#573DFF`.
  - Fonts: Geist and Crimson Pro italic.
  - **No violet or purple gradients, no glow, no gradient text.** The domain is recaphub.co.

## Gotchas

- The `ffmpeg` on PATH is a 2013 build. Use `.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe`. Remotion's bundled ffmpeg has no pad filter.
- PowerShell 5.1 strips quotes from JSON in native arguments, so drive EffectCraft through Python (`polish.py`) with a steps file.
- Set `PYTHONIOENCODING=utf-8` before printing EffectCraft output.
- AI-generated music (Gemini) drifts and jumps phase between the chunks it was stitched from. Never assume a fixed BPM grid; always use `beatmap.py`.
- Import JSON timelines with `as Timeline`. `accents` is typed `number[][]`.
- `TypeOn` defaults to `whiteSpace: pre`. Pass `style={{whiteSpace:'normal'}}` for paragraphs.
- Typing speed (`cps`) is in characters per second, not beats. Raise it when the tempo is faster.
