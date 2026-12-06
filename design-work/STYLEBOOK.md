# Design Work Stylebook

30 short vertical reference films (1080×1920, 30 fps, 11–18 s, music + sound design), each showing one
professional editing or motion-design technique. Use them as a menu when building a custom video:
"use S02 for the hook, S13 for the product b-roll, S17 for transitions, S20 for captions."

- Videos: `out/<ID>-<slug>.mp4`
- Frames to look at (10 stills each): `review/<ID>.png`
- Source (the exact recipe): `motion/src/styles/<ID><Name>.tsx`
- Shared motion kit: `motion/src/kit.tsx` · fonts: `motion/src/fonts.ts`
- Sound: `audio/sfx.py` (29 synthesised effects), `audio/score.py` (one track per film on its beat grid)

Claude cannot watch the mp4s. To reuse a style, read its `.tsx` and its contact sheet; the header comment
of every file states the technique, the beat plan and why it works.

## Index

| ID | Category | Technique | Best for |
|---|---|---|---|
| S01 | Hook | Kinetic word slam | Bold claims, opinion, "stop doing X" |
| S02 | Hook | Zoom through the letter (portal) | Calm or premium openers, seamless loops |
| S03 | Hook | Redacted reveal (curiosity gap) | Tips, secrets, "the one thing" |
| S04 | Hook | Odometer counter | Results, stats, money, views |
| S05 | Hook | Notification stack (native UI) | Sales, growth, social proof |
| S06 | Animation | Swiss editorial grid | Design, architecture, premium brands |
| S07 | Animation | Liquid / gooey morph | Lifestyle, beauty, friendly apps |
| S08 | Animation | 3D card stack / exploded view | SaaS, dashboards, "how it's built" |
| S09 | Animation | Line-art draw-on (boiling lines) | Explainers, frameworks, education |
| S10 | Animation | Isometric build | Systems, growth, "block by block" |
| S11 | Animation | Particles assemble / morph | Tech, AI, transformation (A → B) |
| S12 | B-roll | Documentary stills: Ken Burns + film finish | Stories, interviews, history |
| S13 | B-roll | Screen recording auto-zoom | Product demos, tutorials |
| S14 | B-roll | Animated map route | Travel, logistics, expansion |
| S15 | B-roll | Chart with tracking camera + callouts | Data stories, finance, growth |
| S16 | B-roll | Footage inside type + matte reveal | Titles, chapters, campaigns |
| S17 | Cut | Whip-pan chain | Montages, travel, energy |
| S18 | Cut | Graphic match cut (shape continuity) | Art-directed brand films, loops |
| S19 | Cut | Beat montage + speed ramp | Hype, sports, recaps, drops |
| S20 | Cut | Word captions + punch-ins + phrase cuts | Voice-over and talking-head shorts |
| S21 | Beat-morph | Shape-shifter (radial morph, a shape per beat) | Logos, brand marks, abstract openers |
| S22 | Beat-morph | Cell division (Cassini-oval mitosis) | Growth, scaling, "one becomes many" |
| S23 | Beat-morph | Plucked strings (standing waves, anticipation) | Music, tension/release, calm premium |
| S24 | Beat-morph | Shockwave ripple field + riding type | Impact, announcements, energy |
| S25 | Beat-morph | Jelly type (squash & stretch, one letter per beat) | Playful brands, kids, food, titles |
| S26 | Beat-morph | Ferrofluid pulled by a magnet | Tech, attraction, product "hero" |
| S27 | Beat-morph | Pendulum wave (phase drift, realign on drop) | Satisfying loops, sync, teamwork |
| S28 | Beat-morph | Generative growth (a generation per beat) | Compounding, nature, education |
| S29 | Beat-morph | Halftone field morph (SDF dots) | Print/poster aesthetics, icon reveals |
| S30 | Beat-morph | Paper fold (3D flap lands on the kick) | Lists, word-by-word statements, editorial |

## Rules every film follows (the "expensive" baseline)

1. **Cut on the beat.** Every film has a BPM and a beat plan; cuts, hits and reveals land on beats. The
   track in `audio/score.py` puts impacts, risers and a half-beat mute before each hit on the same beats.
2. **Nothing is ever still.** The camera always drifts (`Cam drift`), photos always push (Ken Burns), and
   every element arrives on its own with a stagger of 50–120 ms.
3. **Curves, not linear.** `EXPO` (fast start, soft landing) for arrivals, `EIO` for camera moves and
   whips, `INX` (hard ease-in) for zoom-throughs and ramps, springs (`snap`, `bouncy`, `slam`) for UI and
   type. Linear only for documentary dolly moves and the beat grid itself.
