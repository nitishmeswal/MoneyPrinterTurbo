# beat-films-flayel: beat-synced Flayel explainers for ads and social (started 2026-12-02)

The user asked for real product explainers for flayel.com, built on the beat-films templates. The films are for YouTube ads and social posts.
They have no voiceover and no Whisper. The song carries the energy, and every cut, word and click sits on the song's real beat grid.
Vox-style explainer inserts appear in the middle, and the user asked to use MPT2 (LTX) for the generated shots.

**Build: 10 topics × 10 song worlds = 100 films** (user, 2026-12-02: "10 explaining ideas → 100 videos, each idea × 10 songs").
- The topics are Series A in `topics.py` (see `TOPICS.md`).
- The 10 worlds are noir/Trunks, track/Victory Lap Five, pulse/GRIT, cctv/NO TRESPASSING, scrapbook/Tour, truck/Maruti,
  ember/Blood Sweat & Tears, vhs/Instant Crush, particles/SPITFIRE and doodle/Namastute.
- The first hand-made sample (A01 noir) is kept in `films_a01_sample.py` and in `out/A01-your-ai-forgets.mp4`.

## User rules that shaped this
- **Props are real generated assets, made on this PC's GPU**, never objects drawn in code ("the clock should be a neat cut-out, a
  real generated asset"). `props.py`: Z-Image (MPT2 cu130) → Qwen-Image-Edit `fix` when Z-Image ignores "no hands/numbers/text"
  → BiRefNet cut-out. `measure_props.py` writes `propgeo.json` (dial centre / screen box), so the needles, hands and screen
  content that are drawn sit exactly on the real prop. Only thin needles, second hands and particle/graphic effects stay in code.
- **The Vox insert is themed per world, not paper craft everywhere.** `VOX_THEMES` in `flayel.tsx` sets each world's background,
  label, tags, arrows and stamp. The tags are cork + index cards + push pins for noir, race bibs for track, HUD detection boxes for
  cctv, painted plaques for truck, sticky notes for doodle, and so on. Its prop is generated per topic × world in that world's
  style (`props.py voxgen`/`voxcut`, e.g. a noir B/W evidence photo, truck-art enamel, a ballpoint sketch for doodle, embers for particles).

## Pipeline
```powershell
.\.venv\Scripts\python.exe beat-films-flayel\props.py gen|fix|sheet ; C:\AI\vox-env\Scripts\python.exe beat-films-flayel\props.py cut
.\.venv\Scripts\python.exe beat-films-flayel\props.py voxgen ; C:\AI\vox-env\Scripts\python.exe beat-films-flayel\props.py voxcut ; ...props.py voxsheet
.\.venv\Scripts\python.exe beat-films-flayel\measure_props.py
.\.venv\Scripts\python.exe beat-films-flayel\broll.py stills|pick|previews|finals <shot>   # faceless MPT2 b-roll per topic
.\.venv\Scripts\python.exe beat-films-flayel\plan.py [A03 | A03-noir]                       # films.py director -> plans + song windows
cd beat-films-flayel\motion; .\node_modules\.bin\tsc.cmd --noEmit -p .
node scripts/stills.mjs blocks A03-noir | multi out.png A01-noir@30 A01-track@31 ...        # LOOK before rendering
powershell -File beat-films-flayel\render.ps1 A03 | noir | A03-noir [-Skip]                 # -> out/<topic>-<world>.mp4, -14 LUFS
.\.venv\Scripts\python.exe beat-films-flayel\qc_all.py                                     # vqc + 1 fps sheets for every film
```

Product-shot precision (2026-12-02/03, the user asked twice). Run these before every render and again on the renders:
```powershell
.\.venv\Scripts\python.exe beat-films-flayel\review_crops.py   # frames every proof on the UNION of its scene window -> crops_snapped.json
.\.venv\Scripts\python.exe beat-films-flayel\path_check.py     # every 0.15 s of every real scene length vs the recording: 0 flags (insight toast = accepted)
.\.venv\Scripts\python.exe beat-films-flayel\proof_sheets.py   # AFTER render: the product card cut out of every film, one sheet per screen -> LOOK
```
- Proofs are static: one box for the whole scene. Two-shot proofs are a hold, a push of 0.7 s or less, then a hold.
- Pans over UI sliced columns mid-move.
- `until` freezes a recording before it scrolls or runs out.
- `nosnap` + finegrid.py are for content the ink test can't see, such as the light gradient landing headline.

Series B (beginners / adoption) and the 15 s cut-downs (`<id>-15s`) are built by the same director. Both series play the
Demucs instrumentals in `songs_inst/`. Renders bundle ONCE per run (`render.ps1`), because each per-film bundle copied
2.3 GB of public/ into %TEMP% and filled C:. Write `out\PAUSE` to hold the queue between films while LTX runs.

## How it is built
- **`topics.py`** tells each topic in 12 slots: hook, evid, drop, stat, broll, sting, fix, proof1, vox, proof2, payoff, end.
  `PROOFS` holds the real recordings with their crops and keyframes. rec/*.mp4 uses 1440x900 CSS px and event times equal video
  times; shots/*.png are 2880x1800.
- **`films.py`** is the director.
  - `WORLDS` maps every slot to that world's own mode.
  - Scene length is whole bars chosen from the song's tempo (`TARGET`/`MIN_STATE`).
  - The window starts so the DROP slot lands on the biggest drop.
  - vhs footage modes get only real photos (the MPT2 still), never blown-up screenshots.
- **`motion/`** is a copy of the beat-films-v2 engine. Worlds take Flayel extras through `c.x`. The shared modes are in `flayel.tsx`:
  - `screen`: real footage, keyed crops, a synced cursor, a tag and the word pill;
  - `vox`: themed;
  - `broll`;
  - `sting`: the bird lands in the badge;
  - `fend`: the end card;
  - `Badge`.
- Product scenes and the sting are tier 1, so they get no beat shake.
- Read the world analysis and looks from `beat-films-v2/`; never edit v2.

## Rules
- Claims come only from the product. The facts are in `voxstyle/series/flayel/bible.py`, the landing copy, and the app (demo project "Beam").
  Leave out pricing, user numbers and the founder's name. The domain is always flayel.com.
- b-roll is faceless: hands and objects only, with screens turned away or showing no words. Check the stills contact sheet before LTX.
- b-roll frame rate: LTX at 24 fps (5.8 s), then `broll.py` `to30` (RIFE x5 = 120 fps, keep every 4th frame) gives an exact 30 fps clip.
  A 24 fps clip in a 30 fps film judders, and LTX asked for 30 fps has its own cadence. Both were measured with vqc on 2026-12-02.
- Song windows: `-ss`/`-t` are INPUT options in `plan.cut_song`. As output options, the fade ran on the song clock, and every window
  that started mid-song came out silent. That was caught by the `qc_all.py` loudness column, not by vqc.
- Check every prop for invented text: the stopwatch, speedometer and barbell needed a Qwen fix, and the tape got its roll cropped off.
- Edit source files with UTF-8-safe tools only. PowerShell 5.1 `Get-Content`/`Set-Content` without `-Encoding UTF8` turned ★ · — ¢
  into mojibake on 2026-12-02. Use the Edit tool, or Python with `encoding='utf-8'`.
- Run video-qc on every film, then read and write back `.claude/skills/video-qc/references/lessons.md`.
