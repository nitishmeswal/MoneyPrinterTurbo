# voxstyle: Vox-style collage explainers, made locally

Based on the vox-explainer skill (github.com/CK42BB/vox-explainer-skill, read 2026-11-26). That skill renders through paid
Atlas Cloud models (Seedream keyframes, Gemini Omni Flash image-to-video, xAI TTS, MiniMax music). Here the same design
runs on this PC, and the motion is code rather than video-model output, so nothing warps or drifts:

| Vox skill stage | here |
|---|---|
| 1 script in beats (cold open -> "to understand X, go back to..." -> escalation -> complication -> quotable reframe) | `films/<film>/script.json` |
| 2 voiceover first (durations = master clock) | `engine/vo.py` edge-tts + word timings (`beat_NN.words.json`) |
| 3 keyframes in one style (anchor pattern) | real episode stills -> `engine/cutout.py` (rembg BiRefNet, `C:\AI\vox-env`) + `engine/props.py` (Z-Image, white ground) |
| 4 subtle 2D motion | `engine/anim.py`: paper layers, slide/pop/stamp/drop/type/wipe/sweep/ghost, parallax push-in, 10 fps paper boil |
| 5 music | `engine/score.py`: synthesized underscore per section + foley from layer events, ducked under the voice |
| 6 assembly + QC | `engine/render.py video` (6 parallel parts) -> `final`; `engine/qc.py` = Whisper vs script + loudness |

## The look (engine/look.py)
Cream paper (Z-Image paper scan) + charcoal ink + ONE accent (#E0442B). Cast cutouts are B/W halftone print with only
true reds kept (`print_look`, keeps Kai's polo / Pham's shirt / Doris's glasses as accent, not orange fries), white
sticker edge + drop shadow, washi tape, torn-edge photo prints, typewriter cards, rubber stamps, marker rings/strikes,
Anton display type, Archivo Black captions with accent keywords. Text is always typeset, never generated.

## Run (film = voxstyle\films\pl4-prenup)
```
.venv\Scripts\python.exe voxstyle\engine\vo.py <film> [beat ids]       # narration + word timings
C:\AI\vox-env\Scripts\python.exe voxstyle\engine\cutout.py <film>       # cast/prop cutouts
.venv\Scripts\python.exe voxstyle\engine\render.py <film> preview 7.6,13.5   # contact sheet of frames at times
.venv\Scripts\python.exe voxstyle\engine\render.py <film> video 6       # silent picture (~10 min for 90 s)
.venv\Scripts\python.exe voxstyle\engine\score.py <film>                # music + sfx + VO mix
.venv\Scripts\python.exe voxstyle\engine\render.py <film> final         # mux + loudnorm -14 LUFS -> <film>/final/
.venv\Scripts\python.exe voxstyle\engine\qc.py <film> <film>\final\x.mp4
```
A film = `script.json` + `film.py` (`build()` returns an `anim.Film`); cues use `C.w(beat, "word")` so the collage
moves on the narrator's words. `f.end_beat(t)` after each beat (hard cut).

## Films
- `pl4-prenup` (2026-11-26): "The Dragon Prenup, Explained" for POWER LEVEL: 4 (ep02 lore), 16:9, 90 s, first sample.

## Series
- `series/tbt/`: TOKEN BY TOKEN (20 LLM reels, 9:16). See its README.
- `series/flayel/`: FLAYEL, EXPLAINED (37 reels, 9:16, 2026-11-29). There are 11 on Flayel's aspects and 6 on the projects in the
  founder's Flayel (read via MCP). THE VISION (v01-v10) is a manifesto. THE PAIN (w01-w10) covers sourced AI-market pain points
  (out/PAIN-POINTS.md). It adds a Flayel brand kit (bird badge, one shiny-bird `sting()`, white word-by-word caption
  pill, real screenshots via `ui()`). Read its README, `out/POSTING.md` and `out/QC.md`.
- Engine additions: the `("fly", x, y, scale)` exit in anim.py, and vo.py times out hung edge-tts streams (45 s) and retries.
  Builds delete `clips/*.mp4` after the master, because C: filled up on 2026-11-29.
