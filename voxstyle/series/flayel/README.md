# FLAYEL, EXPLAINED

Vox-style collage reels (1080x1920, 26-46 s) for every aspect of Flayel, plus one reel for each project inside the
founder's own Flayel. Built 2026-11-28 on the voxstyle engine.

**Where the content came from**
- Projects and drafts: the Flayel MCP. On 2026-11-28 it returned 7 projects (all with full context) and 16 drafts.
- How it works: flayel-api `origin/main`:
  - `ship_score.py` (the Ship Score weights);
  - `personalities.py` (the six taglines);
  - `context_generator.py` (the five formats);
  - `routes/captures.py` (thoughts and paper ships).
- Screens: the real screenshots from `flayel-videos/2026-11-14`, taken from live flayel.com and the latest app build. The demo project in them is "Beam".
- Facts per reel: in `bible.py` (`facts`). Planned work is stamped IN THE WORKS (Retrace), and drawn ideas are labelled CONCEPT (Neondoku, Soundaero).
- Left out on purpose: pricing (competition mode hides it), the founder's name, user and revenue numbers, the AI-clone drafts and the adult-video draft.

## The reels (`out/`, loop-ready, -14 LUFS)
| id | reel | angle |
|---|---|---|
| e01 | YOUR AI HAS AMNESIA | the problem, then "the memory layer" (flagship) |
| e02 | JUST SAY IT | voice onboarding, draft cards, no account needed |
| e03 | SIX WAYS TO THINK | the six memory personalities |
| e04 | THINKING COUNTS | captures: thoughts and paper ships, the Crown |
| e05 | THE BIRD | the Chrome extension: inject + insight |
| e06 | YOUR IDE READS IT | Flayel's MCP (this series was planned through it) |
| e07 | ONE BRAIN, FIVE DIALECTS | the context block in 5 formats (real snippets) |
| e08 | THE SHIP SCORE | the real formula, weight by weight |
| e09 | RETRACE | keeping the reasons (IN THE WORKS) |
| e10 | WHERE YOUR MEMORY LIVES | BFF, no keys in the browser, RLS, tokens |
| e11 | ONE BUILDER'S FLAYEL | the founder's 7 projects / 16 drafts: bridge to the project reels |
| p01 | MATCH MATCH | the AI film studio on one PC |
| p02 | GPU-REWARDS | renting idle GPUs, proof + signed receipts |
| p03 | SKILL REPO | learning receipts |
| p04 | MISCRITS X DRAGON VILLAGE | 108 creatures x 4 forms (real art) |
| p05 | NEONDOKU | neon sudoku (concept) |
| p06 | SOUNDAERO | design a bike by its sound (concept) |

**THE VISION (v01-v10, 2026-11-29).** A manifesto on the founder's thesis: models keep changing, and the founder's vision is the
scarce input. End card: "MODELS CHANGE. YOUR VISION STAYS." More ideas are in `out/VISION-IDEAS.md`.

**THE PAIN (w01-w10, 2026-11-29).** Real, sourced pain points from today's AI market, each with Flayel's fix. Every reel shows
its source on screen (`src` in `bible.py`, `R.source()` in the kit). End card: "THE FIX: ONE MEMORY FOR YOUR PROJECT." The plain-language write-up and the source links are in `out/PAIN-POINTS.md`.

| id | reel | pain (source) |
|---|---|---|
| w01 | THE #1 COMPLAINT | losing context is the top ChatGPT complaint (arXiv 2603.25220, N=388) |
| w02 | TWO IN THREE DEVELOPERS | AI misses critical context (Qodo 2025, 609 devs) |
| w03 | ALMOST RIGHT | 66% "almost right" frustration, trust falling (Stack Overflow 2025) |
| w04 | CONTEXT ROT | longer input, less reliable answers (Chroma, 18 models) |
| w05 | MEMORY LOCK-IN | each vendor keeps its own memory (2026 portability analyses) |
| w06 | TOO MANY AIs | 91% ChatGPT / 64% Gemini / 29% Claude (Inflection 2026) |
| w07 | IT ONLY FEELS FASTER | expected +24%, measured 19% slower (METR 2025) |
| w08 | PROMPT ANXIETY | 67%; for more than 1 in 4, the prompt takes longer than the task (Hostinger 2026) |
| w09 | PROJECTS DIE BETWEEN SESSIONS | 27 dead projects, "the core issue is context loss" (DEV Community) |
| w10 | THE FIX | the recap plus the CTA: start one project, paste it into your next chat |

## Brand rules kept (memory: flayel-video-style)
- Cream stage, with Flayel blue #1D6FE0 as the only accent.
- The small bird badge stays top-left the whole time.
- One shiny-bird sting per reel, at the problem-to-Flayel turn. It flies into the badge.
- The white word-by-word caption pill: the spoken word sits on a blue chip.
- The night-navy end card with **flayel.com** and NEXT: <title>.
- Every reel is its own concept.

## Files
| file | role |
|---|---|
| `bible.py` | 37 scripts (e, p, v, w), hot words, facts and caption fixes. Run it to write `eps/*/script.json` |
| `kit.py` | the reel kit: Flayel badge, `sting()`, caption pill, `ui()` real screenshots, `receipt()`, end card |
| `assets.py` | `gen` (Z-Image props), `cut` (rembg, `C:\AI\vox-env`), `ui` (screenshot crops) |
| `vo_all.py` | narrates every episode and re-does beats edge-tts cut short |
| `fl.py` | `preview <id>`, `build <id>|all` (render, score, master, loop) |
| `eps/<id>-<slug>/film.py` | each reel, hand-directed on the narrator's word timings |

## Rebuild one reel
```
.venv\Scripts\python.exe voxstyle\series\flayel\bible.py
.venv\Scripts\python.exe voxstyle\series\flayel\vo_all.py e03
.venv\Scripts\python.exe voxstyle\series\flayel\fl.py preview e03
.venv\Scripts\python.exe voxstyle\series\flayel\fl.py build e03
```
