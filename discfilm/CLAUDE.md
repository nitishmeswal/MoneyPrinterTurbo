# discfilm: read a movie in chunks, recast the hero, pack it back, burn it to a DVD

The founder's "cleaning a shoe" experiment (2026-11-26): take a movie (a file now, a burned DVD later), read it in
shots / <=8 s chunks, replace the main character with one of our own characters, put it back together with the
original sound, and burn the result to a blank DVD-R that plays on the PS2 (SCPH-90004 = European/PAL DVD player).

First test: `projects/bnd_esu.json` = Spider-Man: Brand New Day (2026) 0:45:30-0:48:15 (ESU lecture hall + campus
walk-and-talk), Peter -> **Kai** from POWER LEVEL: 4 (realdrama). The source is a downloaded rip: the output is a
private experiment only, never posted or put in the repo.

## Pipeline (`engine/`, run with `C:\AI\comfy-env\Scripts\python.exe` from `discfilm/engine`)
| step | script | what |
|---|---|---|
| read | `read.py <name> <src> <start> <end>` | frame-exact master `source.mp4` + untouched `audio.flac`, shot cuts, chunks, `manifest.json`, `shots.jpg` |
| pick | `picker.py <name>` | first frame of each shot with a 10% grid -> write hero points `[x, y]` into `projects/<name>.json` |
| cast | `cast.py kai` | Qwen-Image-Edit re-poses the show still on a plain wall, padded to the gen aspect (960x400) |
| prep | `prep.py <name> [shots] [--force]` | SAM 2.1 hero mask (grown up for taller hair), DWPose skeleton, 512 face crop, masked background, `qc.jpg` |
| plate | `plate.py <name> [shots] [--force]` | ProPainter erases the actor (tight mask) -> clean plate of REAL background + `known` map + `wanbg.mp4` |
| edit | `gen.py <name> [shots] [--redo]` | Wan 2.2 Animate 14B Q4 GGUF replacement mode on `wanbg`, 77-frame windows chained with 5 continue frames |
| matte | `matte.py <name> [shots]` | YOLO11-seg finds the new character in Wan's output, guided-filter soft alpha (hair edges) |
| pack | `pack.py <name> [--compare]` | layers: original -> real plate (Wan bg only where never filmed) -> character (colour + grain matched) + original audio |

## Realism rule (the founder's main ask, 2026-11-26)
The space the old actor leaves must look real. So Wan is only trusted for the character itself: the background
behind him comes from the real footage (ProPainter clean plate) wherever the set was ever filmed; Wan's background
is used only where nothing real exists (e.g. a static close-up). `plate_trust` in the project json marks shots whose
plate was checked by eye (camera pans fool the pixel "ever revealed" test).

