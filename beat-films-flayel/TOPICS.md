# FLAYEL beat-films: the explainer topics

These are beat-synced 9:16 product explainers for **flayel.com**, made for YouTube ads and social posts.
They have no voiceover. The song carries the energy, and every cut, word and click lands on the song's real beat grid.

Each film is built from three things:
- one beat-films world (its own song, renderer and transitions), with the placeholder brand copy replaced by real Flayel copy;
- **real product footage**: the flayel.com and app recordings from `flayel-videos/2026-11-14`;
- **Vox-style explainer inserts**: paper collage, cut-out props, marker circles, stamps and typewriter labels.

Most films also carry one or two faceless photoreal b-roll shots, made on **MPT2** (LTX-2.5, cu130).

Every film follows the brand rules: the bird badge stays on screen the whole time, the shiny-bird sting plays once at the problem-to-Flayel turn, and the end card shows flayel.com.
Every claim comes from the product (the landing page, the app, and the flayel-api code facts in `voxstyle/series/flayel/bible.py`).
Pricing, user numbers and the founder's name are left out.

**Who Flayel is for.** Flayel is not another AI tool or SaaS dashboard. It is the memory that sits *under* the AI tools a
builder already uses (the landing page calls it "Project continuity for AI builders"). Series A says what it is and why it exists.
Series B shows a new user how to start. It also widens adoption past developers to anyone running a long project
through AI chats: founders, freelancers, students, designers, writers and creators.

Every topic is made in **all 10 song worlds** (noir/Trunks, track/Victory Lap Five, pulse/GRIT, cctv/NO TRESPASSING,
scrapbook/Tour, truck/Maruti, ember/Blood Sweat & Tears, vhs/Instant Crush, particles/SPITFIRE, doodle/Namastute):
20 topics x 10 worlds = 200 full films + 200 15-second cut-downs.

## Series A: what Flayel is (main use + vision)

| id | title / hook | the one point | real proof on screen |
|---|---|---|---|
| **A01** | **YOUR AI FORGETS** | Every new chat starts with amnesia. Flayel is the memory layer: vision, stack, decisions and progress, handed to every AI. | landing hero, blank AI chat, Project Brain, bird inject |
| A02 | NOT ANOTHER AI TOOL | It isn't a chatbot or a dashboard you move into. It's the memory under the AIs you already use. | landing "for AI builders", bird on Perplexity, MCP |
| A03 | MODELS CHANGE. YOUR VISION STAYS. | Models get replaced every few months. Your vision is the scarce input, and Flayel keeps it, so the best model of the day can build it. | voice notes, Project Brain vision bucket |
| A04 | ONE MEMORY, EVERY AI | One context block in five dialects: XML for Claude, bullets for Cursor, prose for ChatGPT and Gemini, plus universal. | live context builder, format clicks |
| A05 | THE 15-MINUTE CONTEXT DUMP | A race: typing the whole project again vs one tap of the bird. | typed dump vs bird inject |
| A06 | PROJECTS DIE QUIETLY | Projects don't crash. They go quiet. Sessions, recency and "pick up here" keep the pulse. | sessions & progress, overview |
| A07 | YOUR IDE READS IT | Over MCP, Claude Code and Cursor list your projects, read their context, open your drafts and log the session back. | MCP tool list, IDE inbox |
| A08 | A SCORE YOU CAN'T FAKE | The Ship Score (0-100) is a formula, not an AI guess: memory 20, sessions 15, recency 10, execution 20, progress 13, traction 22. | tasks, milestones, score ring |
| A09 | A COFOUNDER WHO READ EVERYTHING | The Crown reads your whole project and turns paper ships into first steps. | the Crown, captures fold |
| A10 | THE BIRD ON EVERY PAGE | The Chrome extension: inject your context into ChatGPT, Claude, Gemini or Perplexity, and get insights on any page. | bird on Stripe docs, inject |

## Series B: start here (beginners + who else it's for)

| id | title / hook | the one point | real proof on screen |
|---|---|---|---|
| B01 | SAY IT, DON'T TYPE IT | Talk your project in. Flayel fills it in while you speak, and every idea becomes a draft card. No account needed. | live voice flow, draft cards |
| B02 | YOUR FIRST FIVE STEPS | The five onboarding steps: project, memory (fill three), personality, momentum, your brain. | live onboarding steps 1-5 |
| B03 | WHAT GOES IN A PROJECT BRAIN | The buckets: vision, architecture, progress, decisions, user feedback, monetization. Fill three and the AI already knows you. | Project Brain, "fill the first three" |
| B04 | PICK HOW YOUR MEMORY THINKS | Six personalities: Launcher, Explorer, Grower, Scaler, Artisan and Operator. | live personality step |
| B05 | SHOWER THOUGHT TO SHIPPED | Captures: a thought on a walk lands in the project, not in a random notes app, and the Crown folds it in. | thoughts & paper ships |
| B06 | NOT A CODER? STILL A BUILDER. | If you build anything long with AI (a startup, a client project, a thesis, a channel), you need the same memory. | landing, personalities, cards |
| B07 | SWITCH AIs WITHOUT STARTING OVER | Each vendor keeps its own memory (lock-in). Flayel's memory goes with you to any model. | five formats, bird inject |
| B08 | PLAN MY WEEK | Open tasks turn into a week plan with AI, and the week grid fills itself. | week before / after, tasks |
| B09 | LOCKED TIGHT | Where your memory lives: no keys in the browser, row-level security and personal tokens. | auth, bird connect |
| B10 | DAY 1 TO DAY 7 | A beginner's first week: speak it, fill three buckets, add the bird, capture, ship. | voice flow, dashboard (3 projects + Ship Scores) |

## Format
- Full films run 30-45 s, cut from the song's own hook-and-drop window, in 1080x1920 at 30 fps, mastered to -14 LUFS.
- **Music = instrumentals** (user 2026-12-02: "remove the lyrics, keep the beats"): Demucs htdemucs `no_vocals` stems in
  `songs_inst/`, same length and timing as the originals so the beat grid holds. This does NOT make them copyright-free:
  the instrumental is still the song's composition and master recording. For paid ads, swap in licensed / royalty-free
  tracks (the engine re-cuts any song once it has a v2 analysis).
- Shape: a hook (the problem) in the first second, the drop on the escalation, the shiny-bird sting on the turn, real
  product proof plus a themed Vox insert in the groove, a callback payoff, and a flayel.com end card.
- **15 s cut-downs** (`<id>-15s`): hook -> the bird lands on the song's biggest drop -> one real product proof -> end card,
  in whole/half bars, 12.6-14.6 s. They fit 15 s non-skippable in-stream ads, Shorts and Reels. (YouTube *bumper* ads
  are 6 s max: these need a further cut for that slot.)
- QC before handover: video-qc (vqc.py, a 1 fps scan, zoom strips, loudness), review_crops.py (no edge cuts a word),
  a check that every claim is in the facts, and a check that no two films share a concept.
