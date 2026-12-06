# selfcast: AI "me" vlogs and reels (the user's own likeness + voice)

The user is camera shy and wants reels and YouTube vlogs that look self-shot, starring a faithful AI version of themselves.
Inputs: a capture library of the user (made with the capture studio), a background photo per video, and a script or an idea.
`me/` and `out/` are gitignored. Never upload them anywhere; everything runs locally on this PC and C:\AI.

## 1. Capture studio (built 2026-11-25): `capture/`, skill `.claude/skills/selfcast-director`
- `capture\run.cmd` -> http://127.0.0.1:8765. The browser UI uses the webcam (Kreo Owl) + mic; the director speaks in en/hi.
  It auto-shoots when the head angle, expression and framing targets hold (MediaPipe face + pose, local wasm in `static/vendor/`),
  takes a 5-frame burst and keeps the sharpest frame, records clips (MediaRecorder -> MP4 copy) and raw-PCM WAV voice.
- `qc.py` grades every take (light level/evenness/backlight/blown highlights, sharpness, face size, eyes; voice level/SNR/clipping/hum;
  Whisper large-v3-turbo on CPU checks the read against the script) -> good / ok / retake, with a spoken fix.
- Plans: `calibration` (65 steps, ~45 min, first time), `quick_refresh`, `lighting_set`, `voice_only`. Per-video plans
  reference `plans/_steps.json`. Scripts: `scripts/en|hi|hinglish.json`. Library: `me/library/index.json` (kept takes + tags).
- Tested 2026-11-25 end to end with a fake camera (a realdrama close-up) + fake mic in headless Edge (Playwright): face
  tracking, auto-shoot, shoot-anyway fallback, light report, clip record/stop, room tone, voice + Whisper mismatch detection.
  Not yet run with the real webcam (it was unplugged).
