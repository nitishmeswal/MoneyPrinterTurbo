# beat-films-v2: 20 beat-synced films, each in its OWN visual world

v1 (`beat-films/`, kept) synced well but every film went through one shared scene pool, so all 20 looked like the
same cream-poster template. v2 keeps v1's beat analysis + sync logic and gives every song a different renderer.

| # | song | world | technique |
|---|---|---|---|
| 01 | Blood Sweat & Tears | ember | canvas smoke + rising embers, war banners, spear march, blade cuts |
| 02 | C.R.E.A.M POSSE | mint | engraved banknote: guilloche rosettes, 3D bill rain, stack, rubber stamps |
| 03 | Doomsday | orbital | 3D wireframe planet, radar, hyperspace, asteroid, flyover terrain (amber vector) |
| 04 | Frankenstein | blueprint | exploded-view headphones, lightning, x-ray driver, stitches, 3D wireframe spin |
| 05 | GRIT | pulse | ECG spiking on the real beats, activity rings, barbell reps, hazard stripes, app |
| 06 | Hendrix Flow | iso | isometric spectrum city, hopping stairs, shoebox, rippling tiles, splitting cube |
| 07 | Instant Crush | vhs | real photos off tape (OSD, tracking), polaroids, rewind, CRT channels |
| 08 | Jamaican Bam Bam | dance | rubber-hose dancers (6 moves), crowd wave, battle, speaker stack, try-not-to-dance |
| 09 | Maruti | truck | Indian truck-art panels, tassels, road rush, chrome speedo, marquee bulbs |
| 10 | Mirage | liquid | goo metaballs, striped sun + mirage, lens view, heat haze, chrome drips |
| 11 | Namastute | doodle | notebook, boiling pen lines, circling, stick figure, scribbles, sticky notes |
| 12 | NO TRESPASSING | cctv | 4-feed monitor wall, laser grid, keypad DENIED/GRANTED, fingerprint, alarm |
| 13 | Raw | fizz | spinning can, carbonation, pour, crown splash, nutrition label |
| 14 | Red Lips | bauhaus | rotating shape grid, truchet maze, morphing poster, lips, countdown pie |
| 15 | Shell Shocked | comic | panel pages, POW bursts, speed-line hero (original), speech bubbles, cover |
| 16 | SPITFIRE | particles | 2,400 fire particles that form words, vortex, flames, detonate + re-form |
| 17 | Tour Shit! | scrapbook | passport stamps, route map, punched tickets, taped photos, SOLD OUT poster |
| 18 | Trunks | noir | ransom-note letters, flashlight on evidence, red-string board, newspaper, clock |
| 19 | Vartmaan | opart | moiré, hypnotic spiral, Riley waves, bulging checker, café-wall |
| 20 | Victory Lap Five | track | stadium oval laps, stopwatch, photo-finish, lane rush, LED splits |

Pipeline (from the repo root):
```powershell
.\.venv\Scripts\python.exe beat-films-v2\plan.py          # films.py (copy) + worlds.py (world per film) -> plans, cues, chapters, clips.json
cd beat-films-v2\motion; .\node_modules\.bin\tsc.cmd --noEmit -p .
node scripts/stills.mjs blocks F06 [F07 ...]              # contact sheet per film -> review/F06.png (LOOK before rendering)
powershell -File beat-films-v2\render.ps1 [F06 ...] [-Skip]
```
- `worlds.py`: per film -> world, modes (copy key + beats-per-state bounds), pools per energy tier, hook/drop mode,
  transitions per tier, palette + fonts. `films.py`: titles, brands, all copy (edit text here).
- `motion/src/WorldFilm.tsx`: beat clock (v1's), two-sided transitions timed so the hit lands on the downbeat
  (slash, burn, ink, tiles, blinds, static/tracking, tear, goo, panel, drop, shutter, push, whip, zoom, iris, dissolve),
  per-world kick punch / shake. `motion/src/worlds/<world>.tsx`: one file per world; `kit.tsx` shared helpers.
- Use `center` from kit only on full-frame layers; for self-positioned boxes use `flexC` (center sets top/left 0).
- Text is measured (`fitW`) so frames wait for fonts; particle glyph sampling caches only once the face is loaded.
- `motion/node_modules` is a junction to `recaphub-promo/motion/node_modules`; songs/img/grain are copies.
