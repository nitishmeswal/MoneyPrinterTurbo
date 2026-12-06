# Studio map: every video workflow in this repo

This repo started as MoneyPrinterTurbo (the `app/`, `webui/` stock-footage generator). Everything below was built on top of it:
about 30 separate production lines, each with its own look and engine. Before you work in a folder, read its `CLAUDE.md` (or the
script's docstring when there is none). The rig setup for a new PC is in [rig/README.md](rig/README.md).

**Engines in one line each**
- **ComfyUI stack** (`C:\AI\ComfyUI`, driven from code by [realdrama/engine/comfy.py](realdrama/engine/comfy.py)): Z-Image-Turbo stills,
  **LTX-2.5** image-to-video *with its own dialogue audio + lip-sync*, Qwen-Image-Edit-2511 fixes and face passes, Wan 2.2 (old, silent).
- **MPT2** ([MPT2/engine](MPT2/engine)): the faster stage-ordered LTX renderer (stills -> pick -> previews -> Whisper check -> finals), torch cu130.
- **Remotion** (React/TypeScript, `*/motion/`): typography, UI cards, beat-synced motion design, sims drawn from data.
- **Pure Python** (numpy/PIL/pymunk + ffmpeg pipe): physics sims, pixel-art shows, Vox collage, chemistry sims, sound synthesis.
- **Blender 4.5** (EEVEE) for blender-fusion; **FLUX** (separate env) for panchtantra / knownissues / spare art.

GPU column: **LTX** = needs the full ComfyUI stack + video model; **img** = Z-Image / Qwen-Edit / FLUX only; **none** = CPU + ffmpeg/Remotion.

## Photoreal AI drama and generated video (ComfyUI + LTX-2.5)

| Folder | What it makes | Look | GPU | Entry |
|---|---|---|---|---|
| [realdrama/](realdrama/CLAUDE.md) | AI-Drama web series: POWER LEVEL: 4 (10 min episodes), DEXTER: WHAT IF? (30 vertical shorts), TIME HI PAISA HAI (Hindi object-head drama, `series/intime`) | photoreal live action, model-generated dialogue (never TTS) | LTX | `realdrama/engine/build.py <show.epNN> stills\|pick\|faces\|clips\|check\|cut`, `series/<show>/run.py` |
| [MPT2/](MPT2/CLAUDE.md) | Same pipeline, measured + 2.4x faster; TURBO TOLI (Hinglish car sentai season), SHAKTIMAAN vs KILVISH fight short | glossy 3D / photoreal | LTX | `MPT2/engine/render.py <show> stills\|pick\|previews\|check\|finals --env cu130` |
| [memelive/](memelive/CLAUDE.md) | 10-min 16:9 "famous animal memes brought to life" | meme photo frozen, then one unbroken live take | LTX | `memelive/make.py stills\|pick\|clips\|qc\|sheets\|cut` |
| [animalcam/](animalcam/CLAUDE.md) | "Ranking the funniest AI dog videos" shorts, rank 5 -> 1 | fake doorbell / CCTV / bodycam footage | LTX | `animalcam/make.py all stills\|clips\|cut` |
| [selfcast/](selfcast/CLAUDE.md) | AI-twin vlogs of the repo owner (capture studio, voice clone, LTX + LatentSync) | self-shot phone look | LTX + LatentSync | `selfcast/engine/make.py <brief> ...` (needs the owner's private capture library `me/`, never in git) |
| [discfilm/](discfilm/CLAUDE.md) | Experiment: recast a movie scene with our character (Wan Animate, SAM2, ProPainter) | matches source | Wan Animate | private experiment; source + output never in the repo |
| [wildbound-art/](wildbound-art/CLAUDE.md) | Creature + avatar art for the Wildbound game | game art cut-outs | img | `wildbound-art/pipeline.py all <assets>` |
| [openshorts-local/](openshorts-local/clipper.py) | Long video -> 9:16 or landscape clips, Claude picks the moments | captions + reframing | CPU/GPU whisper | `openshorts-local/clipper.py`, skill `openshorts-clipper` |

## Motion design and product films (Remotion)

| Folder | What it makes | Look | GPU | Entry |
|---|---|---|---|---|
| [flayel-videos/](flayel-videos/CLAUDE.md) | Flayel launch films (16:9 SaaS, kinetic type, cursor, 3D UI cards) | Flayel brand: cream stage, bird badge | none (EffectCraft polish optional) | beatmap.py -> `<Film>.tsx` -> stills.mjs -> render -> polish.py |
| [recaphub-promo/](recaphub-promo/CLAUDE.md) | RecapHub promo films v3 (`recaphub-videos/` = v1/v2 kept for comparison) | off-white, League Spartan, one orange CTA, no purple | none | `render.ps1` |
| [design-work/](design-work/CLAUDE.md) | 30 reference style films + [STYLEBOOK.md](design-work/STYLEBOOK.md): hooks, anim styles, b-roll, cuts, beat-morphs | per style | none | `node scripts/stills.mjs auto <ID>`, `render.ps1` |
| [beat-films/](beat-films/CLAUDE.md), [beat-films-v2/](beat-films-v2/CLAUDE.md) | 20 full-song beat-synced films; v2 = a different visual world per song | v1 cream poster, v2 20 worlds | none | `analyze.py` -> `plan.py` -> `render.ps1` |
| [beat-films-flayel/](beat-films-flayel/CLAUDE.md) | 400 Flayel ads (10 topics x 10 song worlds + 15 s cuts), props generated on the GPU | the beat-film worlds + themed Vox insert | img + LTX | see its CLAUDE.md |
| [instavideos/](instavideos/CLAUDE.md) | Six niche shorts accounts x 20 + Daily Sensory: ball sims, tricks, reveals, reflex tests, marble leagues | per account palette, `@daily.sensory` | none | `catalog.py` -> `batch.py all` |
| [viral-shorts/](viral-shorts/engine) | Physics trap gauntlets, 1000 Rings meme sounds, ASMR sim audio, cups/breaker/mech courses | bright sim shorts | none | `viral-shorts/engine/*.py` + `motion/` |
| [weapon-wars/](weapon-wars/catalog.py) | 14 pixel weapons, wheel spin, spinning-top fights, 20 matchups | retro arcade pixel / CRT (never neon AI look) | none | `weapon-wars/batch.py all` |

## Explainers and code-drawn series (Python)

| Folder | What it makes | Look | GPU | Entry |
|---|---|---|---|---|
| [voxstyle/](voxstyle/CLAUDE.md) | Vox-style explainers; series TOKEN BY TOKEN (20 LLM reels), FLAYEL EXPLAINED (37 reels) | cream paper collage, one red accent | img (cutouts, props) | `voxstyle/engine/vo.py` -> `render.py` -> `score.py` -> `final` |
| [physics-vault/](physics-vault/fibcut.py) | Fibonacci fruit cuts and other physics sims | pixel art | none | `physics-vault/fibcut.py` |
| [chemistry-lab/](chemistry-lab/experiments.py) | 10 simulated chemistry experiments (BZ spirals, Turing patterns, ferrofluid...) | lab sim | none | `chemistry-lab/experiments.py all` |
| [blender-fusion/](blender-fusion/make.py) | "Blend It": two items -> blender -> fused result | photoreal Blender EEVEE | Blender | `blender-fusion/make.py all` (Blender 4.5 portable, path in make.py) |
| [panchtantra/](panchtantra/engine/build.py) | Panchatantra storybook videos with narration | FLUX illustrations | img (FLUX, `D:\panchtantra-env`) | `panchtantra/engine/build.py voices\|video` |
| [knownissues/](knownissues/BIBLE.md), [spare/](spare/BIBLE.md) | 10-min cartoon sci-fi comedy; zine-collage riso adult comedy | FLUX art + puppet motion | img (FLUX) | `engine/artgen.py`, `engine/render.py` |
| [pastdue/](pastdue/BIBLE.md), [doomnote/](doomnote/whatif01.py) | earlier long-form pixel show; anime-style "what if" sketches (both superseded) | pixel / cel anime | none | `engine/play.py`, `engine/film.py` |

## Shared tools

| Path | Role |
|---|---|
| [studio/](studio/README.md) | `studio\view.cmd`: live dashboard of every production run (`studio/run.py new ...`); Nice Mind map maker |
| [shortkit/kit.py](shortkit/kit.py) | ffmpeg pipe writer, outlined PIL text, synth, seamless loop finish (physics-vault, chemistry-lab, blender-fusion, rings) |
| [daily-posts/seamless.py](daily-posts/seamless.py) | every posted short loops with no pause at the restart (cut the still tail, 0.4 s dissolve into the opening) |
| [.claude/skills/](.claude/skills) | `video-qc` (run on EVERY video; its `references/lessons.md` is the living list of rejected tells), `ai-webseries`, `openshorts-clipper`, `selfcast-director`, `flayel-brain` |
| [gpu-scope/](gpu-scope) | GPUScope.exe: GPU monitor, every process on the GPU, PTX kernel lab, GPU Week recorder, **Earn** page (mesh host agent) |
| [gpu-rewards/](gpu-rewards/README.md) | GPU mesh coordinator (`npm start`, Node, no deps) + renter `renter/mpt_clip.py` (send an LTX clip job to a friend's GPU) |
| [brain/](brain/README.md) | sync of project memory into Flayel (needs the owner's Flayel MCP login) |
| [rig/](rig/README.md) | set up another PC: hardware check, installer, pinned requirements, model tiers, smoke test, prompts for its Claude |

## Rules that hold across every workflow
1. **Models and envs live on an NVMe `C:\AI`**. Raw renders can go to an HDD (`D:\<show>-raw`); models on an HDD load ~400x slower.
2. **One GPU job at a time.** Never restart ComfyUI, test a model, or start a second render while an LTX job is running.
3. **PATH `ffmpeg` may be ancient**: engines use `.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe`.
4. **Prompts are positive only** (cfg 1: negatives do nothing, and naming a thing in a prompt draws it, even "no X"). Versioned prompt text
   (`REALISM`, clip prompt `v=`) is never edited in place once takes were rendered with it.
5. **Original IP only**: no franchise characters, lookalike designs, logos or real actors' faces.
6. **QC every output** with the `video-qc` skill before anyone sees it, and write new lessons back to its `lessons.md`.
7. Edit source with UTF-8 aware tools (the Edit tool, `[IO.File]`), never PowerShell `Get-Content`/`Set-Content` round trips.
8. Renders, raw footage, model files, music tracks and anyone's face/voice captures are **never committed** (see `.gitignore`).