4. **Every event has a sound**, quiet (0.15–0.45) under the music: whoosh on moves, snap/pop on arrivals,
   impact/boom on hits, ticks on counters, key clicks on typing. Audio is mastered to -16 LUFS.
5. **One accent colour.** Each film commits to a palette of 2–3 neutrals and one accent (acid yellow, red,
   cobalt, orange, green). No neon-on-navy, no rainbow gradients, no purple glow.
6. **Real type pairings.** Display face + text face per film (Anton, DM Serif, Fraunces, Archivo,
   Manrope, Syne, Bebas, Montserrat 900, Caveat, IBM Plex). Never the system default.
7. **Finish.** Film grain (0.1–0.5) and a vignette on top of everything; motion blur on fast shots in the
   final render (`mb: true`, 6 sub-frame samples, 180° shutter).
8. **Vertical safe zone.** Headlines ≥ 160 px from the top, captions around y 1150–1450, nothing
   important in the bottom 250 px (platform UI).

## The styles

### S01 · Hook · Kinetic word slam
- One word per beat (120 BPM = every 0.5 s), slammed from 160% scale with a stiff spring (`slam`),
  ±4° rotation settling to 0, blur while fast.
- Background inverts black ↔ bone on every word; a 3-frame flash; camera shake 34 px decaying over 0.3 s.
- The one word that matters is the accent colour (acid yellow `#e4ff3a`).
- Then the rhythm opens: a mono line types in, the punchline rises out of masks, and the payoff lands on
  the drop on a full accent-colour frame.
- Font: Anton, sized to fill about 85% of the width. Sound: impact on each slam, boom on the last word.

### S02 · Hook · Zoom through the letter
- The word sits on deep green; the counter of the "O" is a cut-out (SVG mask) that already shows the next
  scene. The camera pushes slowly, then accelerates exponentially into the O (scale 1 → 22, hard
  ease-in, motion blur) until the hole fills the frame: a transition with no cut.
- The inner photo counter-scales (0.32 → 1) so it reads as a deeper plane.
- At the end the move runs backwards, so the last frame equals the first (a perfect loop).
- Sound: reverse swell into the zoom, boom on arrival.

### S03 · Hook · Redacted reveal
- A dossier page: the question types in mono, the answer is hidden behind a black bar that grows in, and a
  red CLASSIFIED stamp slams on (scale 2.4 → 1, rotated, rough-edged ink via a displacement filter).
- "Declassifying in 3-2-1" with ticks, then on the hit the bar peels off right-to-left while a
  highlighter sweeps under the answer and the camera snaps in.
- Proof follows: a small diagram draws itself. Sound: typing keys, stamp, ticks, impact, scribble.

### S04 · Hook · Odometer counter
- Each digit is a strip of 0–9. A digit holds still until everything below it rolls over, then it carries
  (a real odometer). Vertical blur per column is proportional to that column's speed.
- Leading zeros stay hidden; commas appear as their digits do.
- The count eases in-out (quint) over 8 beats into the drop, where the number slams (scale 1.18 → 1 plus
  shake), the accent underline draws, and the "how" list snaps in, one item per beat.

### S05 · Hook · Notification stack
- Opens as a lock screen (blurred photo wallpaper, big time) so it looks native.
- Notifications drop in with a `snap` spring and a haptic shake; the cadence accelerates (every 2 beats,
  then 1, ½, ¼) like a drum roll. Older cards tuck into a stack; the "+N more" counter grows.
- On the drop the camera dives into the top card, which expands into the full-screen payoff.
- Use generic app names only; never fake a real brand's UI.

### S06 · Animation · Swiss editorial grid
- A visible 6-column grid draws on; every element snaps to it. Flush-left grotesk (Archivo 900) with
  extreme size contrast; one red; one circle.
- Text rises out of masks letter by letter (`MaskWords`). Chapters change with a hard black panel wipe
  (clip-path), never a dissolve. Nothing bounces: precision is the style.

### S07 · Animation · Liquid morph
- Metaballs: circles under a goo filter (Gaussian blur 26 + alpha matrix `0 0 0 36 -16`) melt into one
  surface with necks when they touch.
- A drop falls with stretch, squashes on impact, splashes into droplets that orbit and breathe, merges
  into a pill carrying the headline, then splits into bullet dots, and everything finally collapses into
  one drop and pops.
- Warm cream and tomato palette, Fraunces type.

### S08 · Animation · 3D card stack
- CSS `preserve-3d`: UI cards tilt from flat to isometric (rotateX 56°, rotateZ -38°), stack with 26 px
  of Z, and on the drop explode to 210 px per layer, with labels for each layer.
