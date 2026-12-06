# Setting up a second studio rig

This folder rebuilds the studio's local video stack on another Windows PC, so it can make videos with the same workflows
(see [../STUDIO-MAP.md](../STUDIO-MAP.md)), run GPU Scope, and join the GPU mesh as a host. It also collects timing data
from every rig, so we can compare GPUs on the same shot.

**Easiest path:** install Claude Code, clone the repo, and paste the prompts from [CLAUDE-PROMPTS.md](CLAUDE-PROMPTS.md) one at a time.

## What the PC needs

| | Minimum | Good |
|---|---|---|
| GPU | NVIDIA RTX 30/40/50 with 8 GB | 12 GB+ (RTX 50 runs the exact studio files) |
| RAM | 32 GB | 64 GB (the 22B video model + 12B text encoder stream through RAM) |
| Disk | ~130 GB free on an **SSD/NVMe C:** | 200 GB+ |
| Driver | 570+ | 580+ (needed for the faster cu130 env) |
| OS | Windows 10/11 | |

`check-rig.ps1` measures all of this and prints the blockers.

## Model tiers (picked automatically from the GPU)

The studio PC (RTX 5070) uses an **NVFP4** build of LTX-2.5 that only RTX 50-series cards can run. Other cards get the same model
in another format. The engine reads the file name from the `MPT_LTX_DIT` user variable, which `setup-rig.ps1 -Step models` sets.

| Tier | Cards | LTX-2.5 22B file | Size | Expect |
|---|---|---|---|---|
| `nvfp4` | RTX 50xx | `ltx-2.5-22b-distilled-transformer-nvfp4.safetensors` | 17.4 GB | studio speed (~120 s per 5 s 704x1280 clip on a 5070) |
| `int8` | RTX 30/40 with 16 GB+ (3090, 3090 Ti, 4060 Ti 16G, 4080, 4090) | `...-distilled-transformer-comfy-int8-convrot.safetensors` | 20.0 GB | same quality; speed: measure with smoke.py |
| `gguf` | 8-12 GB cards (3060 Ti, 3070, 3080, 4060, 4070) | `ltx-2.5-22b-distilled-Q4_K_M.gguf` (unsloth) | 12.6 GB | slower (weights stream over PCIe every step); start at 576x1024, 5 s |

Everything else (Z-Image stills, Gemma text encoder int8, VAEs, Qwen-Image-Edit Q5 GGUF) is the same file on every tier.
An 8 GB card has not been tested yet: the first smoke run on it is the test. If 576x1024 runs out of memory, try `--size 448x768`.

## Steps (what setup-rig.ps1 does)

```powershell
git clone https://github.com/nitishmeswal/MoneyPrinterTurbo.git $HOME\Desktop\MoneyPrinterTurbo
cd $HOME\Desktop\MoneyPrinterTurbo
powershell -ExecutionPolicy Bypass -File rig\check-rig.ps1                    # 1. what this PC has, which tier
powershell -ExecutionPolicy Bypass -File rig\setup-rig.ps1 -Step prereqs      # 2. git, Python 3.12, Node, rclone (winget)
powershell -ExecutionPolicy Bypass -File rig\setup-rig.ps1 -Step dirs         # 3. C:\AI (+ D: mapped to C:\StudioD if there is no D:)
powershell -ExecutionPolicy Bypass -File rig\setup-rig.ps1 -Step comfyui      # 4. ComfyUI + nodes at the studio's commits
powershell -ExecutionPolicy Bypass -File rig\setup-rig.ps1 -Step envs         # 5. .venv, comfy-env (cu128), mpt2-env (cu130)   [-Extras for vox/openshorts/selfcast/latentsync]
powershell -ExecutionPolicy Bypass -File rig\setup-rig.ps1 -Step models       # 6. ~75 GB of models for this tier (resumable)    [-Wan for the old Wan 2.2 engine]
powershell -ExecutionPolicy Bypass -File rig\setup-rig.ps1 -Step node         # 7. Remotion installs + shared node_modules junctions
powershell -ExecutionPolicy Bypass -File rig\setup-rig.ps1 -Step gpuscope     # 8. GPUScope.exe + mesh host kit in C:\AI\GPUScope
.venv\Scripts\python.exe rig\smoke.py                                         # 9. first still + first LTX clip, timings -> rig\reports
```

## What is pinned (frozen from the studio PC on 2026-12-07)

- `requirements/*.txt`: complete `pip freeze` of every env (Python 3.12.10, torch 2.11.0). Installed with `--no-deps`, so the envs match exactly.
  `repo-venv` (assembly, edge-tts, faster-whisper, MoneyPrinterTurbo app), `comfy-env-cu128`, `mpt2-env-cu130`, `vox-env`,
  `openshorts-env`, `selfcast-env`, `latentsync-env`.
- ComfyUI commit `5df2ce62` (2026-11-21); nodes ComfyUI-GGUF `6ea2651e`, VideoHelperSuite `4d907bee`, Frame-Interpolation `26545cc2`.
- Studio nodes shipped in this repo: `comfy_nodes/rd_condcache` (cached Gemma prompts), `comfy_nodes/sc_selfcast` (frozen voice latent),
  `MPT2/comfy_nodes/mpt2_nodes` (exact latents + profiler), `gpu-scope/host-kit/comfyui/gpumesh_nodes` (safe loader for mesh jobs).
- Remotion 4.0.540 via the lockfiles in `recaphub-promo/motion`, `flayel-videos/motion`, `instavideos/motion`.
- Optional, not automated: SageAttention wheel (speed-up for cu128), FLUX env for panchtantra/knownissues/spare (`D:\panchtantra-env`),
  Blender 4.5 portable for blender-fusion, LatentSync checkpoints for selfcast.

## Not in the repo (by design)

Rendered videos, raw stills/clips, model files, music tracks, character reference stills of finished shows, the owner's face/voice
captures (`selfcast/me/`) and anything under `out/`. A new rig makes its own. Ask the repo owner if you need a show's reference stills
or the songs for the beat films; they are shared privately, not through git.

## GPU mesh host (rent this GPU to the studio while idle)

After step 8: start `C:\AI\GPUScope\GPUScope.exe` (the Overview/Processes pages show every process using the GPU), then follow
`C:\AI\GPUScope\host-kit\HOST-SETUP.txt`, pointing `setup-host.ps1` at this PC's ComfyUI:

```powershell
powershell -ExecutionPolicy Bypass -File C:\AI\GPUScope\host-kit\setup-host.ps1 -ComfyDir C:\AI\ComfyUI -Python C:\AI\comfy-env\Scripts\python.exe
```

It prints the model file name this host has. The studio sends jobs to it with
`gpu-rewards\renter\mpt_clip.py --dit <that file> --vram <GB> --size <WxH>`.

## Reports

`check-rig.ps1` and `smoke.py` write JSON to `rig/reports/` (GPU, VRAM, RAM, driver, stage timings, peak VRAM, peak temperature).
No names, paths or personal data. Commit them on a branch (see CLAUDE-PROMPTS.md): that is the per-GPU data the studio compares.
