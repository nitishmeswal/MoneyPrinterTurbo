# animalcam: "Ranking The Funniest AI ___ Videos" shorts

Vertical shorts of fake doorbell / CCTV / bodycam / dashcam footage of animals doing absurd human things, in the
viral "Ranking The Funniest Sora AI Dog Videos (Last One Is The Funniest)" format (reference: `C:\AI\Ranking-Funniest-Dog-SnapYT.App.mp4`).
Original gags only; no weapons (the reference's "hood dog with a gun" is not our style).

## How it works
- `shorts.py`: CAMS (camera looks: still prompt, motion prompt, timestamp template) + SHORTS (`dogs`, `cats`, `wild`),
  5 clips each: id, rank, label, emoji, colour, cam, still, act, sound, lines [(who, voice, text, delivery)], sec.
- `make.py` reuses `realdrama/engine/comfy.py` (headless ComfyUI on `C:\AI`): Z-Image first frame 768x1408 ->
  **LTX-2.5 image-to-video with its own audio** at 704x1280 (barks, crashes, the unseen owner / cop voice). No TTS, no music.
- Cut: clips play rank 5 -> 1, scaled to 1080x1920, each clip levelled, overlay = title, list that fills in (label slides in),
  cam timestamp (CCTV/bodycam/dashcam only), "Comment your favorite one down below" over the last 3.6 s.
  The last 10 frames dissolve into the opening (seamless loop, see daily-posts/seamless.py idea). Output `animalcam/out/`.
- Raw files on NVMe: `C:\AI\animalcam-raw\<short>\` (stills, clips, state.json, check.json, contact.jpg).

## Commands
```
.venv\Scripts\python.exe animalcam\make.py all stills          # then look at C:\AI\animalcam-raw\<short>\contact.jpg
.venv\Scripts\python.exe animalcam\make.py dogs pick d5=b
.venv\Scripts\python.exe animalcam\make.py dogs reroll d5
.venv\Scripts\python.exe animalcam\make.py all clips           # ~2.5-4 min per clip on the RTX 5070
.venv\Scripts\python.exe animalcam\make.py all check           # Whisper: the line was said; animal-only clips have no words
.venv\Scripts\python.exe animalcam\make.py dogs reclip d4
.venv\Scripts\python.exe animalcam\make.py all cut
```

## Prompt rules
- Say the camera never moves (doorbell/CCTV) or bobs with breathing (bodycam).
- Animal-only clips: "Nobody speaks; there is no human voice" + "Animals make only real animal sounds and never talk".
- The funniest beat is usually a human voice reacting (owner through the cam speaker, the cop, the cashier) in the last clip.
- Unseen speakers: say "who is never seen"; visible speakers get "in perfect lip sync".
- Don't run this while the realdrama episode is rendering: both use the same ComfyUI/GPU (jobs just queue, but the
  LTX/Z-Image model swaps thrash 32 GB RAM).