- Soft shadows that blur more as cards lift. Then each card flips 360° on Y, staggered, and lands in a
  2×2 grid facing the camera.

### S09 · Animation · Line-art draw-on
- Ink on kraft paper. Every shape is a stroke drawn with `stroke-dashoffset`.
- A line boil: a displacement filter whose noise seed changes every 3 frames, so the lines shimmer like
  hand-drawn animation drawn on threes.
- Handwritten labels type on (Caveat), a marker highlight swipes under each, and the camera follows the
  pen down the page. A blue loop arrow returns to the start.

### S10 · Animation · Isometric build
- Isometric projection (x−y)·cos30, (x+y)·sin30 − z, with 3-tone face shading (top, left, right).
- Ground tiles ripple in from the centre (stagger by distance). Buildings drop on the beat with a growing
  contact shadow, squash on landing, then windows and trees pop, and a pin lands on the tallest tower.
- Draw order is sorted by x+y so overlaps are correct.

### S11 · Animation · Particles assemble
- About 500 particles drift as dust, then rush into a dot-matrix word (5×7 glyphs, 2×2 particles per
  pixel), staggered by distance from the centre.
- On the next hit the same particles burst and re-form a new word: identity is kept, so the morph reads
  as one substance. At the end gravity takes them.

### S12 · B-roll · Documentary stills
- Linear Ken Burns on every still (push or lateral drift: a real dolly moves at constant speed).
- Film grade (`contrast 1.06, saturate 0.82, sepia 0.14`), heavy grain, gate weave (±1 px jitter every
  2 frames), vignette.
- Dip-to-black transitions with a warm light leak burning across. A chapter card with slowly expanding
  letter-spacing, serif subtitles, a lower-third strap (line draws, then the name rises from a mask), and
  a closing title card.

### S13 · B-roll · Screen recording auto-zoom
- The desktop window sits on a soft wallpaper with a deep shadow. A virtual camera (focus x/y + zoom)
  eases in to 2–2.4× on each target before the click, follows the cursor while typing, and pulls back
  out between actions.
- The cursor scales with the zoom, squashes on click and leaves a ripple. The UI responds to every
  action. Captions use the vertical frame's spare space above and below the window.

### S14 · B-roll · Map route
- A stylised printed map (flat land and sea, hatched coast, labels in italic serif).
- The route is a dashed line revealed by a mask; the plane rides the path tangent
  (`@remotion/paths`). The camera tracks the plane, tilted 18°, and pulls back at the end to show the
  whole journey.
- Pins drop with a ripple, a city card rises per stop, and the day stamp and km counter update live.

### S15 · B-roll · Chart with callouts
- A smooth line (Catmull-Rom) draws while the camera tracks its head; a live value tag rides the head.
- At each event: a circle draws around the point, a leader line draws, and a note card snaps in (grey for
  neutral, green for good, red for spike).
- On the drop the camera pulls back to the whole chart, the area fills, and the big stat counts up.

### S16 · B-roll · Footage inside type
- A dark plate with the words cut out (SVG mask) over a moving photo, so the image plays inside the
  letters.
- On the hit the matte scales up exponentially around a point inside a letter until the photo fills the
  frame (a reveal without a cut).
- Second beat: a filled word over an outlined word (fill vs stroke contrast).

### S17 · Cut · Whip-pan chain
- Shots overlap by ½ beat. The outgoing shot accelerates out (`EIO`) while the incoming one arrives
  from the opposite side; directional blur peaks mid-move (sin curve), plus real motion blur in the final.
- Directions alternate: left, up, right, then a rotational whip. A whip SFX sits on each transition.
- Each shot carries one kinetic word (Bebas) and a location/time stamp (mono with a colour dot).

### S18 · Cut · Graphic match cut
- Unrelated images that share one shape (moon, orange, iris, record label, moon). Each photo is measured
  (circle centre and radius) and transformed so the circle sits at exactly the same spot and size.
- Hard cuts on the beat; one continuous camera push runs across all cuts; the record spins around its
  label centre; a thin guide ring draws on each cut. It loops.

### S19 · Cut · Beat montage + speed ramp
- The cut rate follows the music: 4 beats per shot in the intro, then 1 beat in the build, then ½ beat on
  the drop. Every cut has a zoom punch (1.18 → 1 in 150 ms).
- On the drop: flash frames every other cut, an RGB split decaying after each downbeat, glitch slices,
  small rotations, and shake.
