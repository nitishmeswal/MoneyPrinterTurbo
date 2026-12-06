# SPARE: design language

Notes taken from the six reference images (Instagram collage and illustration posts) the user shared on 2026-11-21.
The aim is a look that feels like a hand-made zine come to life, not a TV cartoon: printed, cut, stuck down,
photocopied, a little dirty. It replaces the clean flat cel look of KNOWN ISSUES.

## What the six references have in common

| # | Reference | What to take |
|---|-----------|--------------|
| 1 | Ornate gold frame held up over a jewellery stall; a comic-panel couple inside the frame | **Frames inside frames.** A drawn world shown through a found object. Over-saturated, crowded, glittering background against a clean drawn panel. |
| 2 | "jan 2025" scrapbook calendar | **Paper, grid, stickers.** White paper, a black ruled grid, heavy lowercase grotesk type ("jan 2025"), cut-out photos with **white sticker borders**, hand-drawn stars, red tape, small handwritten notes. |
| 3 | Red monochrome collage | **One-ink panic.** Everything in red and black, halftone faces, a manga-style face in the centre, thin white concentric circles and arcs, a black label box with glitchy type ("GON7!"). Pure intensity. |
| 4 | "feed the darkness inside you" | **Photocopy collage.** Black-and-white xerox halftone close-ups of eyes, cracked-glass lines, huge black lowercase type mixed with tiny serif body text, then three bright toy-like colour stickers (yellow sun with a face, blue stool, red bean bag) that pop off the grey. |
| 5 | Mail club postcard | **Risograph illustration.** Flat fluorescent inks (red, yellow, pink, cobalt, leaf green), stippled dot texture everywhere, black ink line drawing, twin characters in red berets and glasses, a cat, plants, stars. Busy but readable. |
| 6 | Surreal still life | **Floating object surrealism.** Black outlines, a red-orange-yellow gradient sky, objects floating out of context (guitar, frog, clock, scissors, hangers, calla lily), scattered white stars. |

## Rules for the show

1. **Palette.** Riso inks: fluoro red `#F0323C`, sunflower `#FFD23C`, fluoro pink `#FF6EB4`, cobalt `#2850D2`,
   leaf green `#32B45A`, ink black `#141414`, paper `#F4EFE4`. Two "modes" outside the main palette:
   - **Photocopy mode** (ref 4): greyscale halftone + 2-3 colour stickers. Used for Poppy's zine slams.
   - **Red mode** (ref 3): red/black only + white circles. Used for panic, rage, the operating theatre.
2. **Texture on everything.** Paper grain, riso stipple, a 2-3 px colour misregistration. The grain "boils"
   (changes every 2 frames) so even a still picture feels printed and alive.
3. **Characters are stickers.** Every character is a cut-out with a thick white sticker border and a hard
   offset shadow, laid on the background like ref 2. They move like paper puppets: tilt, bob and squash on
   their own voice, snap in and out, never slide smoothly.
4. **Type is a character.** Heavy lowercase grotesk for titles ("jan 2025" weight: Arial Black), condensed
   capitals for slams (Impact), tiny serif for the small print (Georgia/Times), typewriter label-maker strips
   for captions and labels (Courier Bold, white on black tape).
5. **Frames inside frames** (ref 1). Borrowed memories are always shown inside an ornate gold frame over a
   crowded, glittering collage. Sticker on the frame: NOT YOUR MEMORY.
6. **Floating objects** (ref 6). Transitions and cutaways throw surreal objects across the frame: organs,
   knives, clocks, hangers, stars.
7. **Calendar title cards** (ref 2). Each episode opens on a scrapbook page: paper grid, the show name in heavy
   lowercase, the episode name on red tape, cut-out stickers of the cast, hand-drawn stars.

## Pace

The user asked for faster pace than KNOWN ISSUES. Targets:
- 0.12 s between lines (was 0.3), 0.4 s establishing hold (was 0.75), voices 8-12% faster.
- A cut every 2-3 s on average. Punchlines get a snap zoom. Cutaways land inside a line, not after a pause.
- Zine slams, memory frames and red-mode flashes break up every scene. No scene runs over about 60 s without one.

## Engine mapping

| Look | Script command | Render |
|------|----------------|--------|
| Scene | `@ bg mood` | riso-treated background, sticker characters, boil grain |
| Borrowed memory (refs 1, 6) | `[memory key s | caption]` | painted memory inside a gold frame over glitter collage, NOT YOUR MEMORY sticker |
| Poppy's zine slam (ref 4) | `[zine BIG WORDS | small print]` | photocopy halftone of the scene, huge type, cracked lines, colour stickers |
| Red mode (ref 3) | `[red]` ... next scene | red/black duotone, white concentric circles |
| Inventory card (ref 2) | `[parts kidneys 1/2 | ...]` | scrapbook checklist of Theo's remaining organs |
| Title (ref 2) | `[title]` | calendar scrapbook page |
