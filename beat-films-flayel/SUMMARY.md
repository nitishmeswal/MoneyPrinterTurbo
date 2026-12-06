# FLAYEL beat-films: 400 beat-synced explainer ads. Summary and comparison

**Output:** `out/`, 400 files, all 1080×1920 at 30 fps. The full list with lengths is in `out/INDEX.md`; the QC table is `out/QC.md`.
- **200 full films** (`<topic>-<world>.mp4`, 30–53 s): 20 topics × 10 song worlds.
- **200 15-second cut-downs** (`<topic>-<world>-15s.mp4`, 12.6–14.6 s): hook → the bird lands on the song's biggest drop → one
  real product shot → flayel.com end card.
- **Audio:** no voice. Each film plays the song's **instrumental** (vocals removed with Demucs), mastered to -15.0 … -12.6 LUFS.

## What was made
- **Series A (A01–A10): what Flayel is and why.**
  1. Your AI forgets
  2. Not another AI tool
  3. Models change, your vision stays
  4. One memory, every AI
  5. The 15-minute context dump
  6. Projects die quietly
  7. Your IDE reads it
  8. A score you can't fake
  9. The Crown
  10. The bird on every page
- **Series B (B01–B10): start here, for beginners and builders who don't write code.**
  1. Say it, don't type it
  2. Your first five steps
  3. What goes in a Project Brain
  4. Pick how your memory thinks
  5. Shower thought to shipped
  6. Not a coder? Still a builder
  7. Switch AIs without starting over
  8. Plan my week
  9. Locked tight
  10. Day 1 to day 7
- **10 song worlds:** noir/Trunks, track/Victory Lap Five, pulse/GRIT, cctv/NO TRESPASSING, scrapbook/Tour, truck/Maruti,
  ember/Blood Sweat & Tears, vhs/Instant Crush, particles/SPITFIRE, doodle/Namastute.
- **Every full film follows 12 beat-locked slots:** hook → the problem on real UI → the drop → stat → b-roll → the bird sting →
  "everything connects" → product proof → themed Vox insert → second proof → callback → end card.

## Last time vs this time
| | beat-films v2 templates (11-22) | FLAYEL, EXPLAINED Vox reels (11-29) | first 100 films (12-02) | **now: 400 films** |
|---|---|---|---|---|
| scope | 20 template films | 37 narrated reels | 10 topics × 10 songs | **20 topics × 10 songs + 200 15 s cut-downs** |
| audience | none | builders | what Flayel is | **+ beginners and builders who don't write code (Series B)** |
| music | full songs | TTS narrator + synth | full songs (vocals) | **instrumentals** (Demucs), same beat grid |
| product shots | placeholders | stills | real recordings, cropped by eye | **real recordings and new screens, each framed statically on everything the scene shows; every frame checked** |
| props | drawn in code | Z-Image + rembg | 24 world props + 100 Vox props (GPU) | **+100 Series B Vox props**, themed per world |
| b-roll | none | none | 10 MPT2 LTX shots | **+10 Series B shots** (faceless), exactly 30 fps |
| QC | contact sheets | vqc + Whisper | vqc + loudness | vqc + loudness on all 400, **full-path crop check + per-screen sheets from the renders** |

## Product shots (asked for twice: "cut them accurately", then "what about the correct cutting out of product use snapshots?")
The first fix snapped each crop's start and end box. Checking the RENDERED films showed that wasn't enough:
**15 of 25 product screens still cut text partway through a scene.**
- **Pans:** the week plan and dashboard sliced day columns and project cards mid-move.
- **Scrolls:** the Overview page scrolled a card off the edge in long scenes.
- **Late changes:** the voice panel filled in past the edge, and one recording ran past its end.
- **Light text:** the landing headline's gradient was too light for the detector, so the snapper sliced it.

The fix:
- Every product screen is now framed **once, statically**, on the union of everything it shows during its scene. Recordings freeze before
  they scroll or end. Two-part shots (form → result, page → toast) hold each view with a ≤0.7 s push between them.
- `path_check.py` re-checks the box every 0.15 s at each film's real scene length.
- `proof_sheets.py` cuts the product card out of every rendered film for a visual check.
- Result: **25/25 screens clean in every frame.** One deliberate exception: the insight toast is docked on the recording's real bottom edge.
- The rule and both checkers are in the video-qc skill.

## Defects found and fixed in this round
- **The disk filled mid-render.** Each Remotion render left a 2.3 GB bundle in %TEMP% (41 GB). Now one bundle per run, deleted after.
- **b-roll:**
  - b07 had an Apple-style logo, removed with Qwen-Edit (plus the seam it left on the edge).
  - b01 showed an out-of-focus cheek in a corner, cropped out.
  - b03 had a second pair of hands sweep over the lens, so it was regenerated.
- **Vox props:** 6 of 100 were wrong (missing object, a camera instead of a rocket, printed text, painted numbers), all regenerated.
- **Layout:**
  - B01's truck-world payoff overflowed its panel.
  - The noir evidence labels in Series B said "THE CHAT / THE BUILDER", copied from Series A.
- **LTX + renders + cut-outs at once ran out of RAM.** The render queue now pauses (`out\PAUSE`) while LTX runs.

## Final QC (all 400)
- **Audio:** every file has audio. No silence, no clipping, no A/V mismatch. -15.0 … -12.6 LUFS.
- **Motion flags:** the remaining vqc flags are intended motion: the bird's flight (most of them), spinning headlines, the finish-line
  wipe, beat-locked march/ECG/bulbs, the end-card fade, and the truck grain.
- **Steady scenes:** flags on product screens and b-roll were checked in consecutive frames. They come from the card's settle-in spring and
  the camera push, smooth with no jitter.

## Before paid use
- **Music rights:** removing the vocals does **not** clear the music. The instrumentals are still the original songs' compositions
  and recordings, so YouTube ads may get Content ID claims. Swap in licensed or royalty-free tracks; the engine re-cuts any song.
- **Bumper ads:** YouTube **bumper** ads are 6 s max. The 15 s cuts fit Shorts, Reels and 15 s non-skippable in-stream ads.
  A 6 s bumper cut (hook → bird → flayel.com) can be added to the director.
- **Old versions:** the vocal versions of the first 100 films are kept in `out/_v1_vocal/` (~5 GB) and can be deleted.
