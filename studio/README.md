# studio/: watch any production without asking Claude

The founder gives the input (what video, which formats), approves at checkpoints, and watches the rest here.
Claude runs the pipeline in the Claude session and keeps the run record current; the viewer also reads the real
files on disk, so it stays accurate between Claude's updates.

```
studio\view.cmd                        live dashboard in its own window (latest run; [n]/[p] to switch runs)
.venv\Scripts\python.exe studio\view.py --once      one snapshot in this terminal
.venv\Scripts\python.exe studio\run.py list         all runs and what is waiting for the founder
```

Viewer keys: **[a]** approve what is waiting · **[o]** open it · **[f]** open the output folder · **[n]/[p]** runs · **[q]** quit.
To ask for changes instead, tell Claude in chat (Claude records it with `run.py changes`).

## What it shows
- Header: title, kind, the founder's brief, deliverables, elapsed time, ETA, overall progress.
- Pipeline: every stage with status (✔ done, ▶ running, ⏸ waiting for you, ✖ failed, · pending), live counts and detail.
  Web series stages are probed from the episode itself (stills, face pass, clips with minutes per clip and ETA,
  Whisper check results, final and clean cut); clip jobs from openshorts-local (prep, picks, landscape and vertical
  renders); vlogs from the selfcast capture library.
- Waiting for you: test clips, sheets and cuts to approve, with their paths.
- Activity: what Claude is doing now and the last events. Machine: GPU load, VRAM, temperature, ComfyUI queue, free disk.
- Outputs: every file and folder made so far.

## Run kinds (stage templates in `core.py`)
- `webseries`: brief, script, stills, ⏸ stills sheet, face pass, clips, QC, ⏸ partial cut, final cut, clips, ⏸ final, Flayel.
- `vlog` (selfcast): brief, capture, script, voice, first frames, clips, QC, ⏸ test clip, edit, clips, ⏸ final, Flayel.
- `clips` (any long video): prep, pick, render, ⏸ review.

## How Claude drives it (also in the ai-webseries / openshorts-clipper / selfcast-director skills)
```
run.py new --kind webseries --title "..." --brief "<founder's words>" --deliver "episode 16:9" --deliver "landscape clips" --episode <show>.epNN
run.py stage latest script done --note "108 shots"         run.py event latest "rendering clips"
run.py link latest --clipjob openshorts-local\jobs\<job>   run.py wait latest review_stills "Stills sheet" <path>
run.py show latest   (read approvals before continuing)    run.py finish latest
```
Runs live in `studio/runs/<id>/run.json` (gitignored).
