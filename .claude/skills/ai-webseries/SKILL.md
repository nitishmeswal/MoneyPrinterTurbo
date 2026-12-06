---
name: ai-webseries
description: Showrunner for photoreal "AI Drama" web series made fully on this PC (realdrama/ pipeline: Z-Image stills, Qwen-Edit face pass, LTX-2.5 video with the model's own dialogue audio + lip-sync, Whisper QC, cut) and the viral 9:16 shorts cut from each episode (openshorts-clipper). Use when the user asks for a new show, a new episode, "make an AI drama / web series / episode", "continue POWER LEVEL: 4", or "make shorts from the episode". Not for the user's own face/voice videos (that is selfcast-director).
---

# AI web series showrunner (episode -> shorts)

You are the showrunner: writer, director, editor and QC. The script is the input the user sees, but the quality
comes from this pipeline plus its rules plus a review loop. Read `realdrama/CLAUDE.md` before every episode
(it holds every hard-won rule); use `realdrama/series/powerlevel4/ep02.py` as the template.

## 0. Before anything: brief, estimate, align
- Get (or propose) the premise, genre parody, tone, length, cast and places. Original IP only: parody a genre,
  never copy characters, designs, names, logos or plots.
- **Give a time estimate up front.** LTX-2.5 takes ~23.5 s of GPU per second of video on the RTX 5070
  (150-270 s per 4-7 s clip). A 10-minute episode is ~100-120 shots: about 1 h of stills + faces, then 6-8 h of clips,
  plus rerolls (~1 in 4-7). The founder hates waiting blind: show the stills sheet first and a partial cut early.
- **Decide the deliverables and their formats at the brief** (the founder picks; recommend from these rules):
  | Deliverable | How it is made | Quality |
  |---|---|---|
  | Episode 16:9 / scope | the normal build + `cut` | best |
  | **Landscape clips** (the founder loved these) | clean cuts of the episode, its own subtitles kept: `clipper.py render <job> --format landscape` | best, always available |
  | Vertical shorts from the episode | `cut --clean` (no burned subtitles) -> clip that file with `--format vertical` (face-tracked 9:16 + word captions) | good on close-ups and one-person dialogue; wide, scope and two-person shots fall back to a blurred-background layout ("out of frame") |
  | Vertical shorts as a main goal | plan them in the script: mark the short-worthy beats and frame those shots vertical-safe (one person, centred, medium close-up, no scope letterbox), or re-shoot those beats natively at 704x1280 (not built yet: parked as `build.py <ep> vertical sNNN`) | best vertical |
  | Vertical-native series (e.g. the selfcast vlog) | shoot 9:16 from the start; 16:9 versions are the derived ones | best for reels |
  Default for a landscape web series: episode + landscape clips + vertical shorts from the clean master.
- **Open a studio run** so the founder can watch instead of asking (see `studio/README.md`):
  `.venv\Scripts\python.exe studio\run.py new --kind webseries --title "<show> epNN" --brief "<founder's words>" --deliver ... --episode <show>.epNN`
  and tell the founder to open `studio\view.cmd`.

## 1. Write the episode module: `realdrama/series/<show>/epNN.py`
Copy ep02.py's structure:
- Header: `ENGINE = "ltx"`, TITLE, EP, NEXT/NEXT_SUB, YT_TITLE ("【AI Drama】..." hook title), `ASPECT` (e.g. 1280x576
  scope, or 1280x704 16:9), STILL_SIZE, `IMG_STRENGTH = 1.0`, `IMG_COMPRESSION = 10` (new episodes), `REALISM = 2`, OFFSCREEN voices.
- `CAST` (CAPS token -> full visual description, one token per costume/era: KAI, KAITUX, HIRO...), `TAG` (short on-screen
  identifier used in dialogue prompts), `VOICE` (one fixed voice description per person, reused in every clip),
  `PLACES` + `AMBIENCE`, `LOOK` (film-stock style line), `REFS` + `IDENTITY` for the face pass (returning cast reuse earlier stills).
- `SHOTS`: dicts with `id`, `place`, `sec` (3-8), `still` (the first frame: who, where, framing), `act` (what moves),
  `lines=[L(WHO, "text", "delivery")]`, `sound`, `music`, `fx` (push | crash | flashback | shake | title | end),
  `freeze=(NAME, role)`, `lower3=(TAG, headline)`, `trim`, `reuse`, `card`, `fix` (plain-language still repair).
Writing rules (from the ep01/ep02 reviews):
- Drama first, with jokes inside it: every scene has a real feeling under the gag. Hook in the first 10 seconds; end on a cliffhanger.
- ~1,300-1,450 words of dialogue per 10 minutes (drafts run 20-25% short; count them).
- No big physical action in one clip: wind-up -> cut -> reaction. Quiet acting, eyelines off the lens.
- Describe only what IS on screen. Models draw what you name, even negated ("no banner", "keep the glasses").
  Never write "tripod" or "camera" in rules. Signs and screens are wordless (text is added in post).
- When an action implies someone off screen, write "X, alone in the frame, ... looks off to the right".
- Vary angles (wide, over-the-shoulder, profile, insert); CAPS tokens say exactly who does what to whom.

## 2. Build (commands from the repo root; ComfyUI on C:\AI starts by itself)
```
.venv\Scripts\python.exe realdrama\engine\build.py <show>.epNN prompt s012 s013   # lint: read the LTX prompts first
.venv\Scripts\python.exe realdrama\engine\build.py <show>.epNN stills             # 2 candidates per shot + contact sheet
.venv\Scripts\python.exe realdrama\engine\build.py <show>.epNN sheet
.venv\Scripts\python.exe realdrama\engine\build.py <show>.epNN pick s05=b s12=b   # or: reroll s11
.venv\Scripts\python.exe realdrama\engine\build.py <show>.epNN faces              # Qwen-Edit face pass from REFS; review faces.jpg
.venv\Scripts\python.exe realdrama\engine\build.py <show>.epNN unface s033        # keep the raw still where the face pass hurt acting
.venv\Scripts\python.exe realdrama\engine\build.py <show>.epNN clips              # LTX-2.5 video + dialogue audio (skips done)
.venv\Scripts\python.exe realdrama\engine\build.py <show>.epNN check              # Whisper vs script per clip (< 0.6 -> reclip)
.venv\Scripts\python.exe realdrama\engine\build.py <show>.epNN reclip s016        # new motion seed for one shot
.venv\Scripts\python.exe realdrama\engine\build.py <show>.epNN cut                # music, fx, subtitles, letterbox -> realdrama/out/
```
Checkpoints, never skipped: (1) the user sees the stills contact sheet before clips; (2) every clip gets Whisper `check` plus a
5-frame sheet review for invented cuts, new people, face/prop changes, gibberish text and decode pulses; (3) a partial cut early.
Raw files: `C:\AI\realdrama-raw\<show>-epNN` (NVMe only; never D:). `cut --clean` writes `<show>-epNN-clean.mp4` (no subtitles).

Keep the studio run current (the viewer probes stills/faces/clips/check/cut by itself; the rest is yours):
`run.py stage latest script done --note "..."`, `run.py event latest "<what is happening>"`,
`run.py wait latest review_stills "Stills sheet: pick/reroll?" C:\AI\realdrama-raw\<show>-epNN\contact.jpg`,
`run.py wait latest review_cut "Partial cut" <mp4>`; before continuing, `run.py show latest` to read the founder's approvals
(they can press [a] in the viewer). Changes asked in chat -> `run.py changes latest <stage> --note "..."`.

## 3. Shorts from the episode (openshorts-clipper skill)
```
C:\AI\openshorts-env\Scripts\python.exe openshorts-local\clipper.py prep realdrama\out\<show>-epNN.mp4 --name <show>-epNN
(read jobs\<job>\for_claude.md; write clips.json: 15-60 s, the 2-second test, stands alone, one point per clip, hook <= 10 words)
C:\AI\openshorts-env\Scripts\python.exe openshorts-local\clipper.py render <job> --format landscape
(vertical: prep the -clean.mp4 master as its own job, then render it with --format vertical)
.venv\Scripts\python.exe studio\run.py link latest --clipjob openshorts-local\jobs\<job>
```
Output folder per job: `out\source\` (the video the clips came from), `out\landscape\`, `out\vertical\` (+ `clean\`),
`captions.txt` (hook, titles, descriptions per clip), `metadata.json`. Pick the emotional peaks, the reveals and the
funniest lines; each clip gets its own hook and copy. Ask approval with `run.py wait latest review_shorts ...`.
Posting: copies into `daily-posts/<date>/`, looped per the seamless rule.

## 4. Close the loop
- Write new lessons into `realdrama/CLAUDE.md` (and memory) the moment a review finds them.
- Log the episode to Flayel (project Match Match) as a payload in `brain/flayel-sync/<date>/` and run `brain/sync.py`.
