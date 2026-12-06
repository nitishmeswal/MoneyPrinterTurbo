# Prompts for the new rig's Claude Code

Paste these into Claude Code on the new PC, **one at a time, in order**. Wait for each to finish and read what it reports.
Each prompt tells Claude what to do, what not to touch, and what to report back.

## Before the first prompt (by hand, ~5 min)

1. Install Claude Code: https://claude.ai/download (desktop app), or in PowerShell: `irm https://claude.ai/install.ps1 | iex`
2. Install Git if it is missing: `winget install -e --id Git.Git`, then open a **new** PowerShell window.
3. Clone the repo and open it in Claude Code:
   ```powershell
   git clone https://github.com/nitishmeswal/MoneyPrinterTurbo.git $HOME\Desktop\MoneyPrinterTurbo
   cd $HOME\Desktop\MoneyPrinterTurbo
   claude
   ```

---

## Prompt 1: check the hardware (changes nothing)

```
Read CLAUDE.md, STUDIO-MAP.md and rig/README.md in this repo. Then run
powershell -ExecutionPolicy Bypass -File rig\check-rig.ps1
and explain the result to me in plain words: my GPU, VRAM, RAM, drives, which model tier this PC gets (nvfp4 / int8 / gguf)
and what that means for speed and quality compared with the studio's RTX 5070. List every BLOCKER and how to fix it
(driver update, disk space, RAM, pagefile). Do not install or change anything yet.
```

## Prompt 2: install the stack

```
Set up this PC as a studio rig by running rig\setup-rig.ps1 one step at a time, in this order:
prereqs, dirs, comfyui, envs, models, node, gpuscope (use -Extras on the envs step). Run each step with
powershell -ExecutionPolicy Bypass -File rig\setup-rig.ps1 -Step <name>. The models step downloads ~75 GB and can take
hours: run it in the background and check on it, do not restart it from zero (it resumes). After every step, tell me
what happened in one or two lines. If a step fails, find the cause and fix it, preferring fixes in rig/ (installer,
requirements) over changes to the engine code; if you must change engine code, tell me exactly what and why.
Never put model files, renders or downloads into the git repo. At the end, show me: ComfyUI path, envs that exist,
models present with sizes, the MPT_LTX_DIT value, and anything that was skipped.
```

## Prompt 3: first real render + timing data

```
Run the rig smoke test: .venv\Scripts\python.exe rig\smoke.py
It renders one Z-Image still and one 5 s LTX-2.5 clip with generated Hindi dialogue and writes a timing report to
rig\reports\. Watch the GPU temperature while it runs (nvidia-smi). If it runs out of memory, rerun with a smaller
--size (576x1024, then 448x768) and tell me which size worked. Then use the video-qc skill on the clip in
C:\AI\mpt2-raw\smoke\ and tell me honestly how it looks and sounds (blur, jitter, lip-sync, voice). Compare the timings
with the studio PC: an RTX 5070 renders a 5 s 704x1280 clip in about 120 s (stage 1 + preview ~17 s, stage 2 ~39 s,
stills ~11 s). Do not commit anything yet.
```

## Prompt 4: GPU Scope + GPU mesh host

```
Open C:\AI\GPUScope\GPUScope.exe --selftest and report the result (it writes %LOCALAPPDATA%\GPUScope\logs\selftest.json).
Then explain to me how to use GPU Scope to see every process that is using the GPU. Then set this PC up as a GPU mesh
host by following C:\AI\GPUScope\host-kit\HOST-SETUP.txt, but point it at the ComfyUI we already installed:
powershell -ExecutionPolicy Bypass -File C:\AI\GPUScope\host-kit\setup-host.ps1 -ComfyDir C:\AI\ComfyUI -Python C:\AI\comfy-env\Scripts\python.exe
(it should find the models already downloaded). Tell me the model file name it prints: I must send that name to the
studio owner. Do not press "Join network" until the studio owner sends the coordinator address.
```

## Prompt 5: send the data back

```
Put the reports from rig\reports\ on a new branch named rig/<my GPU model, e.g. rtx-3060-ti> and push it to GitHub
(do not push to main, and commit only the files in rig\reports\). If I do not have push access, tell me, and instead
print the JSON files so I can send them to the studio owner.
```

## Prompt 6: make a first video with the studio workflow

```
Read STUDIO-MAP.md and pick the workflow I name below. Read that folder's CLAUDE.md fully before doing anything, and the
video-qc skill. Then make one short video with it, following its pipeline exactly (stills -> I pick -> clips -> QC -> cut),
showing me the contact sheets before you spend GPU time on clips. Keep every rule in the folder's CLAUDE.md and in the
"Rules" list of STUDIO-MAP.md (original characters only, positive prompts, one GPU job at a time). This PC's GPU is
smaller than the studio's, so check rig\reports\ for the clip size that worked here and use it.
Workflow: <animalcam | memelive | MPT2 short | instavideos short | voxstyle explainer | ...>  Idea: <your idea>
```

## Prompt 7 (optional): tune the engine for this GPU

```
The engines budget clip size for a 12 GB card (realdrama/engine: clip_size uses 1280*704*7 pixel-seconds; memelive and
animalcam render 1280x704 or 704x1280, max 7 s). Measure what this GPU can actually do: run rig\smoke.py at two or three
sizes and lengths, record peak VRAM and time for each, and propose (do not apply) a per-machine setting, e.g. an env var
that overrides the budget, with the numbers. Write the proposal to rig\reports\<gpu>-tuning.md.
```

---

## House rules for this rig (Claude: follow these on every task)

- Never push to `main`. Work on branches; the studio owner merges.
- Never commit renders, raw stills/clips, model files, music or anyone's face/voice recordings.
- One GPU job at a time: never start ComfyUI tests or a second render while a clip is rendering.
- `selfcast/` needs the owner's private capture library and is the owner's own likeness: do not use it here.
- The `flayel-brain` skill and `brain/` need the owner's Flayel login: skip them on this PC.