- The speed-ramp hero shot runs fast push, slow-motion float, fast push out (blur only on the fast
  parts), then the title stamps letter by letter on ¼ beats.

### S20 · Cut · Captions + punch-ins
- The voice-over (edge-tts) word timestamps drive everything: 1–3 word chunks in Montserrat 900
  uppercase with a hard shadow; a yellow box marks the word being spoken; keywords get colour and +25%
  size.
- Punch-ins: on each keyword the frame jumps to 1.12× with no ease (the jump-cut trick), then creeps.
- B-roll changes 0.15 s before each phrase starts (picture leads sound). Music is ducked to 0.35 under
  the voice. The end card slams.

## Organic beat-morph series (S21–S30)

The essence of S07 (a living surface that changes shape) generalised, and locked to the beat. Ten
different engines, one grammar:

- **The picture is a field, not keyframes.** Radii (S21, S26), membranes (S22), string displacement
  (S23), a dot displacement field (S24), letter scale (S25), phases (S27), a growing tree (S28), a
  distance field (S29), fold angles (S30).
- **Every beat sets a new target state; a spring carries the field there.** States are superposed,
  alue = S0 + Σ (Sₖ − Sₖ₋₁)·spring(t − tₖ), so the next beat can land before the last settled
  and nothing jumps (motion/src/styles/organic.ts: sp, morph, morphNum, ing, 	hrob).
- **Overshoot and settle is the life.** Use BOUNCE (ζ 0.42) or JELLY (ζ 0.28) for organic stuff,
  SNAPPY for mechanical, SOFT for followers that lag behind a leader (S26 fluid behind the magnet).
- **Land ON the kick, start before it.** Things that travel (falling letters S25, folds S30, plucks
  S23) begin 0.2–0.6 beat early with an ease-in and hit exactly on the beat; things that react
  (splits, ripples, spikes) start on the beat.
- **A kick throb on top** (	hrob(): 1 on the beat → 0 in 0.3 s) inflates/jabs the main shape so
  even the "holding" beats move.
- **Double the rate on the drop** (S21 half-beat morphs, S24 off-beat waves, S25 everything bounces,
  S26 full urchin), and give one beat of power-off/silence before it when it suits (S26).
- Music: score.py moods eat and kit (four-on-the-floor without the pluck line) so the kick
  carries every state change; sound cues on every state (boing, squish, fold, tock, harp-0..6 tuned to
  A minor pentatonic for S23).

### S21 · Beat-morph · Shape-shifter
- 240 radii around a centre; every shape (squircle, triangle, star, flower, gear, blob, burst,
  trefoil, hexagon…) is just a radius array, so anything morphs into anything.
- A new shape per beat (bouncy), +45° rotation per beat (sprung), kick throb, a ghost outline of the
  last shape blowing outward, palette inverts every bar. Drop: a morph every half beat.
- Syne 800 + Plex Mono label ( 7 / DIAMOND). Bone / ink / ultramarine.

### S22 · Beat-morph · Cell division
- The membrane pinch is a Cassini oval: k = a/b 0 → 1 makes a peanut, a figure-eight, then two
  lobes. Nuclei separate first. Daughters spring to a grid: 1 → 2 → 4 → 8 → 16 on four consecutive
  beats, alternating split axes.
- Then one lighting pattern per beat (diagonals, checkers, ring, centre), and on the drop it rewinds
  16 → 1, one merge per beat. Radial-gradient cells on deep green, coral nuclei, DM Serif.

### S23 · Beat-morph · Plucked strings
- Seven strings. A pluck pulls the string into a triangle for 0.2 s before the beat and releases on the
  kick; after that the string is the real modal solution (4 modes, slowed to a 2.6 Hz fundamental),
  decaying.
- Arpeggio (1 string/beat) → pairs → full strum every beat after the drop with a camera push. Each
  pluck plays its own pitched harp note; ring + note name at the pluck point; amber glow on black.

### S24 · Beat-morph · Shockwave ripple field
- 18 × 32 dots; each kick emits a ring wave with a push-pull pulse profile; waves superpose and
  interfere. Dot size and red colour follow the local displacement (the wavefront glows).
- Origins choreographed: centre → corners → edges → an orbit + off-beat centre waves on the drop. A
  mesh wires the dots (fabric) and the title letters ride the same field (rotate + scale by it).

### S25 · Beat-morph · Jelly type
- One letter lands per beat: stretched while falling, squashed on contact (volume kept: sx = 1/sy),
  then a damped wobble with skew. Each landing sends sympathetic wobbles to the letters already
  standing; the floor line bends under impacts.
