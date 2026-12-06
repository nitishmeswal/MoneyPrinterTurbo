# Instavideos: the shorts studio

Briefing for Claude Code sessions that make vertical shorts (Reels / Shorts / TikTok) for the six niche formats in `PLAYBOOK.md` plus the Daily Sensory series. Every video carries the one handle `@daily.sensory` and a DAY n badge (videos of one idea are numbered in catalog order, set in `catalog.py` `write`). There are no on-screen "pick one" chips: the title asks the question. Everything is generated in code, so every video is original IP: the physics, the creatures, the cards, the music and every sound.

Environment: Windows, PowerShell 5.1. Run Python from the `MoneyPrinterTurbo` folder with `.\.venv\Scripts\python.exe`, and Node from `instavideos\motion` (its own Remotion 4.0.540 install). The PATH `ffmpeg` is a 2013 build, so always use `.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe` (`engine/common.py` `FFMPEG`).

## Commands

```powershell
.\.venv\Scripts\python.exe instavideos\catalog.py                 # write all 161 specs into specs/<account>/
.\.venv\Scripts\python.exe instavideos\batch.py all               # build data + sound, render, finish (skips finished videos)
.\.venv\Scripts\python.exe instavideos\batch.py a03-break-out e07-name-song   # just these
.\.venv\Scripts\python.exe instavideos\batch.py all --rebuild      # redo seed searches / designs
.\.venv\Scripts\python.exe instavideos\batch.py all --redo         # re-render + re-finish
.\.venv\Scripts\python.exe instavideos\batch.py --posts            # rewrite posts.csv only
.\.venv\Scripts\python.exe -u instavideos\batch.py all --redo | Tee-Object instavideos\out\batch3.log   # with a live log
.\.venv\Scripts\python.exe instavideos\progress.py                  # live ASCII progress screen (follows the newest out\batch*.log)

.\.venv\Scripts\python.exe instavideos\engine\run_sim.py a05-colour-escape      # sim: search seeds, print top 5, write best
.\.venv\Scripts\python.exe instavideos\engine\designed.py b11-finger-walk       # trick/reveal/reflex: build + verify (PASS/FAIL)
.\.venv\Scripts\python.exe instavideos\engine\sand.py g27-sand-fill           # sand: search seeds, write data + PNG frames
.\.venv\Scripts\python.exe instavideos\engine\challenge.py g45-maze-race g46-fastest-ramp   # maze race (seed search) / ramp race
.\.venv\Scripts\python.exe instavideos\engine\ballimg.py <download_dir>        # downloaded free images -> round ball faces in motion/public/img + CREDITS.md
cd instavideos\motion
npx tsc --noEmit -p .
node scripts/render.mjs --stills ..\out\sheet.png a05-colour-escape@2.5 a05-colour-escape@r1 b01-card-gone@15.5
node scripts/render.mjs a05-colour-escape                          # raw render -> out/raw/
```

In `--stills`, `id@sec` picks a moment: `r` is the result frame, `r1.5` is 1.5 s after it, `end` is near the end. Always check a contact sheet before a long render.

## Layout

