# memelive: "Famous Animal Memes, But They're Real Videos" (16:9, ~10 min)

Each famous animal meme is recreated as its iconic photo (Z-Image, look-alike animal, no trademarked names) shown
frozen for 1.6 s with an Impact caption, then the photo comes alive as one LTX-2.5 image-to-video take with its own
sound (the unseen owner reacting is usually the punchline). A `then` take starts on the exact last frame of the first
take, so the two play as one unbroken shot. Nothing is cut inside a meme. The only cuts are between memes, on the
shutter flash.

- `memes.py`: CAMS (16:9 looks) + MEMES in playing order (id, title, top/bot caption, cam, photo, act, sound, lines, sec, then, sting).
- `make.py`: stills -> pick -> clips -> qc -> sheets -> cut. Reuses `realdrama/engine/comfy.py` (headless ComfyUI on C:\AI).
  Clips are 1280x704, max 7 s (the 12 GB budget), `img_strength` 1.0 (frame 0 = the photo), LTXVPreprocess compression 10.
- Raw files on NVMe: `C:\AI\memelive-raw\` (stills, clips, state.json, qc.json, contact*.jpg, sheet*.jpg). Output `memelive/out/`.

## Commands (run from the repo root)
```
.venv\Scripts\python.exe memelive\make.py stills            # then look at C:\AI\memelive-raw\contact1..4.jpg
.venv\Scripts\python.exe memelive\make.py pick m05=b
.venv\Scripts\python.exe memelive\make.py reroll m05
.venv\Scripts\python.exe memelive\make.py clips              # ~3-4 min per take on the RTX 5070
.venv\Scripts\python.exe memelive\make.py qc                 # flags CUT / PULSE / BLUR / FLICKER / WOBBLE / LINE
.venv\Scripts\python.exe memelive\make.py sheets             # 6 frames per take, flagged ones in yellow
.venv\Scripts\python.exe memelive\make.py reclip m05         # take A (and its B); `reclip m05b` = only B
.venv\Scripts\python.exe memelive\make.py cut
```

## Prompt lessons
- Still prompts must never say "smartphone", "video" or "filmed by": Z-Image drew a phone around 50 of 54 photos.
  Stills say "a candid real-life photograph ... fills the whole image edge to edge"; only the LTX motion prompt says video.
- Big actions (charging, flapping wings, jumping off, walking out of frame) give blur, invented camera cuts, morphs or a
  new animal in the B take. Keep the animal in place ("stays in the same spot / the view never moves") and put the
  joke in one small beat plus the off-screen voice. The goose charge (m54) failed 3x and was dropped (clips in rejected/).
- Never place the unseen speaker somewhere visible ("a voice from the doorway" made LTX draw a man there); say
  "from behind the viewer".
- m21 was trimmed to 5.6 s by hand (the pancake vanished at 5.9 s); the full take is in rejected/m21-full.mp4.

## QC (the user's bar: no cuts inside a clip, no jitter, no blur, actually funny)
- CUT: a frame-to-frame change > 5x the clip's median motion where the colour histogram changes too (LTX invents cuts).
- PULSE: sharpness of every 8th frame vs the rest < 0.85 (the old tiled-decode jitter; should be ~1.0 with LTX_DECODE 64/16).
- BLUR: median sharpness of the last two thirds < 0.45 of frame 0. FLICKER: frame-to-frame sharpness noise.
- WOBBLE: global shift that is not part of a smooth move (handheld jitter / warping), px at 640 wide.
- LINE: Whisper score of the scripted line < 0.6 (or words heard in an animal-only take).
- `reclip` deletes the old takes at once, so never run `cut` while a reclip is going (the cut dies on the missing file).
- Then eyeball the sheets: morphing faces, extra animals/people, props that vanish. Reclip anything that fails.
