---
name: video-qc
description: Quality-check rendered or AI-edited videos in this studio for the tells the founder rejects - jitter, blur, flicker, wobble, invented cuts, decode pulses, generation-window seams, a pasted-in/soft replaced character, shimmering cut-out edges, ghost/half-transparent hair, leftover strips of a replaced actor, morphing faces, extra people, vanishing props, gibberish text, bad lip-sync, wrong or garbled converted voices, clipping and A/V drift. Use it whenever a video is finished or previewed and before it is shown, delivered, posted or approved (discfilm character swaps, realdrama/LTX episodes, memelive/animalcam takes, voxstyle, flayel or recaphub films, shorts), and whenever the user says QC, check the video, review the output, "is it good", jitter, blur, "looks fake", "AI slop", or asks you to revisit a final output.
---

# video-qc

The founder judges videos frame by frame and has rejected work for: cuts inside a clip, jitter, blur, a character that
looks pasted on, half-transparent hair, a strip of the old actor left at the edge, and voices that sound wrong. This
skill finds those BEFORE he does: first remember (lessons log), measure (script), look (whole video + sheets + zoom
strips), listen (audio), report with timestamps and a fix for every problem, then write what was learned back.

## 0. Remember first, stay open

Read `references/lessons.md` before anything else. It is the studio's memory of every defect found so far, which
ones the script catches and which only eyes (or the founder) caught. Look specifically for the "eyes" and "founder"
entries that match this kind of video: those are the ones a metric will not warn you about.

The tables and checklists below are a floor, not a ceiling. They hold what has gone wrong before; the next problem
may be something nobody has listed yet (a wrong-coloured sky, a hand with six fingers, a subtitle typo, a jump in the
music, a logo in the corner, an aspect ratio that crops a head). So besides running the checks, watch it the way the
founder will: start to finish, at full size, asking "what would make someone say this looks fake, cheap, or broken in
the first five seconds?" Both small tells (a one-frame pop) and big ones (the whole character looks pasted on, the
story beat doesn't land, the audio is from the wrong scene) count. Report anything that bothers you even if no rule
names it, and say plainly when you are unsure rather than leaving it out.

## 1. Measure

```
C:\AI\comfy-env\Scripts\python.exe .claude\skills\video-qc\scripts\vqc.py <video> [--stacked | --ref <original>] [--cuts-ok]
```
- `--stacked`: compare videos with the original on top and the edit below (discfilm `*_compare.mp4`, `*_preview.mp4`).
- `--ref FILE`: the untouched original as a separate file (same length and frame rate), e.g. discfilm `source.mp4`.
  Either one turns on the COMPARE checks (what the edit changed). Without them only the single-video checks run.
- `--cuts-ok`: the video is an edited sequence. Leave it off for one generated take, where ANY cut is invented.
- Output in `<video>_qc/`: `qc.md` (table), `qc.json`, `sheet_NNN.jpg` (6 frames across each shot),
  `zoom_NNN.jpg` (6 CONSECUTIVE frames from mid-shot, centre crop, enlarged). It streams the video once; a 3-minute
  1080p video takes a few minutes on CPU. It does not need the GPU, so it can run during renders.

## 2. Read the flags

| flag | what it measures (at 640 px wide) | threshold | usual cause -> fix |
|---|---|---|---|
| invented cut | a one-frame change >3x its neighbours (or histogram jump) inside one take | any, unless `--cuts-ok` | LTX/Wan invented a new angle -> reclip with "one continuous take, the view never moves" |
| PULSE | sharpness of every 8th frame vs the rest | < 0.85 | tiled VAE decode with a short temporal tile (realdrama: `VAEDecodeTiled temporal_size=16`) -> decode 64/16 |
| PERIODIC every N | repeating spike in frame difference | strong peak | generation-window seams (discfilm windows: 49 f, seams every ~44 f) -> more continue frames / crossfade the overlap |
| BLUR-DRIFT | median sharpness of the last 2/3 vs the first frames | < 0.45 | image-to-video detail fading from the start frame -> shorter clip, lower LTX img compression, restore pass |
| SHARPNESS-FLICKER | frame-to-frame sharpness noise | > 0.08 | model flicker or per-frame processing -> look at the zoom strip |
| WOBBLE | global frame shift that is not a smooth move | > 1.5 px | generated camera shake / warping -> reclip, or stabilise |
| SOFT (compare) | sharpness of the changed region vs the original there | < 0.70 | character rendered too small then upscaled (discfilm v1: whole frame at 960x400, face 60 px) -> render in a crop around the actor (workspace) |
| EDIT-FLICKER (compare) | brightness pumping of the changed area vs the same area in the original | > 2.5x | per-frame colour matching -> grade once per shot |
| EDGE-SHIMMER (compare) | share of the edit's outline that changes per frame | > 20% | per-frame cut-out masks (discfilm v1: YOLO per frame -> shimmering, see-through hair) -> one tracked SAM 2 matte + frame vote |
| EDGE-STRIP (compare) | unchanged band at a frame edge right next to the edit | median > 0.25 | crop/workspace box stopping short of the frame edge leaves the old actor visible (discfilm sh016) -> snap boxes to the edge |
| audio CLIPPING / LENGTH | peak at 0 dB / audio vs video duration | any / > 0.1 s | mix level / mux -> fix in the mux, never re-time picture |
| audio SILENT | mean volume of an existing audio track | < -45 dB | a cut/fade on the wrong clock (flayel beat-films 2026-12-02) -> check the audio cut, re-render |