| Path | Role |
|---|---|
| `catalog.py`, `catalog_designed.py`, `catalog_sensory.py` | The slate: 20 specs per original account plus 41 Daily Sensory specs (g01-g41), one JSON each. Titles are questions of 6 words or fewer, at most 2 lines on screen. |
| `specs/<account>/<id>.json` | One video. `engine` is `sim`, `trick`, `reveal` or `reflex`; `format`/`rules` say what it is. Every text on screen lives here. |
| `engine/sim.py` | Deterministic 2D physics: 1/240 s step, 4 substeps per 60 fps frame. Rings are made of equal arc segments: a gap is dead segments, bricks die when hit, paint stores an owner, a notes ring plays a note per segment. Elastic balls, a hunter, multiple arenas for duels. Every bounce, collision, catch, escape and near-miss is an event. |
| `engine/sim.py` (new rules) | `shrink`/`Rmin` on a ring (wall moves inward; bounces reflect off the moving wall; `win: shrink_escape` crushes the ball when the ring is `crush` x its radius), `spikes` ranges + `lives` (`spike_escape`), `gravity_flip` (gravity turns 90 degrees per bounce), `grid` paint (`mode: mix` stores a bit per ball, `win: mix`; `mode: reveal` uncovers a flag, `win: reveal`), `hp` + `dmg_k` (a hit costs HP = velocity change x dmg_k, `win: battle`). |
| `engine/sand.py` | Falling-sand cellular automaton (6 px cells, 4 steps per frame, numpy) pouring through pegs into cups; first cup to `full` of capacity wins. Writes one indexed PNG per frame to `motion/public/frames/<id>/` and `SandShort.tsx` shows them. |
| `engine/challenge.py` | `maze`: one seeded maze, BFS / DFS / A* / right-hand rule on copies, one cell checked per step at the same speed (seed search prefers a close race). `ramp`: brachistochrone race, four frictionless ramps timed by energy conservation on a giant ramp (`mPerPx` 0.05 = a 38 m ramp, g = 9.81), played at real speed, then a 4x slower photo-finish replay. Image-ball battles stay dramatic with small balls (r 34-40) and light damage (`dmg_k` ~0.005). Drawn by `motion/src/ChallengeShort.tsx`. |
| Image balls | A sim ball with `"img": "<key>"` shows `motion/public/img/<key>.png` (HTML `<Img>` over the SVG rim, so renders wait for it). Only use Wikimedia Commons public domain / CC0 / CC BY(-SA) files; record them with `ballimg.py` (writes `CREDITS.md`) and put CC BY-SA credits in the caption. No copyrighted cover art (e.g. game box art). |
| `engine/run_sim.py` | Seed search with a drama score: outcome late (at 78–93% of the video), near-misses, lead changes, no dull stretch over 2 s, a real outcome beats the timer. `prefer` filters outcomes. `durationSec: "auto"` lets the video length follow the real result (payoff at 86%). It also resolves series line-ups (`fromPrev`, `champions`) and league tables. |
| `engine/designed.py` | Trick, reveal and reflex timelines. Each trick is brute-force verified first: every viewer choice must end on the reveal. Capsule draws use the stated odds. |
| `engine/audio.py` | Every sound is synthesised: pluck, marimba and bell notes, ticks, pops, whooshes, brick cracks, stings, sparkles, and a procedural music bed that builds layers, rises into the payoff and hits on it. One mixed `.wav` per video. |
| `engine/finish.py` | One ffmpeg pass: colour, light vignette, grain, full→TV range (keeping BT.601), loudnorm to -14 LUFS. Output goes to `out/<account>/<id>.mp4`. |
| `batch.py` | Build → render (one bundle for all) → finish (2 in parallel while rendering) → `posts.csv`. |
| `motion/src/kit.tsx` | Frame, Title, Chooser, Payoff (flash + caption), Short (sound + 0.35 s loop crossfade into frame 0), Handle watermark. Safe zones: title in the top 20%; nothing important in the bottom 25% (y > 1440) or the right 15% (x > 918). |
| `motion/src/SimShort.tsx` | Draws sim data only (never steps physics), plus the HUD per format: bricks, timer, paint bar, grow meter, layers, survivors, melody, notes lit, race, duels, standings. |
| `motion/src/TrickShort.tsx`, `RevealShort.tsx`, `ReflexShort.tsx` | One scene per format (listed below). |
| `motion/src/props.tsx` | Playing cards, the Capsule World creatures (40 originals in 5 tiers, drawn procedurally), capsules, gift boxes, egg, cups, envelope, and the instruction panel (`Steps`). |
| `motion/src/flags.tsx` | 50+ country flags drawn from data (stripes + simple emblems) for flag balls. |
| `motion/src/accounts.ts` | One look per account: palette, fonts, handle. |
| `posts.csv` | One channel, one row per video: `post, heading, caption, hashtags, file, posted`. Heading = "<series> \| Day n" (`SERIES` in batch.py), grouped by series in Day order (`LEAD` series first). Written by `batch.py --posts`; never hand-edit. |

## The slate (20 per account)

