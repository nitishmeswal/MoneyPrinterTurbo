# MoneyPrinterTurbo studio

A local AI video studio built on top of MoneyPrinterTurbo (`app/`, `webui/` = the original stock-footage generator).
Windows + PowerShell 5.1; GPU work runs through a headless ComfyUI at `C:\AI\ComfyUI`.

- **Start at [STUDIO-MAP.md](STUDIO-MAP.md)**: every workflow folder, its look, engine, GPU needs and entry command.
  Then read the chosen folder's own `CLAUDE.md` before changing or rendering anything there.
- **New PC / second rig**: [rig/README.md](rig/README.md) (hardware check, installer, model tiers) and
  [rig/CLAUDE-PROMPTS.md](rig/CLAUDE-PROMPTS.md).
- **Every finished video** goes through the `video-qc` skill (`.claude/skills/video-qc`), and new lessons go back into its
  `references/lessons.md`.
- Python: repo `.venv\Scripts\python.exe` for orchestration; ComfyUI envs are `C:\AI\comfy-env` (cu128) and `C:\AI\mpt2-env` (cu130).
  The LTX model file comes from `MPT_LTX_DIT` (unset = the RTX 50 NVFP4 file); see `realdrama/engine/comfy.py`.
- Never commit renders, raw media, model files, music or face/voice captures; the repo is public.
