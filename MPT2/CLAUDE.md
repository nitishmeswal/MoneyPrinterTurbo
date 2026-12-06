# MPT2 — measured, stage-ordered, retraceable generation engine (started 2026-12-01)

The user asked for the core of how generation runs on their RTX 5070 and a faster, more reliable, retraceable pipeline,
proven with real profiling, plus a new show built on it (TURBO TOLI, `shows/turbotoli/`).

## What the GPU actually does (measured 2026-12-01, not estimated)
RTX 5070: GB205, sm_120, 48 SMs, 12 GB GDDR7 @ 672 GB/s, PCIe Gen4 x16 on this board (card is Gen5), power limit set to
190 W (card TGP 250 W). Whitepaper peaks (dense): FP4 493.9 TFLOPS, FP8 123.5, BF16 (FP32 acc) 61.7.
LTX-2.5 22B distilled NVFP4 DiT = 17.8 GB, Gemma-4 12B text encoder = 14.3 GB, RAM = 31 GB.

Kernel profile of one warm stage-1 step, torch 2.11 **cu128** (bench/profile/cu128/call_3.json):
- the FP4 tensor-core GEMM *does* run (`cutlass3x_sm120_bstensorop…block_scaled_ue4m3xe2m1`) but is only 5% of GPU time
- **77% of GPU time = ~62,000 tiny elementwise kernels** (rshift/and/xor/add/max): eager-mode NVFP4 activation
  quantization, because ComfyUI disables comfy-kitchen's fused CUDA backend below cu130 (comfy/quant_ops.py)
- GPU busy only 57% of the step: it waits on Python launching those kernels
Live intime run: ComfyUI 24.4 GB private / 2.7 GB resident (DiT in the pagefile), RAM min 2.1 GB, stage-2 step 13–108 s
(avg 36.6 s over 30 clips) = RAM thrash.

## Fixes, in order of measured effect
1. cu130 env (`engine/setup_env.py`, C:\AI\mpt2-env) -> fused NVFP4 kernels. Old C:\AI\comfy-env untouched.
2. Stage-ordered rendering (`engine/render.py`): one model family resident at a time; Whisper runs with ComfyUI stopped.
3. Preview-then-final: stage 1 (+cheap preview) for all shots, Whisper-check, stage 2 only for approved.
4. Content-addressed keys (`ltx.shot_key`) + trace per stage (`engine/tracelog.py` -> runs/<show>/trace.jsonl).
Rust was considered and rejected: the time is in CUDA kernels and unfused launches; fusion (cu130) fixes that, a
language rewrite of the orchestration would not.

## Layout
- `comfy_nodes/mpt2_nodes` -> copied into C:\AI\ComfyUI\custom_nodes on start: MPT2SaveAV/LoadAV (exact latents),
  opt-in kernel profiler (env MPT2_PROFILE_DIR, MPT2_PROFILE_CALLS).
- `engine/comfyctl.py` start/stop ComfyUI under env cu128|cu130; refuses to restart it under another GPU job.
- `engine/ltx.py` LTX two-stage recipe split at the stage boundary (same nodes/seeds/sigmas as realdrama av_clip).
- `engine/bench.py` A (old single graph) / B, Bf (split, cu128) / C (split, cu130) + compare -> bench/results.json.
- `engine/render.py` season renderer (stills -> pick -> previews -> check -> finals), raw files on C:\AI\mpt2-raw.
- `shows/turbotoli/` STORY.md (bible) + season.py (source of truth: 10 parts, stock sequences).

## TURBO TOLI production lessons (2026-12-01, first full season on MPT2)
- Measured: stills ~11 s, Gemma encode ~3 s/prompt (loaded once), stage 1 + preview ~17 s, Whisper check on GPU
  ~0.5 s/clip (131 clips in 57 s; needs comfy-env's torch\lib CUDA-12 DLLs), stage 2 + decode ~39 s, cut ~70 s/part.
  RAM never under 3.1 GB, pagefile growth 0.0 GB. Old pipeline (intime) = ~215 s per clip.
- Image/video models default to another studio's living-car look (cartoon eyes in the windshield). Car mode is
  FACELESS; never put eye/mouth/smile/stare words in a car action; LTX still grows faces on SPEAKING cars and on
  background autos -> clip prompt v3 (render.clip_prompt v=3, per-shot state["pv"]) + facescan.py review of every
  final (frames at 50/80/100%). v3 roughly halved face morphs; the rest were fixed by editing the still.
- Names in CAPS inside prompts get painted on signs -> SHORT/SHORT_R visual tags. "heroine" draws a human woman.
- Creature words pull franchise characters: "gremlins" drew another studio's yellow minion characters; "blue truck
  armour" on a robot drifted toward a famous blue truck robot. Describe the machine/silhouette instead (scrap
  crawlers with red bulbs; dome helmet + tarp cape).
- Naming auto-rickshaws in the world line turned other heroes into autos -> WORLD_CARS for shots without Rani.
- When rerolls keep failing on the same wrong object (vehicle type, people inside, windshield eyes), stop rerolling:
  Qwen-Image-Edit the still (rc.edit, ~45-60 s) with a plain change instruction + "keep everything else the same".
- Prompt wording is versioned: never edit v1/v2 text while shots rendered with it can still re-render (cached
  conditioning + stage-1 latents depend on it); add a new version instead.

## Rules
- Never restart ComfyUI or run model tests while another LTX job runs (comfyctl.busy_jobs guards this). The user paused
  intime + Dexter on 2026-12-01 (realdrama/series/intime/PAUSED.txt); peer session moneyprinterturbo-61 agreed.
- Run video-qc on every output; "same quality" is measured (frame diff / sharpness / Whisper), never assumed.
- TURBO TOLI is original IP: sentai genre + living vehicles, never another franchise's names/designs; faces are
  headlights + bumper, never on the windshield.

## SHAKTIMAAN vs KILVISH (2026-12-01): 1-min photoreal fight short, `shows/shaktimaan/`
- `film.py` (bible + stages: cast/costume/stills/fix/faces/previews/redo/check/finals/sheet/cut) + `cutfilm.py` (TRIM per shot,
  MIRROR for screen direction, hook title slam, Whisper-timed Hinglish subs, realdrama score cues ducked, sfx hits, end card).
  Raw C:\AI\mpt2-raw\shaktimaan, out MPT2/out/shaktimaan/shaktimaan-vs-kilvish.mp4 (61.5 s). ~1 h wall clock end to end.
- Costumes from the user's reference photos, faces original (no actor likeness): the photo is used neck-down only
  (Qwen-Edit costume pass); Shaktimaan gets a trimmed beard, Kilvish a gaunt face.
- Z-Image: with LOOK first and the moment last every shot came out as a posed full-body figure -> moment/framing FIRST,
  upper-body cast text for close-ups. "chalk-white face paint + black eye make-up" drew a famous comic avenger's face.
- Qwen face pass shaved the hero's beard in 6/8 shots and gave the villain glowing eyes -> unused; raw stills were consistent.
- Hindi dialogue on LTX: Whisper 0.88-1.00 on every line first try with "speaking Hindi in a strong Indian accent".
- Fight rules that worked: one motion per clip, cut on impact, post shake/flash; see video-qc lessons 2026-12-01.