| Account | Formats (ids) |
|---|---|
| Ball Arena (`a`) | break-out ×4, colour escape ×4, grow-or-stuck ×3, paint war ×3, nested rings ×3, hunter vs prey ×3 |
| Mind Reader (`b`) | vanishing card ×4, number force ×4, 1089 envelope ×2, finger walk ×3, shell tracker ×3, shape morph ×2, weighted wheel ×2 |
| Capsule World (`c`) | pause-to-pick ×5, 100-pull ×4, gold box ×4, egg hatch ×3, rarity ladder ×2, nested boxes ×2 |
| Reflex Lab (`d`) | stop on green ×4, count the balls ×4, odd one out ×4, colour-word test ×3, memory flash ×3, pause at 10.00 ×2 |
| Bounce Melody (`e`) | name-the-song (ball grows each note) ×8, escape-before-the-song-ends ×6, play-every-note ring ×6. All melodies are public-domain tunes re-synthesised note by note in `catalog.py` `MELODIES`. |
| Daily Sensory (`g`) | Will It Break Out? Day 5-10 (a01-a04 are Day 1-4), then 5 days each of shrinking arena, colour mix, spike wall, gravity flip, sand fill (sand engine), ball drawing (the ball's path uncovers a flag), HP battle; challenges g42-g46: console battle and Xbox vs PlayStation (HP battles with real console photos), tech giants race (logos), algorithm maze race, fastest ramp |
| Marble Kingdom (`f`) | Countries Cup 32→16→8→4→2→champion (5 episodes), Colour League (8 races, points + standings), two knockout brackets (QF with 4 duels at once, SF, final), champion of champions |

## Rules that keep the accounts healthy

- **Honest physics.** A sim is never edited. Choosing a seed is the only curation, and seed ranges (`seed0`) differ per video so no two share a trajectory.
- **Verified tricks.** If `designed.py` reports FAIL, fix the design, never the check. The wheel shows its real blue share; the 100-pull shows the odds and uses them.
- **No gambling look** on Capsule World (no coins-for-cash, chips, slot reels or betting text). Original creatures only; no existing IP, logos or copyrighted songs.
- **Series chain on real results.** Each Marble Kingdom episode's line-up comes from the previous episode's data, so rebuilding an early episode means rebuilding the episodes after it (`batch.py` builds in id order).

## Gotchas learned building it

- With no gravity, balls in a circle repeat a fixed star path. Add a little gravity (200) to break it (the hunter format needed this).
- With gravity, balls pile at the bottom, so escapes come in bursts when the gap passes the pile. Races use a slow gap that starts at the top (`gap: [270, 18], rot: ±7`) and `durationSec: "auto"`.
- ffmpeg `blend=screen` on YUV tints the picture purple, and a luma-only bloom washes colours out. Glow is drawn in Remotion instead (ball halos, ring glows).
- Remotion outputs full-range BT.601 (`yuvj420p`). `finish.py` converts to TV range and keeps the 601 tags. Converting to 709 shifted the colours green.
- Long payoff captions wrap into the watermark; `Payoff` shrinks text over 12/16 characters. Keep captions short.
- Big sim JSONs are fetched once per render tab (`useData`), never imported.
- GPU: Chrome draws on the RTX 5070 (`gl: 'angle'` in `render.mjs`; the GPU sits near 10%, the CPU is the limit), the out/raw intermediate uses x264 `ultrafast` to spare the CPU, and `finish.py` encodes on NVENC (`FINISH_ENCODER=x264` for the old CPU path). About 33 s render + 14 s finish per short, overlapped, so 161 shorts take about 1.5 hours. More than 8 render tabs did not help. Run batch with `python -u` so its log streams.
- EffectCraft (see `flayel-videos/CLAUDE.md`) works for a hero video, but it adds about 5 min per short, so the batch uses the ffmpeg finish.

## Making more videos

1. Add a spec builder entry to `catalog.py` / `catalog_designed.py`: a new variant of a format that wins, or a new rule. New sim triggers, effects or win conditions go in `engine/sim.py` first.
2. Run `catalog.py`, then `run_sim.py <id>` (read the top-5 scores) or `designed.py <id>` (read PASS).
3. Make a stills sheet at the hook, the choice, the near-miss, the payoff and the end. Check safe zones and that the title fits in 2 lines.
4. Run `batch.py <id>`, then check one finished frame and the loudness (`volumedetect` mean around -15 to -17 dB).
5. When the PLAYBOOK day-21 numbers say "scale", add 5 variants of the winner by changing one thing at a time.