Before trusting any COMPARE number, check the untouched shots: they must show no compare values (nothing changed).
If an untouched shot shows shimmer or a soft/sharp ratio, edit and original are misaligned (it happened with the 2013
ffmpeg on PATH; vqc.py now decodes with imageio-ffmpeg). A flag on a shot the edit never touched (wobble, drift,
periodic) is the original footage: compare with the source before calling it a defect.

Healthy reference values (discfilm bnd_esu previews after the fixes, 2026-11-27): pulse 1.00-1.02, drift 0.7-1.1,
flicker 0.01-0.04, wobble ~0.5, soft 0.86-1.13, edit-flicker ~1.6, shimmer 0.02-0.04. Numbers far outside these on a
shot that looks similar deserve a look even without a flag. A flag is a reason to LOOK, not an automatic verdict:
fast real motion or a real camera move can trip wobble or drift.

## 3. Look (the script cannot see these)

Open every flagged shot's `zoom_NNN.jpg` and `sheet_NNN.jpg`, and at least the zoom strips of the longest and the
closest shots even when nothing is flagged. Jitter is only visible in CONSECUTIVE frames, so always use the zoom
strips for it. Check:
- **Faces**: same face first to last frame; no morphing, melting or drifting eyes. Close-ups matter most.
- **Orientation and continuity vs the original**: a replaced or generated person faces the same way, looks at the
  same person, and does the same action as in the source (discfilm sh007: the back of the head became a face turned
  to camera). Compare with the original frame, not just "does it look real".
- **Hair and edges**: solid hair, no see-through or ghosted spikes against the background, no halo or dark line around
  a pasted character, edges stable across the 6 consecutive frames.
- **Leftovers**: no strip or sliver of the replaced actor at frame edges, behind arms, or between legs. No old
  hair or hoodie peeking out. And no WHOLE shot of the old actor left: per-shot checks only cover the shots that were
  picked for editing, so in the full-film scan look for the old actor in every shot, including backs, wides and
  doorway silhouettes (discfilm sh013 was never picked and kept the original actor for 6 s).
- **Background behind an edit**: lines that should be straight (stair edges, columns, door frames) stay straight. A
  bending or smeared edge near the character means the clean plate or Wan's background failed there.
- **Inventions**: extra people walking in, props appearing or vanishing (discfilm Kai once got a white rag from
  his reference still), gibberish text on signs or screens, glowing eyes, a tripod or camera drawn into the scene.
- **Lighting and colour**: the inserted character lit from the same side as the scene, the same contrast and grain.
  Nothing should look brighter, cleaner or "plastic" next to real footage.
- **Real product screenshots / screen recordings** (motion-graphics + product films): the UI that carries the point must be
  whole and centred. No edge may cut a word, a button, a toast or a tooltip, and the frame's aspect must match the crop.
  A wide screenshot in a tall photo frame with object-fit cover gets its sides sliced off. Check one still per framing, and look
  at the SOURCE around each edge: a cut in the space between two words looks clean inside the crop. Recordings that scroll
  slide content through a fixed box, so frame inside still windows. Tools: beat-films-flayel/review_crops.py (sheet + edge
  scores), cropsnap.py (snap boxes to gaps), finegrid.py (25 px grid at native resolution). Founder caught this 2026-12-02.
  Clean start and end boxes are NOT enough (2026-12-03): judge EVERY frame of the scene at its real length, since pans
  between two clean boxes, pages that scroll, panels that fill in and recordings that run out all cut text mid-scene.
  Run beat-films-flayel/path_check.py (every 0.15 s of every scene length, against the recording at that moment) and
  proof_sheets.py (the product card cut out of every RENDERED film, one sheet per screen). Frame statically on the
  union of the scene window, and freeze recordings ('until') before they scroll or end. The ink test misses light
  gradient headlines and pale card borders, so hand-frame those on the fine grid and look.