- **iPhone as the camera** (added 2026-11-25): the user built "Local 4K Camera Studio" at `C:\Users\nitis\camera` (Node, iPhone 14 ->
  PC WebRTC, https://localhost:8443, pairing token changes every server start; its CA is trusted on the phone only).
  `capture\run-iphone.cmd` starts that server (no window) + selfcast and opens `/?cam=iphone`; the camera list also has
  "iPhone 4K (Camera Studio)". server.py relays `/iphone/ws` -> `wss://localhost:8443/ws` and `/api/iphone/info` (QR), so the
  browser never touches the self-signed cert; selfcast registers as a "studio" and answers the phone's offer itself, asking for
  4k30 H.264 28 Mbps video with the phone mic muted (voice stays on the PC mic, raw). The Camera Studio's own window must be closed
  (it would answer the phone too). Clips from a 4K source record at 40 Mbps. Tested with a fake phone in headless Edge: 3840x2160@30
  reached the studio. Not yet tried with the real iPhone. `SELFCAST_IPHONE=host:port` overrides the server address.

- **Mics** (2026-11-25): two roles. Voice mic (voice lines, passage, room tone; the Razer headset, near) and clip mic
  (talking clips; the iPhone mic when the iPhone is the camera: same WebRTC connection, so it stays in sync with the
  picture, and the headset is never in the shot). The director says "headset on/off" when the role changes; room tone was
  moved to just before the voice section of `calibration`. iPhone audio = raw ('studio' mode), Opus forced to 256 kb/s CBR
  in the answer SDP. Each take is tagged with the mic it used (`tags.mic`).

## Calibration done: `20261125-163727_calibration` (reviewed 2026-11-25)
- iPhone portrait 2160x3840, 65/65 steps, every visual step ended good/100. Main look = black Junji Ito hoodie, glasses,
  grey joggers, warm room light ("window_day" label, really room light). 25 identity refs, front 0.90 vs the mean,
  expressions 0.73-0.89, profiles 0.44/0.54. Hero refs: face_front, expr_serious, expr_smile_teeth, waist_gesture, waist_front.
- **Headset visible** (Razer + green cable) in all L2_*/L3_* takes and O2_clip_talk -> tagged `headset: true` in the manifest
  (backup `manifest.json.bak-before-headset-tags`); identity.pack skips them. O2 stills (orange tee, label says
  "zara brown jacket") have no headset. L3 is not low light (labelled "middle light room midday").
- Voice was recorded on the **laptop Realtek mic**, not the Razer (voice_mic = Realtek): 9/12 voice takes "low_snr"
  (SNR 26-35 dB), all Whisper matches 0.92-1.0. English script only. ref_en = 10.2 s from voice_passage.
  Better clone later: re-record `voice_only` on the Razer (headset on is fine there: voice only).
- First test brief `selfcast/videos/first-test.json`: background = the calibration plate, b01 selfie cloned line, b02 the
  real recorded voice_line_1.

- **first-test results (v1, 18:27)**: b01 selfie, cloned voice (Chatterbox, Whisper 0.944, 6.96 s): frame identity 0.81,
  clip SyncNet **9.78**, identity min/median 0.50/0.58, 469 s. b02 "tripod" (real recorded line): Qwen framed it knees-up
  (identity 0.63) and LTX walked him toward the lens: face reshaped, identity 0.36/0.42, sync 6.02, 295 s.
  Fixes: clip prompt pins distance/framing; tripod frame prompt = cut at the belt; take ranking needs sync AND identity
  (median >= ID_OK, min >= ID_FAIL); captions always the brief's words on Whisper timing ("my A -Twin" bug).
  Also: Chatterbox + Whisper in the make.py process left ~5 GB on the GPU -> LTX stage 2 "aimdo memory compile error";
  `release_voice_models()` after the voice stage; any "memory" error -> ComfyUI restart + one retry; ia2v tail trimmed
  so clips stay <= 7 s.
- **first-test final (18:53)**: `selfcast/out/first-test.mp4`, 12.5 s 1080x1920. b01 selfie (clone) sync 9.78, id
  0.50/0.58; b02 **closeup** (recorded voice) sync 5.97, id **0.61/0.69**, frame 0.75. b02 iterations: wide "tripod"
  (ref waist_front, which is really full-length) -> knee-up frames + LTX walks him to the lens -> id 0.26-0.42;
  "closeup" with face_front ref -> id 0.55 but "from a phone on a stand" DREW a phone on a tripod in front of him;
  removing every phone/stand/tripod/camera word from frame + clip prompts fixed it. Rules: prefer selfie/closeup
  (big face holds identity; small body + big motion drifts); never name capture gear in prompts; small printed text
  (hoodie logo) gets scrambled by LTX. Cost: ~5-8 min GPU per 5-7 s beat incl. LatentSync + scoring.

## 2. Generation engine (`selfcast/engine/`, built 2026-11-25, runs in `C:\AI\selfcast-env`)
- `C:\AI\selfcast-env`: Python 3.12, torch 2.11 cu128, opencv, onnxruntime, faster-whisper, Chatterbox (installed
  `--no-deps`, multilingual: en + hi) and IndicF5 code (AI4Bharat, MIT per the model card), transformers 4.50.
  Face models in `C:\AI\selfcast-models`: YuNet (MIT) + AuraFace v1 glintr100 (Apache-2.0; not insightface's buffalo_l,
  which is non-commercial). Renders go to `C:\AI\selfcast-raw\<video>`.
- `identity.py`: `pack` = hero refs per step/lighting/outfit + face crops + mean embedding -> `me/identity/pack.json`;
  `score <img|mp4>`. Measured: same person 0.54-0.57, different people 0.06-0.12 -> ID_OK 0.45, ID_FAIL 0.35.
- `voice.py`: `refs` cuts a 6-10 s reference per language from kept voice takes (word boundaries, Whisper transcript);
  `say` = Chatterbox or IndicF5 (choice per language in `me/voice/choice.json`), Whisper-checked (>= 0.8 match, reroll);
  `ab` = test lines through every backend for the user to pick. Hindi models read Devanagari (scripts carry `check`).
- `sc_comfy.ia2v_clip`: realdrama's LTX-2.5 av_clip with the voice WAV encoded (LTXVAudioVAEEncode) and frozen by
  custom node `SCFreezeLatent` (C:\AI\ComfyUI\custom_nodes\sc_selfcast: zero noise mask of the latent's exact shape),
  re-attached in stage 2; the original WAV is muxed back. `debug_audio=` saves what the sampler ended with.
  First stand-in test (realdrama Kai still + edge-tts voice, 8.9 s at 1280x704): 665 s; natural talking, identity held
  (0.57-0.66 vs frame 0), but lip lock weak: MediaPipe lip-gap vs loudness corr 0.25 (random-timing baseline max 0.26);
  mouth opens more when loud (0.071 vs 0.052). Beats must stay <= 7 s (8.9 s ran 127 s/step in stage 2).
  **Verdict (SyncNet, `engine/syncscore.py`): frozen voice does NOT drive LTX-2.5 lips.** conf 0.74 and 0.52 (frozen) vs
  6.97 for LTX's own generated voice (offset -2). The freeze itself works: decoded audio after sampling == plain audio-VAE
  round trip (envelope corr 0.692 both). Lightricks: their dubbing pipeline targets LTX-2.3, not 2.5.
  ID-LoRA (voice+face identity in LTX, ComfyUI core node LTXVReferenceAudio) is LTX-2/2.3 only, research-only licence,
  24 GB+ VRAM -> not usable here. Plan now: LTX frozen-voice clip for motion/timing + LatentSync 1.5 mouth re-render
  (Apache-2.0, 8 GB, 256 px mouth; 1.6 needs 18 GB) in `C:\AI\latentsync-env`, scored by SyncNet. Fallback idea: LTX
  native speech (good lips) + voice conversion (RVC trained on the user's takes) to the user's timbre.
- **LatentSync works** (`lipsync.py`, `C:\AI\latentsync-env`: torch 2.11 cu128, numpy 2.2, diffusers 0.32.2,
  transformers 4.48, Gourieff insightface cp312 wheel with its unused face3d cython add-on stubbed in sys.modules;
  1.5 weights in `C:\AI\LatentSync\checkpoints-1.5`, whisper tiny copied to checkpoints/whisper). Stand-in, 8 s clip:
  20 steps/cfg 1.5 -> SyncNet 4.74; 30/2.0 -> 5.76; **40/2.5 -> 6.33** (LTX native voice 6.97), offset 0, ~2-2.5 min
  per 8 s clip. Expressions and identity kept; the redrawn lower face is a bit softer (256 px). LatentSync outputs
  25 fps and 16 kHz audio, so `make.py` muxes the original 48 kHz voice back and cuts at 25 fps.
  `make.py clips` = LTX frozen voice -> /free -> LatentSync 40/2.5 -> mux -> SyncNet + identity; up to 2 takes, keeps
  the best (SYNC_OK 5.5).
- Voice backends tested on a stand-in reference: Chatterbox en 5.3 s, Whisper match 1.0 (53 s incl. first load);
  hi 6.5 s, match 0.86 in 10 s (a vowel slip: हफ्ता -> हाफता). IndicF5 (`ai4bharat/IndicF5`) is a GATED HF repo: the user
  must accept its terms on huggingface.co and `huggingface-cli login` before it can download. faster-whisper's file
  decoder breaks with new PyAV (`metadata_errors`), so `voice.words` passes 16 kHz samples instead of a path.
- `syncscore.py` (selfcast-env): SyncNet via C:\AI\LatentSync eval code. Two Windows fixes: cv2 'mp4v' writer makes 0-byte
  files (FrameWriter = JPGs + ffmpeg), and PATH's Python312\Scripts\ffmpeg.exe is ancient (aac "experimental") -> it puts
  imageio's ffmpeg first (`C:\AI\selfcast-models\bin`). Guide: real footage ~7-9, < 4 = lips not following.
- `make.py <brief> voice|frames|clips|cut|all|redo bNN <stage>|status`: brief = `selfcast/videos/<name>.json`
  (format 9:16/16:9, lang, background, look {lighting, outfit}, beats [{line, check, shot selfie|tripod|wide, act, voice}]).
  Frames = Qwen-Image-Edit-2511 (canvas = background cropped to the format, image 2 = hero ref), best of 3 seeds by identity.
  Cut = concat + ASS captions (Nirmala UI, 2-4 word chunks from Whisper timings; Hinglish re-timed to the Roman words).
  Not run end to end yet (needs the calibration library).

## 2b. Original plan notes
1. **Identity pack**: hero refs per lighting/outfit from the library + an ArcFace (InsightFace) embedding = the "is it me?" yardstick.
2. **Script**: idea -> hook-first script -> beats of 3-6 s (a line, shot type selfie/tripod/b-roll, a gesture, a lighting label).
3. **Voice**: the user's own voice. Either a voice clone trained on `voice/` takes (model chosen per language; en vs hi/Hinglish) or the user
   records the lines in the studio (`voice_only`-style plan with the script as lines). The realdrama rule "LTX generates the audio" does NOT apply.
4. **First frames**: Qwen-Image-Edit-2511 (installed) puts the user (hero refs matching the scene's light) into `backgrounds/<bg>`.
5. **Clips**: LTX-2.5 image + audio -> video, with the voice WAV frozen as the audio latent (community IA2V method). 12 GB: ~7 s at 1280x704.
   Motion clips from the library (`clip_talk`, `clip_idle`, gestures) are the reference for how the user moves.
6. **QC**: ArcFace similarity per clip vs the refs, Whisper sync, the jitter check (see realdrama/CLAUDE.md); reroll failures.
7. **Edit**: jump cuts, captions, b-roll, music, seamless loop for reels, 9:16 / 16:9 export.
Upgrade if identity is weak: a Z-Image LoRA trained on the kept stills.

## Tools checked (2026-11-25)
- **Subtitle Edit** (the "Speech to text" window in the user's screenshot): source + Debug build at
  `G:\halfbackup(TOP)\Downloads\subtitleedit\src\ui\bin\Debug\net10.0\SubtitleEdit.exe` (.NET 10 is installed, so it runs).
  Useful as a manual caption editor (fix words and timing, translate, export SRT). Their setting was Whisper CPP on CPU with tiny.en,
  the least accurate combination; use large-v3-turbo (or the Purfview Faster-Whisper-XXL engine with CUDA). Our pipeline already runs
  faster-whisper itself (studio QC, realdrama check), so it is optional.
- **openshorts** (Desktop): long video -> 9:16 shorts (faster-whisper, scene detection, Gemini picks moments, reframing, hooks).
  Useful later to cut our 16:9 YouTube vlogs into reels; needs a Gemini key + Docker. Its subtitle/reframe modules are reusable.
- **open-edit** (VEED): agent-driven caption/motion pipeline, but Apple Silicon macOS only (Windows "planned"). Not usable here.
- **OpenCut**: the repo is mid-rewrite (Rust core, not runnable yet); the classic web editor at opencut.app is only for manual trims.
- **auto-subtitle-generator**: an Android app (whisper.cpp on the phone). Use it on the phone; it is not part of the PC pipeline.
- **toyxyz_RGBMocap**: video -> skeleton (FBX/BVH) for 3D characters; no identity, ~78 GB, tested only on an RTX 5090. Skipped.

## Rules
- Instagram and YouTube want realistic AI content labelled. Tell the user, and let them decide.
- The capture library is biometric data: local only, gitignored, never into Flayel/artifacts/uploads.