Big files: `C:\AI\discfilm-raw\<name>\` (NVMe). Models: `setup/get_models.py`.

## Status (2026-11-27, bnd_esu)
- Done: read (32 shots), cast (Kai ref), prep for sh001/sh003/sh016/sh020 (+ older prep for the rest), plates for
  sh003/sh016/sh020. Matte + pack written, not yet run.
- First Wan Animate run (sh003) crashed the GPU driver mid-sampling (nvlddmkm event 153, "GPU is lost", ~46 s/step,
  4.4 GB loaded / 6.8 GB offloaded). Needs a reboot. Next: check temps/power, retry sh003 alone, then the batch:
  `prep.py bnd_esu --force` -> `plate.py bnd_esu --force` -> `gen.py` -> `matte.py` -> `pack.py --compare`.

- 2026-11-27 retry (49-frame windows, --reserve-vram 1) crashed the same way: GPU at 77 C / 244 W (limit 250),
  Fatal "Aborted" inside ComfyUI-GGUF ops.py `.to` (async weight copy) at sampler step 2-3. Now gen.py starts ComfyUI
  with `--disable-async-offload --disable-pinned-memory --disable-dynamic-vram --reserve-vram 1.0` (SAFE_FLAGS);
  ComfyUI must be started fresh by gen.py after a reboot (do not start it by hand without those flags).
  Optional `setup/safe_gpu.cmd` (admin) caps the card at 190 W. If it still crashes: move to a cloud GPU.

- 2026-11-27 with SAFE_FLAGS + 190 W cap: Wan Animate runs (sh003: 49f window 255 s, 41f 225 s, GPU 46-53 C, 100-130 W).
  But fed the clean plate as background it drew NOBODY (copied the empty set): Wan must get `bg.mp4` (character area
  black); the clean plate is only used in pack.py behind the character.

- 2026-11-27 fixes after the founder saw jitter + blur (approved previews gate the full run: `"approved": true`):
  workspace crops per shot (prep crop.json; Kai at 0.6-0.8x native instead of 0.5x), SAM 2 matte tracked through
  the shot + 5-frame vote, one colour grade per shot, frame-edge snap; voice: audio.py converts only the hero's lines
  (hand-labelled `voice_hero_at`) to Kai's voice with Chatterbox VC -> audio_kai.flac (Kai-likeness 0.66 -> 0.82).
  Before the full run: `prep.py bnd_esu sh016 --force` (made before the edge snap).

- 2026-11-27 during the full run, QC (video-qc skill) caught: sh001/sh017 tracked a hand / nothing (fixed: box-seeded
  re-track + fallback, `tools/mask_scan.py`), sh007 back-of-head shot rendered FACING the camera (back_view config
  helped sh011, not sh007). TODO after run_all finishes: `cast.py kai_back` (Qwen edit, needs the GPU free), then
  `gen.py bnd_esu sh007 --redo` (+ any of sh017/sh019/sh021 that face the camera), `matte.py ... --force`, `pack.py --compare`.

- 2026-11-27 19:46 DELIVERED (private): `C:\AI\discfilm-raw\bnd_esu\out\bnd_esu.mp4` (2:45, 1920x800, 5.1 with Kai's
  voice) + `bnd_esu_compare.mp4` (original top / Kai below). 26 hero shots. Final QC via the video-qc skill: no
  shimmer/jitter, orientation matches, audio clean + in sync; known limits: Kai softer than the film in wide shots
  (0.5-0.8x render scale), invented hand in sh011. Project json now carries back_view / silhouette / plate_trust per shot.
  Next (when a USB DVD writer exists): DVD-Video authoring (PAL 720x576 anamorphic, region-free) + burn for the PS2.

- 2026-11-27 after delivery the founder asked why not all of it went through: sh015 (1:09-1:13, wide through the
  archway) still had Peter walking with the professor - never picked (first frame = extras by a pillar), and the
  thumbnail scan was too small to show him. Added `sh015` + `tools/unpicked_scan.py` (sheet of every unpicked shot
  with people boxed; look at it before rendering and before delivery). Remaining unpicked shots sh000/005/026/028/030
  are the professor only (sh005 = his wrist gadget insert).
- sh015 has dark glove-like hands (small figure, hands in shadow, no hand keypoints). A `shot_prompt` redo was worse
  (shorts, socks), so out/ was restored from `keep/bnd_esu_v27a*.mp4` (the first sh015 render). CAUTION:
  `gen/sh015.mp4` + its matte now hold the WORSE redo, so a plain `pack.py` would bring it back: redo sh015 first
  (e.g. with a full-body Kai reference) or copy keep/ over out/ again. Always back up out/ before a --redo.

## Lessons so far
- Pick hero shots from the WHOLE shot, not its first frame: run `tools/unpicked_scan.py` after picker.py.
- Shot cuts: histogram distance misses shot/reverse-shot close-ups with the same colours; a one-frame
  pixel-difference spike (3x its neighbours) catches them.
- DWPose in close-ups invents the out-of-frame body: joints get pinned to the detection box edge and hands appear on
  faces. `prep.clean` drops box/frame-edge joints, hands without a visible wrist, and over-long bones.
- onnxruntime-gpu needs `os.add_dll_directory(torch/lib)` for cuDNN 9.
- `C:\AI\...` deletes are blocked for the agent: re-runs overwrite (`--force`, `--redo`) instead of deleting.
