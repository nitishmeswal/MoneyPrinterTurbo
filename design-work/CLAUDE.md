# design-work: reference style library for custom videos

30 vertical sample films, each one professional technique (hooks S01-S05, animation styles S06-S11,
b-roll treatments S12-S16, cut styles S17-S20, organic beat-morphs S21-S30 where every beat springs the
picture into a new state; their shared maths is motion/src/styles/organic.ts). When the user asks for a custom video "in the style of"
any of them, or asks for a polished, expensive-looking edit, start from `STYLEBOOK.md`.

- Read `STYLEBOOK.md` (index, the 8 baseline rules, a recipe per style) and the chosen
  `motion/src/styles/<ID>*.tsx` (its header comment holds the beat plan). Look at `review/<ID>.png`
  for the frames. You cannot watch `out/*.mp4`.
- Build new films by copying a style file and keeping `kit.tsx` (curves, Cam/Layer, Shot transitions,
  Rise/MaskWords/Count/Draw, Flash, shakeAt, RGBSplit, Grain/Vignette, motion blur).
- Every film: one BPM, a beat plan in the header, a matching track in `audio/score.py`, an `sfx` cue on
  every event, one accent colour, a real type pairing, grain + vignette, `mb: true` on fast shots.
- Review with `node scripts/stills.mjs auto <ID>` before `render.ps1`.

Environment: Windows + PowerShell 5.1. Python from the repo `.venv` (FLUX painting from
`D:\panchtantra-env`). The PATH ffmpeg is a 2013 build: use
`.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe`. `motion/node_modules` is a
junction to `recaphub-promo/motion/node_modules`. When editing files from PowerShell 5.1, read and write
them with `[IO.File]` and UTF-8 (`Get-Content`/`Set-Content` mangle non-ASCII characters).
