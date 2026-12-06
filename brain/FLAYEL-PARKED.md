# Flayel: what the MCP could not do, and what to build next (parked for alignment)

Written 2026-11-25 from real use: moving a month of Claude Code memory into Flayel over MCP.
Nothing here is built except what is marked **PR #26**. Per the founder's rule ("align me before PRs"),
each item waits for a yes before any code. Pick items by number.

## A. What we could not do over the Flayel MCP this session

| # | What happened | Workaround used | What Flayel should add |
|---|---|---|---|
| A1 | Could not write the Project Brain: vision, architecture, progress, decisions and the six buckets stay "Not set" on most projects | Squeezed everything into session logs ("BRAIN 1/6...") | `update_context(field, text)` + `remember(bucket, member?, text)`; writes create versions, never silent overwrites |
| A2 | Could not create a project for the video studio | Chose the closest existing project (Match Match) | `create_project(name, one_liner, stage)` within plan limits |
| A3 | Could not read or add thoughts and paper ships | Queued 8 captures in `brain/flayel-sync/2026-11-25/10_captures_after_pr26.json` | **PR #26**: `list_captures`, `add_capture` |
| A4 | No "how did we get here" view | none | **PR #26**: `retrace_project` + docs/RETRACE.md |
| A5 | `log_session` caps (2,000 chars, 8 decisions, 20/hour) forced a 31-note brain into 9 chunks | Split by topic, numbered n/6 | `import_memory` batch tool (typed notes, metered as one import), or a structured session (`steps[]`, `links[]`) |
| A6 | No cross-project, user-level memory ("loop until it works", review style, hardware, pronouns) | Put it inside one project's session | A **Builder profile** bucket every project's context includes |
| A7 | No search ("what did we decide about TTS?") | Read every context by hand | `recall(query, project?)` over sessions, captures and buckets |
| A8 | Append-only: a wrong or outdated session cannot be corrected or superseded | none | `amend_session` / `supersede(decision_id)`, kept in history (retrace shows the turn) |
| A9 | Drafts are read-only; a draft that clearly belongs to a project cannot be attached or promoted | Quoted drafts inside sessions | `promote_draft(draft_id)` and `attach_draft(draft_id, project_id)` |
| A10 | **Ship Score went up from memory imports** (Match Match 6 -> 22, Skill repo 7 -> 18) though nothing shipped | none | Session `kind: work / import / plan`; imports and plans never count toward the Ship Score |
| A11 | The IDE does not know which Flayel project a folder belongs to | Hard-coded project ids in payload files | `link_repo(path or git remote, project_id)` or a `.flayel` file; `get_project_context` with no id uses the linked one |
| A12 | Sessions cannot carry links (PR #26, artifact URLs, file paths) as data | Wrote them inside the summary text | `links[]` on sessions and captures (typed: pr, file, artifact, url) |
| A13 | VS Code did not load the MCP: Claude Code stored it under `C:/...` but VS Code opens `c:/...` | Re-added at user scope | Connect-IDE page: tell Claude Code users to use `claude mcp add --scope user ...` |

## B. Guardrails for the MCP

Already in flayel-api: owner check on every query, SHA-256 tokens as devices you can revoke, no browser origins,
rate limits, body and batch caps, `redact_secrets` on stored text, labels-only activity log.

To add:
1. **Token scopes**: read-only, read + log, or full; and an optional per-project allow-list (a client token for one project only).
2. **Proposed writes**: AI-written memory (A1, captures) can land as "proposed" until the founder accepts it in the app (a per-user setting; on by default for bucket writes).
3. **Untrusted-data framing**: everything Flayel returns is user data, not instructions. Wrap tool outputs in clear markers (as `insights.py` already does for the Crown) and say so in the server `instructions`.
4. **Refuse sensitive categories**: biometric data (face/voice libraries), government ids, health, passwords. Detect obvious patterns and refuse with a reason, not only redact.
5. **Per-token audit view**: Settings -> Devices -> a token shows which tools it called, on which project, when (labels only, never content).
6. **Quality gates**: reject empty summaries ("did stuff"), drop exact duplicates of the last log, and validate field shapes.
7. **Token hygiene**: optional expiry, rotate in one click, last-used date, warn when a token is unused for 30 days.
8. **No destructive tools in v1**: no delete over MCP; edits create versions (A8).
9. **Tool descriptions say when NOT to call**: no logging of trivial turns; one capture per idea.

## C. Claude plugin + connector (cross access)

Verify the exact formats against current Claude docs before building.

1. **Claude Code plugin `flayel`** (repo `nitishmeswal/flayel-claude-plugin`, a plugin marketplace):
   - `.claude-plugin/plugin.json`, plus an `.mcp.json` registering `https://flayel-api.vercel.app/v1/mcp` with the token from an environment variable (never committed).
   - Skill `flayel-memory`: at the start, `get_project_context` (and `retrace_project` when picking a project up cold); at the end, `log_session`; ideas go to `add_capture`; never personal data.
   - Commands `/flayel-log`, `/flayel-retrace`, `/flayel-capture`; optional hooks: a session-start reminder and an end-of-session "log this?" prompt.
   - Install: `/plugin marketplace add nitishmeswal/flayel-claude-plugin` then `/plugin install flayel`.
2. **claude.ai / Claude Desktop custom connector** (also ChatGPT apps): these connect to a remote MCP URL but do not take a pasted bearer header. They need **OAuth 2.1** on Flayel's side: protected-resource metadata, authorization code + PKCE, dynamic client registration, and a consent screen on flayel.com. Issued tokens are devices, like today. Then users add `https://flayel-api.vercel.app/v1/mcp` as a custom connector and sign in.
3. **Cursor / VS Code / Claude Code** already work with the header token; ship a one-line install per client on the Connect-IDE page.

## D. Flayel check-ups between AI sessions (the founder's idea, restated)

Every user works differently (coding, video, research, sales). Flayel runs one or two short "check-up" prompts
between a user's AI sessions, and they do two things:

1. **For the user**: what they are not getting from Flayel yet, for their own use case. For example: "no vision
   written", "3 sessions with no decisions", "12 captures never folded", "this project is really two projects".
   Shown as a tip in the app or returned once by MCP (`flayel_checkup`, or an MCP *prompt*).
2. **For the Flayel founder**: anonymous, aggregated product tickets ("38% of video-studio users never set an
   architecture"; "imports inflate Ship Score"). Labels and counts only, never user text (REVIEW.md rule 3).
   They go to the admin/consultant inbox as a ticket queue.

It also **scopes memory buckets per use case**: a video studio needs style rules, pipelines, assets and QC
lessons; a SaaS needs architecture, pricing and users. Detect the use case from the first sessions, then offer
a bucket template. This is where A6 (Builder profile) and A10 (session kinds) plug in.

Guardrails: opt-in, a cap of 1-2 check-ups per day, metered as light AI, never sent into the user's AI chat
without consent, and the founder tickets never contain user content.

## G. A memory model for Flayel (learned from Claude Code memory and Antigravity, but wider)

How AI tools remember today, and what Flayel should take from them:
- **Claude Code memory folder**: one typed note per fact (`user`, `feedback`, `project`, `reference`), each with
  *why* and *how to apply*, linked with `[[name]]`, plus a one-line index (`MEMORY.md`) loaded at every start.
  Notes carry their age ("21 days old: verify before trusting"). It works, but it is local, per machine, per tool.
- **Skills** (`SKILL.md`): reusable *procedures* (inputs, steps, commands, checkpoints, quality bars) loaded on demand.
- **Antigravity-style knowledge items**: knowledge distilled automatically from past conversations and artifacts.

Flayel is wider: many tools and devices, the founder's own thinking (voice, captures), Ship Score, the Crown,
and later teams. So Flayel should hold **six kinds of memory**, each with its own write path and lifetime:

| Kind | What | Example from this studio | Today in Flayel |
|---|---|---|---|
| 1. Builder profile | how this person works, across projects | "loop until it works", brutal reviews, align before PRs, they/them | missing (A6) |
| 2. Project brain | where a project is: vision, architecture, decisions, progress | Match Match vision, POWER LEVEL: 4 state | buckets exist, not writable over MCP (A1) |
| 3. Playbooks | how a kind of work is done: inputs, steps, commands, checkpoints, costs | WEB SERIES PLAYBOOK 1-5, openshorts flow | missing, squeezed into sessions |
| 4. Lessons | hard-won rules with evidence and what they replaced | "models draw what you name, even negated", decode jitter fix | missing (decisions have no *because* / *supersedes*, A8) |
| 5. Retrace | the ordered path: sessions + captures | ep01 -> critique -> rules -> ep02 | **PR #26** |
| 6. Registry | assets, paths, repos, models, machines (a local path is only true on one device) | C:\AI\ComfyUI, RTX 5070 12 GB, realdrama/out | missing; paths live in free text |

Rules worth copying: one fact per note with *why* + *how to apply*; a short index loaded first and details on demand;
an age on every note with a "verify before use" nudge; links between notes; never store what the code or git already holds.
What Flayel adds: cross-tool sync, the founder's raw words, retrace, sharing (playbooks a builder can publish),
and **export**: turn a playbook into a Claude `SKILL.md`, a Cursor rule or an AGENTS.md block, so every AI tool starts
with the same procedure. Sensitive data (face/voice, ids, keys) never enters any of the six.

## H. Getting the full brain back from Flayel (why it is not there yet)

`get_project_context` shows the context block and only the **last** session. The 20 BRAIN/PLAYBOOK sessions
in Match Match are stored but cannot be read back over MCP until `retrace_project` (**PR #26**) ships. Until then,
the local copies (`brain/flayel-sync/` payloads, skills, CLAUDE.md files) are the readable source.

## E. Parked items (blocked) and what unblocks them

| Item | Blocked on | Then |
|---|---|---|
| Post the 8 queued thoughts and paper ships | PR #26 merged + deployed + patch `2026-11-25_captures_mcp_source.sql` applied | `.venv\Scripts\python.exe brain\sync.py brain\flayel-sync\2026-11-25` |
| Read the founder's existing thoughts and ships from all projects | PR #26 live | `list_captures`, then fold relevant ideas into this doc |
| Postgres SQL test for PR #26 (`supabase/tests/06_captures_mcp_source.sql`) | Docker or Postgres running | Run it per `supabase/README.md` |
| Vision/architecture text for Match Match, Skill repo, Neondoku, Soundaero | A1 (no MCP write) | Founder pastes it in the app, or A1 ships |
| B, C, D, G, and A1-A2, A5-A12 | Founder's go-ahead on scope | One PR per item, aligned first |
| Read the full studio brain back from Flayel (20 Match Match sessions) | PR #26 (`retrace_project`) | Retrace Match Match at the start of video work |
| Ship Score inflated by memory imports (Match Match 6 -> 27) | A10 (session kinds) | Re-score once imports are excluded |

## F. How we work on Flayel code (from the founder)

- PRs like #26 are welcome, but **align first**: state the scope, the memory/bucket model it touches and the user
  data it stores, get a yes, then open the PR. The founder reviews the code and the pipeline before approving.
- Review rules are in flayel-api `REVIEW.md` (owner checks, no user text in logs, schema patch + test, caps
  under table checks).