- **Acting and lip-sync**: mouth moves when the line is spoken. No over-acting on quiet lines, no eyes into the lens.

For a full film also scan 1 frame per second (`ffmpeg -vf fps=1,scale=320:-1,tile=8x8`) for anything that only shows
up between the sampled frames.

## 4. Listen

- `vqc.py` covers clipping, A/V length and loudness. For dialogue, transcribe the line with faster-whisper
  (selfcast-env or the repo `.venv`) and compare it with the script. Under ~0.6 word match means a garbled line
  (memelive/realdrama `LINE` rule).
- Converted voices (discfilm `audio.py`): `C:\AI\selfcast-env\Scripts\python.exe discfilm\tools\voice_qc.py <project>`
  gives per line the likeness to the target voice (should rise clearly, e.g. 0.66 -> 0.82) and whether the words
  survived. Check the speaker labels by READING the transcript: voice clustering confuses two similar male voices,
  and a near-time window once converted the other actor's line.
- The other actor, music and room sound must be untouched. Only the intended lines change.

## 5. Report

Give the user one short verdict first ("ready", or "N shots need a redo"). Then a table: shot, time range, what is
wrong in plain words (not metric names), the fix, and whether you are already redoing it. Name the files you checked
and where the sheets are. When everything passes, say so plainly and say which checks ran: measured, looked at the
zoom strips, listened. Do not call a video good without having LOOKED at the zoom strips. The numbers alone have missed
defects before (the edge strip, until the check was fixed).

## 6. Write it back (every time)

The skill only gets better if each QC leaves something behind:
- Append every new defect to `references/lessons.md` in its one-line format (date, project, what a viewer sees,
  cause, fix, caught by). That includes defects the founder points out later: when he says "I see X" about a video you
  checked, it goes in with "caught by: founder", because that is exactly the gap to close.
- When a defect was caught only by eyes or by the founder and it can be measured, add a check to `scripts/vqc.py`
  and test it on that same video until it flags (and still passes a clean one). The edge-strip check was built this
  way. When it cannot be measured, add it to the look-checklist in section 3.
- When a threshold flags something the founder is happy with, loosen it and note why. When healthy values for a new
  kind of video are known, add them next to the reference values in section 2.
- If the lessons file grows long, group it by project, but never drop entries: old failures come back.

## Project hooks

| project | redo a bad shot | notes |
|---|---|---|
| discfilm | `gen.py <p> <shot> --redo`, then `matte.py <p> <shot> --force`, `pack.py <p>` | BEFORE rendering AND before delivery run `discfilm\tools\unpicked_scan.py <p>` and LOOK at `unpicked.jpg` row by row: the old actor in any unpicked shot (wides, backs, walk-ins) is the worst miss and happened twice (sh013, sh015); a thumbnail scan of the whole film is too small to see a figure in a wide. BEFORE rendering run `discfilm\tools\mask_scan.py <p>` (catches a wrongly tracked actor for free); AFTER matte run `discfilm\tools\matte_scan.py <p>` (cut-out vs actor area: a failed cut-out leaves the plate's guess in place of the character); compare each shot's LIGHTING with the original (backlit silhouette? out-of-focus foreground?) and set `silhouette` per shot; during the render grab 3 frames of each finished `gen/<shot>.mp4` and confirm the NEW character is there; `pack.py --preview <shot>` gives a stacked clip for `--stacked` QC; see discfilm/CLAUDE.md |
| realdrama | `build.py <ep> reclip sNNN` | `build.py <ep> check` = Whisper line scores |
| memelive | `make.py reclip mNN` | its own `make.py qc` uses the same cut/pulse/blur/flicker/wobble rules |
| animalcam / voxstyle / flayel / recaphub | rerender that scene with its own engine | single-video checks only (no original to compare) |