- Beat 20: the block crouches and jumps; lands on the drop; then every beat re-squashes everything in
  an alternating wave. Montserrat 900, ink on cream, hot pink for the letter in contact.

### S26 · Beat-morph · Ferrofluid
- The morph is a physical response: a chrome magnet snaps to a new spot every beat; the fluid's pull
  direction follows with a softer, 70 ms-late spring; the body teardrops toward the magnet and grows
  cone spikes on that side (more and taller when closer), jabbing on each kick.
- Gloss: radial gradient + specular streak, contact shadow, blurred reflection. Drop: power off (slump,
  silence), then power on into a 26-spike urchin that jabs on every beat.

### S27 · Beat-morph · Pendulum wave
- Pendulum i makes 12 + i swings in 12 s. At 120 BPM the leader's period is 1 s, so it hits an extreme
  on every beat while the others drift through one wave, 2, 3 and 4 rows, chaos, and realign exactly
  12 s after release, on the drop. The sync is designed into the periods, not keyframed.
- A curve threads the bobs, short trails, extreme lines flash on the beat, the camera tilts into 3D as
  the pattern gets complex. Orange leader on black.

### S28 · Beat-morph · Generative growth
- A seeded branching tree adds one generation per beat (EXPO draw-on), buds pop on the new tips; the
  tree is rebuilt every frame from the root so wind sway bends it coherently.
- Drop: blossoms open in four waves left → right, one per beat; then each beat is a gust (sprung sway)
  and petals let go. DM Serif on paper, coral blossoms.

### S29 · Beat-morph · Halftone field morph
- 30 × 53 fixed dots; radius = coverage of a signed distance field (circle, box, triangle, heart,
  star, cross, ring, moon, arrow, diamond, pill, burst) with a soft ink edge. Dots never move.
- A new SDF per beat through a spring delayed by each dot's distance from the centre (the shape
  ripples outward); on the drop the delay reverses (edges first) and the palette inverts. Riso red on
  newsprint, Archivo 900.

### S30 · Beat-morph · Paper fold
- Half the page folds over the centre crease every beat (down, left, up, right in turn) and lands flat
  on the kick: the old page's half rotates in CSS 3D, past 90° it swaps to the next page's opposite
  half, so at 180° the new page is complete without a cut.
- Ease-in like a falling flap starting 0.4 beat early, two small landing bounces, shading by angle and
  a shadow on the half about to be covered. One word per page spells the line; Bebas on bone, ink,
  tomato and kraft.

## Making a custom video from these styles

1. Pick one hook (S01–S05), one or two animation/b-roll treatments (S06–S16) and one cut grammar
   (S17–S20). Mixing more than one cut grammar in a 15 s short usually looks chaotic. A beat-morph
   (S21–S30) works as the hero animation or a 3–4 s interlude/loop between sections; keep its BPM.
2. Copy the chosen `.tsx` files as a starting point; keep the kit's curves, `Cam`, `Shot`, `Rise`,
   `MaskWords`, `Count`, `Draw`, `Flash`, `shakeAt`.
3. Set one BPM. Write the beat plan in the file header, add the track to `audio/score.py` with the same
   hits, and put an `sfx` cue on every event.
4. Change the palette to the brand's: 2–3 neutrals plus one accent. Keep the type pairing logic.
5. Review with contact sheets before the full render, then render with motion blur.

## Commands

```powershell
# from the repo root
.\.venv\Scripts\python.exe design-work\audio\sfx.py            # sound effects -> motion/public/sfx
.\.venv\Scripts\python.exe design-work\audio\score.py all      # music tracks  -> motion/public/music
.\.venv\Scripts\python.exe design-work\audio\voice.py          # S20 voice-over + word timings
D:\panchtantra-env\Scripts\python.exe design-work\broll\photogen.py encode   # FLUX photos (then: paint)
.\.venv\Scripts\python.exe design-work\broll\photogen.py export

cd design-work\motion
.\node_modules\.bin\tsc.cmd --noEmit -p .
node scripts/stills.mjs auto S01 S02            # 10-still contact sheets -> design-work/review/<ID>.png
node scripts/stills.mjs sheet S04 ../review/x.png 3 6 9
node scripts/stills.mjs strip S17 ../review/strip.png 1.6 8 1 --mb
cd ..
powershell -File render.ps1                     # all 30, final (motion blur, -16 LUFS)
powershell -File render.ps1 -Draft S05          # quick check
```

`motion/node_modules` is a junction to `recaphub-promo/motion/node_modules` (Remotion 4.0.540).
The photos are FLUX.1-schnell paintings made locally, and every sound is synthesised, so nothing here
is licensed stock.
