# wildbound-art: art pipeline for the Wildbound game

This folder produces creature lines (egg plus 4 evolution forms) and player avatars (male/female × 8 outfits) for the game in `Desktop\dragonvillageXmiscrit`. It runs on the local RTX 5070 through the realdrama ComfyUI driver (`realdrama/engine/comfy.py`).

## Models
- **Stage 1 and eggs:** Z-Image-Turbo text-to-image, 1024², 9 steps. About 12 s per image once warm.
- **Stages 2–4 and outfits:** Qwen-Image-Edit-2511 (Q5 GGUF + Lightning 4-step). Each stage is an edit of the previous stage, so the face, palette and markings carry over. About 85 s per image, because the 14 GB model streams onto the 12 GB card.

## Flow
1. In the game repo, run `pnpm art:jobs`. This writes `jobs.json` here. The game's content package is the source of truth: names, concept, body plan and element.
2. Run `.venv\Scripts\python.exe -u wildbound-art\pipeline.py all <game>\apps\web\public\assets`. It is resumable and skips existing files.
   - The order is: base, then avatars, then evolve 2/3/4. Each evolve stage is followed by a cut and a publish.
   - The log goes to `C:\AI\wildbound-art.log` when you run it as documented there.
3. Review the contact sheets with `pipeline.py sheet NAME "creature__*__1"`. They are written to `out/sheets`, on a checkerboard so leftover background is visible.
4. Redo a bad image with `pipeline.py reroll KEY`. This bumps the seed and also deletes the later stages that were drawn from it. Then run `all` again to fill the gaps.

## Lessons (keep these)
- **Negative wording does nothing** (cfg 1). Phrase prompts positively. Eggs only came out clean once the prompt described palette, emblem and "abstract patterns" and mentioned no creature at all; otherwise the creature gets painted on the shell.
- **Generic animal briefs drift toward famous franchise designs.** A plain "turtle/crab" brief came out looking like a well-known turtle. Every concept needs distinctive features, and every sheet needs a resemblance check before it ships.
- **Body plan must be locked in every evolve prompt.** "Taller, longer legs" turned a four-legged fox into a humanoid. `BODY` in `pipeline.py` handles this.
- **Cutout** is a flood fill of near-white/light-grey pixels from a 6 px border band. The band matters because the model sometimes draws a faint frame line at the edge. White areas inside a creature survive because the dark outline stops the fill.
- **Storage:** raw images go in `C:\AI\wildbound-raw`, which is on NVMe. Cutouts go in `out/cut`. Published images are 512 px WebP in the game's `public/assets`, plus `manifest.json`.

## Art direction v2 (2026-11-24)
- The user rejected v1 creature forms as cute and samey. Causes: 'cute big eyes' in the base prompt, the same per-element MOTIF on every evolution, and edit-chaining from the baby.
- v2: one brief per line in briefs/<id>.json (anatomy lock, signature, palette, 4 form paragraphs). Each form is drawn fresh with sample_v2.py, 3 seeds each, then picked.
- Spec: dragonvillageXmiscrit/docs/design/art-direction.md. The sample is out/sheets/v2_cokemole_compare.png. Eggs from v1 are kept.
- The anatomy lock matters: without it, forms 3-4 drifted into gorilla or kaiju shapes, and 'shovel claws' became held shovels.
