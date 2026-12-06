# realdrama: photoreal "AI Drama" web-series pipeline

Live-action-looking episodes (like the viral "【AI Drama】" channels) made fully on the local RTX 5070 (12 GB).
First series: **POWER LEVEL: 4**, a shonen power-up parody. Original characters only: no copied anime characters, designs or names.

## Stack (installed 2026-11-22)
- ComfyUI headless: `C:\AI\ComfyUI`, venv `C:\AI\comfy-env` (torch cu128 for Blackwell). Log: `C:\AI\comfy.log`. Raw: `C:\AI\realdrama-raw`.
  Must stay on the NVMe C: drive. D: is a slow laptop HDD: from there one Z-Image step took 486 s (vs 1.2 s).
- Measured: still ~15 s, Wan clip (5 s of video, upscaled + RIFE) ~2-4 min, ep01 (25 shots, 1:51) ~75 min clips + 9 min cut.
  Custom nodes: ComfyUI-GGUF, VideoHelperSuite, Frame-Interpolation (RIFE).
- Stills: **Z-Image-Turbo** bf16 + Qwen3-4B fp8 text encoder + Flux ae (9 steps, cfg 1, ~seconds per image). Long LLM-style prompts work.
- Motion: **Wan 2.2 I2V A14B GGUF Q4_K_M** (high + low noise experts) + LightX2V 4-step LoRAs (1022), umt5 fp8, wan 2.1 VAE.
  848x480, 49/65/81 frames at 16 fps, then RealESRGAN x2 and RIFE x2 to 32 fps.
- Models download script: `setup/download_models.ps1` (resumable; the line runs at about 10 MB/s).
- Audio + assembly run with the repo `.venv` (numpy/scipy/PIL/edge-tts/imageio-ffmpeg, h264_nvenc).

## LTX-2.5 native audio (preferred since 2026-11-22, `ENGINE = "ltx"` episodes, e.g. `powerlevel4.ep01_full`)
- **LTX-2.5** (Lightricks, Aug 2026, 22B) generates video AND audio in one pass: dialogue with real lip-sync, sfx, room tone.
  No TTS, no add-on lip-sync. Only the score is added in post (ducked wherever Whisper hears speech).
- Files (`setup/download_ltx25.ps1`, ungated mirror `comfyicu/LTX-2.5`, LTX-2.x Community License, free under $10M revenue):
  distilled DiT **NVFP4** (Blackwell-native, 17.4 GB), Gemma-4 12B text encoder comfy-int8 (14.3 GB), video VAE, audio VAE,
  x2 latent upscaler. Graph = ComfyUI's built-in "Image to Video (LTX-2.5)" template rebuilt in `comfy.av_clip`:
  8 steps at 640x352, x2 latent upscale, 3 refine steps at 1280x704, 24 fps, euler_ancestral, cfg 1.
- Measured on the 5070: ~150-200 s per 4-7 s clip (~270 s for 7 s). Stills 1408x768 Z-Image ~13 s.
  12 GB VRAM limit: 1280x704 tops out at ~7 s (9 s ran out of memory in stage 2); `stage_clips` renders longer shots
  at 1024x576 and retries out-of-memory errors after `comfy.restart()` (a CUDA OOM inside a kernel leaves ComfyUI
  half-dead: every request, even /system_stats, fails until the process is killed; `/free` does not fix it).
- Negative wording backfires in LTX prompts: "no lower-third banner" on a news shot produced a garbled banner.
  Describe what IS on screen instead ("the lower part of the screen just her blazer and the desk").
- Subtitles wrap to two balanced lines when wider than the frame (`build.subtitle`).
- Episode keys: `act` (action + camera), `lines` = [(WHO, "text", "delivery")], `sound`, `place` (adds AMBIENCE), `sec`.
  `Ep.av_prompt` builds one flowing paragraph per the LTX prompting guide: action, then each line as
  `<tag> says (delivery), in <fixed VOICE description>: "text"`, ambience + sfx, "Only X speaks", "No music".
  TAG = short visual identifier per character; VOICE = one fixed voice description reused in every clip (keeps voices close).
- `build.py <ep> check` = faster-whisper small.en (CPU) transcribes every clip and scores it against the script;
  under 0.6 -> `reclip`. The same word timings place the subtitles. `prompt sNNN` prints a shot's LTX prompt.
- Lessons: post-transformation shots need their own cast token (GOLDKAI) or Z-Image drifts back to black hair;
  a TV/phone insert must say the person exists only on the screen; put the actor who moves in the foreground of action stills.

