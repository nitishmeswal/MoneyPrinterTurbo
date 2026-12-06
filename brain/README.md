# brain/: Flayel as the cloud brain for this studio

Claude Code keeps a local memory (typed notes in `~/.claude/projects/<repo>/memory/`). The founder wants that
memory, its reasoning and the processes behind it to live in **Flayel**, so any AI tool (and the founder, later)
can pick a project up with full context and retrace how it got there.

## What goes where (decided 2026-11-25)
| Flayel project | What it holds from this repo | Why there |
|---|---|---|
| **Match Match** | VIDEO STUDIO BRAIN 1-6: how we work, short-form accounts, story shows, photoreal AI video, motion/brand films, selfcast (human-clone video maker) | Its vision starts "after completing the video generation pipeline and the human cloning video generator" |
| **gpu-rewards** | The studio as first renter (GPU cost per second of video, job constraints) | Its wedge is batch ComfyUI jobs |
| **Skill repo** | Learning receipt #1 (hidden skills surfaced from a month of memory) | Its vision: surface what a builder learns while using AI tools |
| **Flayel** | Cloud-brain experiment, Retrace paper ship, MCP gaps | It is the product being dogfooded |

Never into Flayel: the selfcast capture library (face/voice = biometric), secrets, anything personal.

## How it is sent (retraceable)
- `flayel-sync/<date>/*.json` = every call made, in order (`{"tool", "args"}`), kept in git as the record.
- `flayel-sync/<date>/sent.log` = what Flayel answered for each call. Re-running skips what is already `ok`.
- `.venv\Scripts\python.exe brain\sync.py brain\flayel-sync\<date> [--dry]`
- `flayel_mcp.py` = direct JSON-RPC client (`tools`, `call <tool> '<json>'`); the token is read from
  `~/.claude.json` at runtime and never written here.

## Tools Flayel has over MCP
- Live: list_projects, get_project_context, list_drafts, get_draft, check_inbox, log_session (append-only, 2,000 chars).
- **flayel-api PR #26** (open, 2026-11-25): list_captures, add_capture, retrace_project + `docs/RETRACE.md`.
  After it is merged, deployed and the patch `2026-11-25_captures_mcp_source.sql` is applied, re-run
  `sync.py brain\flayel-sync\2026-11-25` to post the 8 waiting thoughts and paper ships (`10_captures_after_pr26.json`).
- Still missing for a full brain: remember / recall / forget, create_project, update_context (vision, architecture...).

## Parked for alignment
`FLAYEL-PARKED.md`: everything the MCP could not do (A1-A13), MCP guardrails, the Claude plugin + connector,
between-session check-ups with founder tickets, and what each blocked item waits on. Nothing there is built
without the founder's go-ahead. `11_backlog_after_pr26.json` posts it as paper ships once captures are live.

## To retrace or continue a project from Flayel
1. `get_project_context` (where it is now), then `retrace_project` once PR #26 is live (how it got there).
2. Replay the BRAIN sessions in order; a later decision overrides an earlier one.
3. Log finished work back with `log_session` (and `add_capture` for ideas), so the path stays whole.
