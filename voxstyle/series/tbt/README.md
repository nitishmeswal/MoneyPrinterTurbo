# TOKEN BY TOKEN

LLMs from zero to expert: 20 vertical reels (1080x1920, 50-64 s), one per day, made locally on the voxstyle
collage engine. Built 2026-11-27/28.

**Deliverables (`out/`)**
- `token-by-token-day01.mp4` ... `day20.mp4`: loop-ready post copies (last frame dissolves into the first).
- `POSTING.md`: the 20-day plan, with a caption, hashtags and the facts behind each day.
- `QC.md`: the video-qc results per day.
- Masters at -14 LUFS (no loop) are in `eps/dNN-*/final/`.

## The three formats (rotated)
| format | look | days |
|---|---|---|
| EXPLAINED | cream paper, halftone cutouts, torn prints, stamps, Vox story beats | 1 3 5 8 13 14 16 17 20 |
| UNDER THE HOOD | graph paper, motion-graphics diagrams (chips, grids, bars, counters) | 2 4 6 7 10 12 18 |
| TRY IT | kraft paper, real terminal output and numbers measured on this PC | 9 11 15 19 |

## Files
| file | role |
|---|---|
| `bible.py` | the 20 scripts: beats, level, format, hot words, facts (sources), caption fixes. Run it to write `eps/*/script.json` |
| `kit.py` | reel kit on `voxstyle/engine`: Clock, captions, header + 20-day strip, backgrounds, chips/boxes/terminals/counters, teaser + end card, reel music cues, no-dead-air rule |
| `assets.py` | Z-Image props (`gen`) -> rembg cutouts (`cut`, run with `C:\AI\vox-env`) |
| `eps/dNN-slug/film.py` | each episode, hand-directed on the narrator's word timings |
| `tbt.py` | `preview dNN` (contact sheet), `build dNN|all` (render, score, master, loop), `loop` (re-loop only) |
| `qc_all.py`, `posts.py` | QC table and posting plan |

## Adding a day
1. Add an entry to `bible.EPISODES` and run `bible.py`.
2. Run `.venv\Scripts\python.exe voxstyle\engine\vo.py voxstyle\series\tbt\eps\dNN-slug`. edge-tts drops requests and can cut a beat short, so check the word counts.
3. Write `film.py` with the kit (copy the closest episode), then run `tbt.py preview dNN` and look at the sheet.
4. Run `tbt.py build dNN`, then QC it (video-qc skill + `qc_all.py dNN`), then `posts.py`.

Rules learned building this one (see `.claude/skills/video-qc/references/lessons.md`):
- Only Inter has ✓ ✗ → ≠ █, so use words in the other fonts.
- Contact-sheet all props for gibberish text and wrong objects before rendering.
- Every number is measured or cited in `facts`; made-up examples are labelled ILLUSTRATIVE on screen.
