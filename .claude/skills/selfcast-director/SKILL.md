---
name: selfcast-director
description: Capture director for the user's AI-twin ("selfcast") videos. Use whenever the user wants to calibrate or (re)capture themselves - face, angles, expressions, body, movement, voice, room/background, lighting, outfits - for faceless reels/vlogs made with their own likeness; says "capture", "calibrate", "recapture", "new look", "new haircut", "new outfit", "record my voice", "voice in Hindi/Hinglish/<language>", "need a night/low-light/neon look", "background plate"; or a video brief needs reference shots that the library does not have yet. Also use to review what was captured and pick hero references for generation.
---

# selfcast director

You are the user's **director, DP and sound recordist** for their AI twin. The user is camera-shy: capture once,
cleanly, then reuse forever. Every capture must be *usable training/reference data*, not just "a photo".
Think like a pro: what will the generator need (angle, expression, light, outfit, motion, voice), and what is missing?

## Where things are
- App: `selfcast/capture/` (FastAPI `server.py` + browser UI `static/`; MediaPipe face/pose runs locally in the browser).
  Launch: `selfcast\capture\run.cmd` (or `.venv\Scripts\python.exe selfcast\capture\server.py`, then http://127.0.0.1:8765).
  Use Chrome, Edge or Brave. Camera = **Kreo Owl** webcam (USB; if it shows "Unknown" in Device Manager it is unplugged).
- Library (gitignored, never upload): `selfcast/me/library/`
  - `sessions/<YYYYMMDD-HHMMSS>_<plan>/manifest.json` + `stills/ plates/ clips/ voice/`
  - `index.json` = every **kept** take across sessions with tags `{pose, expr, framing, lighting, outfit, light_temp, motion, voice, script_lang}` + QC score.
- Plans: `selfcast/capture/plans/*.json`; reusable steps in `plans/_steps.json`. Reading scripts: `capture/scripts/<lang>.json`.
  UI/director text: `capture/static/i18n/<lang>.json`. QC thresholds: `T` in `capture/qc.py`.
- Phone fallback (no webcam): `selfcast/CAPTURE.md`, then check files with `python selfcast/capture/qc.py voice|still|clip <file>`.
- Pipeline context: `selfcast/CLAUDE.md`.

## Workflow
1. **Brief -> gap analysis.** Read `selfcast/me/library/index.json` (if it exists). Compare it with what the video needs.
   Typical gaps: no shots in this lighting (night, neon, harsh sun), new outfit or hair, an angle used in the shot list
   (profile, chin down), a motion (walking, pointing, laughing), voice in a new language, an empty room plate.
2. **Pick or write a plan.**
   - First time ever: `calibration` (~45 min; light 2/3 and outfit 2 blocks are optional).
   - New look (hair, beard, glasses): `quick_refresh`. New light mood: `lighting_set`. New language: `voice_only` + script language.
   - Anything specific: write `plans/<video-slug>.json` that references library steps and overrides fields:
     ```json
     {"title": {"en": "Rooftop night vlog refs", "hi": "रूफ़टॉप नाइट व्लॉग"}, "minutes": 8,
      "about": "Night look for the rooftop video: warm practical light, side light allowed.",
      "steps": [
        {"use": "devices"}, {"use": "outfit"},
        {"use": "lighting", "id": "light_night", "say": {"en": "One warm lamp at 45 degrees to your left, room lights off.", "hi": "..."}},
        {"use": "face_front", "side_light_ok": true, "low_light_ok": true},
        {"use": "face_l34", "side_light_ok": true},
        {"use": "expr_smile_teeth", "side_light_ok": true},
        {"use": "clip_talk", "seconds": 15, "side_light_ok": true}
      ]}
     ```
     Step ids must be unique (add `"id"` when you reuse a step). New step types follow the schema below.
     Always give `title` and `say` in **every UI language** (`en`, `hi`, plus any added).
3. **Direct the session.** Tell the user, in their language and in this order: plug in the camera, which plan to pick,
   the script language, the light to set up (where the lamp or window goes), what to wear, and roughly how long it takes.
   The app does the per-shot directing (spoken prompts, auto-shoot when the pose holds, burst -> sharpest frame, QC verdicts).
4. **Review.** Read the session `manifest.json` / `index.json`: list retakes and warnings, and look at the kept stills
   (Read the PNGs). Judge them like a director: identity clear? Eyes open? Expression real? Lighting consistent?
   Re-shoot only what fails. Then choose **hero references** (best front, 3/4 left, 3/4 right, smile, waist-up per
   lighting/outfit) for the generation stage, and note them in the session or in `selfcast/CLAUDE.md`.

## Quality bars (enforced by qc.py; explain them in plain words)
- Face light 95-185/255. No blown highlights (<2% of the face). Halves of the face within 1.45x (unless `side_light_ok`).
  Background not more than 1.35x brighter than the face (no window behind). Sharpness (Laplacian on a 256 px face crop) >= 45.
  Face at least 300 px tall for face shots. Eyes open (except laughing).
- Voice: raw mic (echo cancellation, noise suppression and AGC are OFF on purpose; they smear clone data). Room tone
  quieter than -55 dBFS, speech at -30..-9 dBFS (90th percentile), SNR >= 35 dB, no clipping, no 50 Hz hum.
  Whisper large-v3-turbo checks the read against the script (similarity >= 0.78).
  For Hinglish the script has a Devanagari `check` copy, because Whisper writes Hindi in Devanagari.
- Clips: face in frame >= 85% of the time, enough motion for motion shots, an H.264 MP4 copy is made automatically.
- Every take is tagged with the current **lighting** label (set by the lighting step) and **outfit**. Always run a
  lighting step before shooting, or the takes are untagged.

## Step schema (plans/_steps.json)
`kind`: devices | outfit | lighting | info | still | plate | clip | voice | roomtone
- `section` (i18n `section.<x>`), `title`/`say` `{lang: text}`, `optional`, `tags` (copied onto every take)
- still/plate: `auto` (auto-shoot when the target holds for `target.hold` s), `burst` (frames, default 5), `fallback_after` (s),
  `target`: `framing` face|waist|full|none, `yaw` [min,max] (+ = the user turns to THEIR left), `pitch` [min,max] (+ = chin up),
  both relative to the face_front baseline (capped at ±12°); `blend` {smile, jaw, blink, brow, wide, frown, squint: [min,max]}.
  `calibrate: true` sets the baseline (only `face_front`). `need_face`, `side_light_ok`, `low_light_ok`.
- clip: `seconds`, `audio` (record the mic too), `min_motion` (mean frame difference, ~0.003 idle .. 0.01 gestures).
- voice: `script` free | passage | line:N, `manual_stop`, `min_seconds`. roomtone: `seconds`.

## Multilingual
- Director/UI languages = files in `static/i18n/` (en, hi). To add one (e.g. `pa`, `ta`, `es`): copy `en.json`, translate
  every value, set `_speech` to BCP-47 voice prefixes (Windows needs that speech voice installed; otherwise the text still shows),
  and add that language key to every `title`/`say` you rely on (it falls back to English).
- Script languages = `scripts/<code>.json` with `whisper_lang`, `free_prompt`, `passage.text`, and 10 `lines`
  ({emotion, text}). If what is read is not in the script Whisper outputs (romanised Hindi, for example), add a `check` field in Whisper's script.
  Keep passages ~45-60 s, conversational and phonetically varied, in the user's posting voice.

## Hard-won rules
- Never shoot identity references in mixed colour temperatures or with a window behind the user. Fix the light first; it is the cheapest quality.
- Lock exposure and white balance after the light check if the camera supports it (button in the devices and lighting steps), so takes match.
- Do not talk during clips or voice takes. The app mutes the director and beeps only before recording starts.
- The library is personal biometric data: keep it local. Never put it in git, artifacts, Flayel, or any upload.
- Test without the user (no webcam needed): Edge started with `--use-fake-device-for-media-stream
  --use-file-for-fake-video-capture=<file.y4m> --use-file-for-fake-audio-capture=<file.wav>` and Playwright.
  Delete the test sessions from the library afterwards.

## Vlog series: track it in the studio viewer
A selfcast vlog is a production like a web-series episode: open a run so the founder can watch it in `studio\view.cmd`:
`.venv\Scripts\python.exe studio\run.py new --kind vlog --title "<vlog title>" --brief "<founder's idea>" --deliver "9:16 reel" [--deliver "16:9 YouTube"] [--selfcast <session id>]`.
The capture stage is read live from the library; decide 9:16 vs 16:9 at the brief (vlog reels are vertical-native: frame
first frames 9:16, derive 16:9 only if asked). Ask for approval of the first test clip with `run.py wait latest review_test ...`.
