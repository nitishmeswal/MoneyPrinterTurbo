# beat-films: full-song, beat-synced animated templates

20 vertical films (1080x1920, 30 fps), one per song from `design-work/songs/` (the user's 20 tracks), each the
FULL song, every cut and state change locked to that song's analysed beat grid. Templates: 6 teasers, 6 product
promos, 8 viral. Read `out/CUESHEET.md` for what is where (every block = a liftable clip, also embedded as mp4 chapters).

Pipeline (run from the repo root):
```powershell
.\.venv\Scripts\python.exe beat-films\analyze.py [id]   # beats, bar phase, sections, hits, mutes, 12-band spectrum -> analysis/<id>.json
.\.venv\Scripts\python.exe beat-films\plan.py           # films.py + analysis -> motion/src/plans/*.json, out/*.cues.md, chapters, clips.json
cd beat-films\motion; .\node_modules\.bin\tsc.cmd --noEmit -p .
node scripts/stills.mjs blocks F06                       # one still per block -> review/F06.png (LOOK before rendering)
powershell -File beat-films\render.ps1 [F06 ...] [-Skip] # out/<id>-<template>.mp4 + out/clips/<id>-{hook-15s,drop-20s,peak-30s}.mp4
```

- **Edit text / brand / palette / scene choice:** `films.py` only, then plan + render that film. `*WORD` = accent
  colour, `A|B` = line break, `!STAMP` = redact stamp. `brand` is the placeholder product/@handle.
- **Sync logic:** `plan.py` header (tiers ranked within the song, block = 4 bars loud / 8 bars calm, beats-per-state
  chosen so a state lasts ~0.3 s on drops … 2.2 s calm at the song's tempo). Engine: `motion/src/BeatFilm.tsx`
  (transitions start before the downbeat and land on it, kick punch, impact shake, pre-drop blackouts, letterbox).
- **Scenes:** 30 engines in `motion/src/scenes/{type,info,field}.tsx`; every scene advances one state per `c.step`.
  Text is sized by real glyph measurement (`fitD`), so frames wait for fonts (`fontsLoaded`). Devanagari is
  animated per word, never per code point (`isIndic`).
- Beat grid check: on-beat onset strength is 1.4-3x off-beat for all 20; verified a cut at 96.333 s vs beat 96.316 s.
- Render ~18 fps (about 2 h for all 20), 16 Mbps. `motion/node_modules` is a junction to `recaphub-promo/motion/node_modules`
  (Remotion 4.0.540; BigShouldersDisplay has no ESM build, use BigShoulders). ffmpeg: the `.venv` imageio v7.1 binary.
- Songs are commercial tracks: fine for the user's own edits, but platforms may claim/mute them on upload.