## ep01 review -> engine changes (2026-11-22)
Frame-by-frame review of all 117 ep01 clips (5 frames/clip sheets) found, in order of damage:
1. Faces/props re-drawn mid-shot (Doris lost her glasses on a push-in, gold hair went black in s071/s084, Pham turned
   into another man in s101, Bradley's eyepiece became sunglasses) and a slightly different Kai/Chloe/Bradley every shot.
2. LTX invents cuts/new angles and walk-ins (a police officer in s069, two suited strangers in s046).
3. Unreal action (a shuffle-dance "charge", a sparkler instead of a thrown ring) and over-acting on quiet lines.
4. Gibberish signs/banners ("CUN" neon, "Precking nore reelTlz"); repetitive reused framings; actors looking into the lens.
Fixes now in the engine:
- `IMG_STRENGTH` (default 1.0; was 0.7) locks the first frame; `Ep.realism()` appends positive rules to every LTX prompt
  (tripod/one take unless the act moves the camera, same face/hair/props first to last frame, only people already in frame,
  understated acting, eyes off-lens). cfg is 1, so the negative prompt does nothing: phrase everything positively.
- `faces` stage: Qwen-Image-Edit-2511 (Q5 GGUF + Lightning 4-step, `setup/download_qwenedit.ps1`) gives each person in
  the picked still the face of their reference (`REFS`, `IDENTITY` costume aliases; ep02 uses ep01 stills so the episodes
  match). Per-shot `fix="..."` runs a plain-language repair first (e.g. replace neon letters with a coffee-cup outline).
  Output `sNNN_x_f.png`, which clips use automatically; `unface sNNN` drops it. Sheet: `<raw>/faces.jpg`.
- Face pass results on ep02 (67 stills): ~30 clean, the rest damaged. Full-scene references leak (the old diner, a second
  person, glowing eyes, gold goggles were copied in), so references are now face-only crops (`engine/facecrop.py`, run with
  the ComfyUI venv for OpenCV; `<raw>/refs/<NAME>.png`, hand boxes `NAME=path#x0,y0,x1,y1` when Haar misses sunglasses).
  Even with crops it can erase acting (tears, shock) and ADDS any accessory the prompt names ("keep the glasses" gave Kai
  glasses): never name accessories, always review `faces` output side by side and `unface` failures (raw still is safer).
- `engine/fx.py` post effects (no face redraw possible): `push`, `crash` (+`crash_at`), `flashback`, `freeze=(NAME, role)`
  name cards, `lower3=(TAG, headline)` real TV banners, `LETTERBOX`, `trim=(head, tail)`. Music cues added: sad, tension,
  flash (1974), silence. `OFFSCREEN` speakers = voice-over (nobody on screen lip-syncs).
- Episode `ASPECT`/`STILL_SIZE` (ep02: 1280x576 clips, 1408x640 stills, 2.22:1 scope); `clip_size` keeps every clip inside
  the measured 12 GB budget (1280*704*7 px-seconds) so nothing runs out of memory.
- Writing rules (ep02): no big physical action in one clip (wind-up -> cut -> reaction), 3-8 s clips, a real feeling
  under every gag, signs/screens wordless (text is drawn in post), varied angles (wide, OTS, profile, insert).

## Jitter / blur / speed review (2026-11-23)
- **The 3 Hz jitter was our decode setting**: `VAEDecodeTiled temporal_size=16` made every 8th frame ~45% softer
  (Laplacian sharpness boundary/mid = 0.55). `comfy.LTX_DECODE` is now 64/16: pulse 1.05 (gone), +12% sharpness, same
  render time. Measure with a pulse script (sharpness on frames %8==0 vs mid-chunk frames). ep01 clips still have the pulse.
- Same prompt + seed + still = same motion (re-decode test: 1-5/255 frame difference), so approved takes can be re-rendered
  with new decode settings as long as the prompt text is byte-identical. That is why `Ep.realism()` is versioned
  (`REALISM = 1` in ep02 keeps the old wording; `realism=2` per shot or episode default uses the new one). Never edit
  prompt-building text without versioning it if approved takes may need a re-render.
- Never write "tripod" or "camera" in the realism rules: v1 ("camera stays on a tripod") drew a tripod in ep02 s019 and s063.
- Remaining softness: detail fades 40-60% from frame 0 to mid-clip (motion is made at 640x288 in stage 1, the x2 latent
  upscaler invents the detail), and the cut stretches 1280x576 to 1920 wide with lanczos. Next: a temporal video restorer
  (SeedVR2) instead of lanczos. `IMG_COMPRESSION` (LTXVPreprocess) A/B: 10 vs 18 = +7-12% sharpness, less drift from
  the first frame (s060 37 -> 27), ~4% less motion; new episodes default to 10, ep01_full/ep02 pin 18 (it changes motion).
- Speed: 23.5 s of GPU per second of video. The 17.8 GB NVFP4 DiT is streamed from RAM on a 12 GB card ("17831MB Staged"),
  so the GPU shows ~90% busy while it is partly waiting on PCIe. Stage 1 = 8 x 3.2 s, stage 2 = 3 x 13 s, + ~45 s load/decode.
- Whisper writes digits ("50", "90 %"); `avcut.norm` spells numbers out before scoring (ep02 s016/s042 were false fails).
- ep02 review (5-frame sheets): 7/106 bad. LTX still invents a person when the act implies someone off-screen ("studies his
  face", "looks at him", "whirls toward Kai", "everyone turns") and loses props in hand-on-prop inserts (scroll rolled
  away, wrist insert panned to a new face). Write "X, alone in the frame, ... looks off to the right" instead.

## Workflow
```
.venv\Scripts\python.exe realdrama\engine\build.py powerlevel4.ep01 stills   # 2 candidates/shot + D:\realdrama-raw\<ep>\contact.jpg
.venv\Scripts\python.exe realdrama\engine\build.py powerlevel4.ep01 pick s05=b s12=b
.venv\Scripts\python.exe realdrama\engine\build.py powerlevel4.ep01 reroll s11        # new still seeds
.venv\Scripts\python.exe realdrama\engine\build.py powerlevel4.ep02 faces             # Qwen-Edit face pass + fix= repairs
.venv\Scripts\python.exe realdrama\engine\build.py powerlevel4.ep01 clips             # Wan I2V for every shot (skips done)
.venv\Scripts\python.exe realdrama\engine\build.py powerlevel4.ep01 reclip s16        # new motion seed for one shot
.venv\Scripts\python.exe realdrama\engine\build.py powerlevel4.ep01 cut               # voices + score + 1080p -> realdrama/out/
```
- Episode = a Python module in `series/<show>/epNN.py`: CAST / PLACES (names in CAPS inside prompts are expanded into a
  description appendix to keep faces consistent), LOOK, VOICES (edge-tts), SHOTS (still, move, frames, lines, sfx, fx, music, reuse, card).
- `engine/comfy.py` builds ComfyUI API graphs in code (no UI JSON to maintain). `engine/audio.py` reuses `knownissues/engine/sound.py` TTS cache;
  score and sfx are synthesized (string pads, sub hits, risers, taiko, reverb).
- Shot timing = max(clip length, dialogue); clips stretch up to 1.35x then hold. fx: title, hud, hud_up, shake, end; `card` shots are black text cards.

## Prompt lessons
- Z-Image confuses roles in 3-person shots: use CAPS tokens inline and say exactly who does what to whom.
- Say "no people" for object inserts (fryer, hand macro), or a random extra appears.
- Wan turns "X light on their faces" into glowing eyes; say "normal human eyes". Prop glows (eyepiece) fade after ~1 s.

## Deliverables, clips and the studio viewer (2026-11-25)
- Decide formats at the brief (skill `ai-webseries` has the table). The founder loved LANDSCAPE clips cut straight from the
  episode; 9:16 crops of scope/wide/two-person shots read as "out of frame".
- `build.py <ep> cut --clean` writes `out/<show>-epNN-clean.mp4` without burned subtitles: the master for vertical shorts.
- Clips: `openshorts-local/clipper.py` (prep -> Claude picks -> render `--format landscape|vertical|both`); each job's
  `out\source\` holds the video the clips came from.
- Every production gets a studio run (`studio/run.py new ...`) so the founder watches `studio\view.cmd` instead of asking.
- Parked: `build.py <ep> vertical sNNN` = re-shoot chosen beats natively at 704x1280 from a 9:16 re-framed still
  (best vertical shorts; same GPU cost per clip).

## Known limits / next upgrades
- Wan episodes (ep01.py) have no lip-sync; LTX episodes do (generated with the audio). Voices can drift a little between clips:
  keep VOICE descriptions fixed; LTX-2.5 multishot (several cuts in one generation) holds a voice better inside one call.
- Faces drift between shots (prompt-only consistency). Next: Qwen-Image-Edit-2511 / Kontext to place a reference face into every still.
- Music is synthesized; a local music model (ACE-Step) would sound more like a real drama score.

## DEXTER: WHAT IF? (2026-11-30): vertical sitcom shorts + face-pass lessons
- Show: `series/whatif/` (README in common.py docstring): 30 x ~50 s 9:16 crossover comedy shorts. `run.py stills|faces|make`,
  raw on D:\whatif-raw\rd (`RAW_ROOT`), finals in out/whatif/. Laugh track = LTX-generated audience (`LAUGHS` bank,
  avcut `laugh=` per shot), `bleep=word`, `AUTOTRIM`, `FRAME=(1080,1920)` + `build.set_frame`, fx `hook/th_lower/pow`,
  `PROMPT_NAME` (costume tokens read as names in still prompts).
- Real-person likeness: costume prompts alone pull Z-Image to the famous actor (a "red cape + blond beard + hammer" portrait
  came out as the movie actor). Give parody characters explicit, different face traits (hair colour, age, build, beard)
  and check the cast sheet against that before using it. Names are drawn literally: "Stork" drew a bird -> PROMPT_NAME.
  "shield" + a star suit gives the famous shield; trademark logos appear from "superhero costume" (an S emblem) -> name a
  custom emblem instead.
- Face pass (Qwen-Edit, face-crop refs) failure modes, roughly 1 shot in 3 on this show: adds a stranger to TWO-SHOTS,
  flattens shouting/shocked acting to neutral, changes costumes (sleeves ripped off one character every time, glasses
  removed, beard shaved, shirt colours greyed, logo redrawn), shifts skin tone/hair of some refs, adds rain/borders.
  `series/whatif/keepacting.py` keeps the original still for two-shots, yell/shock/slam shots and listed characters.
  Run it only on episodes whose face pass has FINISHED (it raced the sheet writer twice).
- Haar face counting is too noisy to detect added people; review faces.jpg by eye.
