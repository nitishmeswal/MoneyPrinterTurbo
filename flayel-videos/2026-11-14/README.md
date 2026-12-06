# Flayel films, 2026-11-14

Twenty 16:9 product films for Flayel, made the way the RecapHub remake was made (`recaphub-videos/2026-11-14`): **real product footage only**, cut to composed music, with blur-in kinetic type, camera dives, crop → uncrop and depth-of-field lifts. Brand: night navy for hooks, the app's own cream grid for the product, the small bird badge on screen throughout, one shiny-bird sting per film at the turn, and the navy end card with **flayel.com**.

## Where the footage comes from

| Source | What was recorded | How |
|---|---|---|
| **flayel.com (live)** | The voice flow ("Speak your project"), the five onboarding steps, draft cards, the landing page and its live context builder (five formats) | `capture/record.cjs` as a signed-out visitor. A scripted speech recogniser (`capture/fake-voice.js`) stands in for the microphone, so the real voice UI runs with a known sentence. **Draft saves are intercepted, so nothing was written to Flayel's database.** |
| **The app (latest `origin/main` of flayel-web, Nov 14)** | Dashboard, workspace overview, the Crown, Project Brain, thoughts and paper ships, tasks and Ship Score, the week planner, sessions and progress, milestones, notifications | The production build ran locally against `capture/mock-api.cjs`, which serves a demo account (`capture/demo.json`: the project "Beam", built by `capture/demo-data.ts`). The context blocks and Ship Scores in it are computed by Flayel's own code. |
| **The bird (real extension, latest `origin/main`, unmodified)** | Insight on a real Stripe docs page; Inject into a real Perplexity chat | Loaded into Chromium, connected to the local app, then driven with real mouse clicks (it lives in a closed shadow DOM). |

Each take is a 2× screencast (2880 × 1800, 30 fps) with a log of every click, so the films draw a synced macOS cursor (`motion/public/rec/<take>.mp4 + .json`). Stills are in `motion/public/shots/`.

## The films (`out/`)

| # | File | Concept (each one distinct) | Real footage |
|---|---|---|---|
| 01 | `flayel-01-teaser.mp4` (20 s) | "Your AI tools forget." The "New chat" cascade, then a fast montage | voice, brain, inject, Crown, tasks |
| 02 | `flayel-02-intro.mp4` (47 s) | Meet Flayel: five numbered loops, Capture → Remember → Restore → Think → Ship | one take per loop |
| 03 | `flayel-03-hero.mp4` (58 s) | The flagship: Monday 9:04 AM, a blank AI, then the whole story of Beam | the blank Perplexity, voice, brain, inject, Crown, tasks, dashboard |
| 04 | `flayel-04-voice.mp4` | Speak your project: the live notes fill as you talk | live voice take |
| 05 | `flayel-05-cards.mp4` | Every idea gets a card (a live counter: 1 → 3 draft ideas) | live draft cards |
| 06 | `flayel-06-steps.mp4` | Your brain in five steps (a 1–5 progress rail) | live onboarding |
| 07 | `flayel-07-personality.mp4` | Memory personalities: the six real ones from flayel.com's API | live personality step, brain lens |
| 08 | `flayel-08-momentum.mp4` | Today? This week? This month? | live momentum step |
| 09 | `flayel-09-formats.mp4` | One brain, five formats (the label follows the real clicks) | live context builder, bird inject |
| 10 | `flayel-10-brain.mp4` | The Project Brain: six buckets and their nicknames | app Project Brain |
| 11 | `flayel-11-thoughts.mp4` | Thinking counts: capture a paper ship, fold it in | app captures |
| 12 | `flayel-12-crown.mp4` | A cofounder who read everything | app Crown |
| 13 | `flayel-13-score.mp4` | A score you can't fake (counts up to 74) | app tasks, progress |
| 14 | `flayel-14-week.mp4` | Plan my week with AI | app week grid, tasks |
| 15 | `flayel-15-dash.mp4` | Every project on one calm screen | app dashboard |
| 16 | `flayel-16-bird.mp4` | The bird lives on every page | bird on Stripe docs and Perplexity, bell |
| 17 | `flayel-17-sessions.mp4` | Every chat becomes a session | app progress, overview |
| 18 | `flayel-18-milestones.mp4` | Ship it. Mark it. | app milestones |
| 19 | `flayel-19-dump.mp4` | The 15-minute context dump (stopwatch) vs one click | typed dump, bird inject |
| 20 | `flayel-20-cold.mp4` | Projects don't die loudly, they go quiet | going cold, Pick up here |

## Rebuild

```powershell
# 1. demo account + mock API + the latest web app (production build), for the app takes
cd <flayel-web origin/main checkout>; vite-node --root . --config vitest.config.ts <repo>\flayel-videos\2026-11-14\capture\demo-data.ts <repo>\flayel-videos\2026-11-14\capture\demo.json
node flayel-videos\2026-11-14\capture\mock-api.cjs            # :8787 (FLAYEL_API_URL in the app's .env.local)
next build; next start -p 3000
# 2. record (all takes, or name them)
cd flayel-videos\2026-11-14\capture; node record.cjs            # or: node record.cjs live-voice bird-inject
# 3. music, review sheets, render (+ master to -16 LUFS)
.\.venv\Scripts\python.exe flayel-videos\2026-11-14\compose.py all
cd flayel-videos\2026-11-14\motion; node scripts\sheets.mjs Teaser Hero
powershell -File flayel-videos\2026-11-14\render_all.ps1          # or: render_all.ps1 Teaser Hero
```

## Notes

- Claims on screen come from the product itself: the landing page ("Your AI tools forget. Flayel remembers.", "the 15-min context dump"), the onboarding copy, and the app.
- "An hour back a day" in film 19 is plain arithmetic (four new chats × 15 minutes), stated as such.
- Pricing is left out: flayel.com is in competition mode (pricing hidden).
- Injecting into ChatGPT, Claude and Gemini needs a signed-in account there (ChatGPT also blocks automated browsers), so the inject footage is on Perplexity, which the bird supports.
