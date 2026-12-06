"""Writes the Shaktiman video project brain as 7 log_session payloads (Flayel buckets are not writable over MCP yet,
parked A1). Run, then: .venv\\Scripts\\python.exe brain\\sync.py brain\\flayel-sync\\2026-12-01 [--dry]"""
import json
import os

PID = "92528895-5f76-4c47-9366-e72de064cd51"   # Flayel project "Shaktiman video" (created by the founder)
HERE = os.path.dirname(os.path.abspath(__file__))

S = [
 ("01_shaktimaan_vision", dict(
  summary=("[BRAIN 1/7 · VISION & DELIVERABLE] Shaktiman video = a 1-minute photoreal 9:16 fan fight, SHAKTIMAAN vs KILVISH, "
           "in a destroyed New York-style avenue (the founder asked for an Avengers-1 battle feel). Founder's brief 2026-12-01: "
           "start from the founder's two reference photos, realdrama live-action look, real physics, nicer animation "
           "throughout, a hook and a dramatic script, the MPT2 fast pipeline, QC done right, loop until finished. "
           "Delivered the same day: MPT2/out/shaktimaan/shaktimaan-vs-kilvish.mp4 (61.5 s, 1080x1920, 24 fps, 17 LTX-2.5 "
           "shots). The video model generated the Hindi dialogue, lip-sync and impact sound; Hinglish subtitles burned in, "
           "synthesized score ducked under speech, end card 'PART 2 CHAHIYE? COMMENT KARO'. Beats: hook (hero crushed into "
           "a taxi roof, title slam, Kilvish off-screen: 'Aaj Shaktimaan ka ant hoga!') -> 'Andhera kaayam rahe!' -> "
           "'Kilvish... yeh shehar tera nahi hai' -> darkness floods the street -> the signature spin -> flight -> clash, "
           "Kilvish thrown -> Kilvish's blast, hero down -> sneer close-up 'Tera prakash...' -> the chest emblem ignites "
           "'Andhera kitna bhi gehra ho... ek kiran kaafi hai' -> golden beam -> double-palm strike, Kilvish at a crashed "
           "bus -> 'Main laut ke aaunga, Shaktimaan... andhera kaayam rahe!' -> 'Jab tak main hoon... ujaala kaayam "
           "rahega.' Founder's reaction: not given yet."),
  decisions=[
   "Costumes follow the founder's reference photos; faces are ORIGINAL, never the actors' (no deepfakes of real people): Shaktimaan has a short trimmed beard, Kilvish a gaunt narrow face. Same rule as DEXTER: WHAT IF.",
   "Character names are kept (fan fight) but never written inside image/video prompts: tags 'the maroon-and-gold hero' / 'the dark sorcerer' (names get painted on signs or pull the actor's face).",
   "Format: native vertical 704x1280 LTX clips, 1080x1920 cut, about 60 s, Hindi dialogue, Hinglish subtitles.",
  ],
  next_action="Show the founder the 61.5 s cut and get a verdict; if approved, make the seamless-loop post copy (daily-posts/seamless.py) and decide on Part 2.")),
 ("02_shaktimaan_architecture", dict(
  summary=("[BRAIN 2/7 · ARCHITECTURE / RETRACE PATH] Code: MPT2/shows/shaktimaan/film.py is the bible + stage runner (LOOK, "
           "PLACE, CAST, CAST_UP for close-ups, VOICE, PHYSICS rules, 17 SHOTS = still text, act text, lines, seconds, fx, "
           "sfx); cutfilm.py is the edit (TRIM, MIRROR, hook title, subtitles, score, sfx, end card, master audio chain). "
           "Engine reused: MPT2/engine/ltx.py (LTX-2.5 split into stage 1 preview + stage 2 final, content-addressed keys), "
           "comfyctl.py (headless ComfyUI under C:\\AI\\mpt2-env, torch cu130 = fused NVFP4, 2.4x faster), "
           "realdrama/engine/comfy.py (Z-Image-Turbo stills, Qwen-Image-Edit-2511), realdrama/engine/audio.py (score "
           "cues tension/epic/hero + hit/whoosh sfx), MPT2/engine/cut.py helpers, voxstyle look.py fonts. Raw files on "
           "the NVMe: C:\\AI\\mpt2-raw\\shaktimaan (cast/, refs/, stills/, preview/, final/, contact sheets, state.json = "
           "picks, redo salts, stage-1 keys, Whisper scores and speech spans). Trace: MPT2/runs/shaktimaan/trace.jsonl. "
           "Founder's reference photos: MPT2/shows/shaktimaan/refs/. Re-run order (repo .venv python, film.py <cmd>): "
           "cast 4 -> pick cast_SHAKTI=d cast_KILVISH=c -> costume -> stills [ids] [cand=xy] -> pick sNN=x -> fix sNN "
           "\"instruction\" -> previews -> check -> sheet preview -> redo sNN + previews sNN -> finals -> cut. Every stage "
           "skips finished work; same prompt + seed + still = the same take."),
  decisions=[
   "Final picks: s01=f s02=a s03=d s04=a s05=b s06=a s07=a s08=c s09=c s10=c s11=d s12=e (Qwen fix of c) s13=e s14=b s15=e s16=c s17=b; the face pass is switched off for every shot (state.json 'unface').",
   "Redo salt 1 (new motion seed + re-worded act) on s06 s08 s10 s12 s14 s16; every other shot is its first take.",
   "Editing a shot's still or act text changes its cache key = a new take; re-render it with redo + previews + finals for that shot only.",
  ],
  next_action="To change one shot: film.py redo sNN; film.py previews sNN; film.py check sNN; film.py finals sNN; film.py cut (cut ~2 min).")),
 ("03_shaktimaan_progress", dict(
  summary=("[BRAIN 3/7 · PROGRESS, IN ORDER] 1) Cast design: 4 Z-Image candidates per character (1056x1920, ~22 s each). "
           "Kilvish v1 'chalk-white face paint + black smudged eyes' looked like a famous comic-film avenger -> v2 ash-grey "
           "stage make-up, thick arched painted brows, red-rimmed eyes, maroon lips (matches the founder's photo). "
           "2) Costume pass: the Shaktimaan photo cropped neck-down (no face) as the Qwen-Edit reference -> wide plain gold "
           "belt; SHAKTI_costume_0 became the hero reference. 3) 34 shot stills: Z-Image drew posed full-body figures for "
           "most shots -> still prompt v2 (framing + moment first) for 10 shots; a third round re-staged s01/s13/s15 as the "
           "aftermath of an impact; s12's fire jet was edited into a golden light beam. 4) Qwen face pass: shaved the "
           "hero's beard in 6/8 shots, gave Kilvish glowing red eyes, embroidered his robe -> dropped. 5) 17 stage-1 "
           "previews (~17 s each); Whisper large-v3-turbo (Hindi) scored all 8 dialogue shots 0.88-1.00 on the first take. "
           "6) Preview review (4 frames per clip): 6 takes redone with re-worded acts. 7) 17 finals (~40 s each). 8) Cut "
           "62.0 s -> QC -> 3 clips mirrored, end card fixed, trims -> 61.5 s final. About 1.5 h wall clock, ~35 min of "
           "GPU on the RTX 5070."),
  decisions=[
   "A run of this size (17 shots, ~60 s) costs ~1.5 h wall clock on MPT2 cu130; most of it is still review and QC, not GPU.",
  ],
  next_action="Founder verdict on v1, then Part 2 or polish.")),
 ("04_shaktimaan_rules", dict(
  summary=("[BRAIN 4/7 · PROMPT + FIGHT RULES that worked on this project] Photoreal superhero fights on Z-Image -> LTX-2.5 "
           "work when each clip is one physical beat and the edit sells the impact. The rules below were each learned from a "
           "failed take in this run (see BRAIN 3/7) and are the template for any next fight or crossover short."),
  decisions=[
   "Z-Image still prompts: framing + moment FIRST, then the cast text, the place and the look LAST; close-ups use the upper-body cast text, or the model pulls back to a posed full-body figure.",
   "Stage an impact as its aftermath (lying in a crushed taxi roof, crumpled at a dented bus); LTX then animates settling glass, dust and a slow roll with believable weight.",
   "One motion per LTX clip, 3-5 s, cut on the impact; shake, flash and the hit sound go in the edit.",
   "Never write 'black smoke' near a face that must stay readable: LTX engulfs it. Write 'his face stays clear'.",
   "Flight needs 'body horizontal and both boots off the ground'; 'rockets forward' came out as a run.",
   "Clean two-shot hit: 'X is launched backwards out of the frame to the right' + 'the hero stays standing firmly on both feet'.",
   "Hindi voices: '<voice>, speaking Hindi in a strong Indian accent' + Devanagari lines in the prompt (Whisper 0.88-1.00).",
   "Fix a screen-direction map before writing acts (hero LEFT, villain RIGHT); mirror any clip that breaks it.",
  ],
  next_action="Reuse these rules for Part 2 or any new fight short.")),
 ("05_shaktimaan_qc", dict(
  summary=("[BRAIN 5/7 · QC (video-qc skill) AND RESULTS] Measured with .claude/skills/video-qc/scripts/vqc.py --cuts-ok, "
           "looked at a 1-frame-per-second scan + zoom strips (6 consecutive frames) on the close-ups and the beam, listened "
           "with Whisper on the final mix. Found and fixed: audio clipping at +1.7 dBFS (MPT2 cut.encode chain on synthesized "
           "sub hits) -> own master chain, peak now -2.9 dBFS; end-card line ran off both edges -> two lines; screen "
           "direction flipped (Kilvish's blast fired away from the hero, the beam and its hit the wrong way) -> s08/s12/s13 "
           "mirrored; s08 recoil turned into a crouch -> trimmed. Read as intended, not defects: WOBBLE flags = the post "
           "impact shake; the shake also hides real cuts from the detector (map vqc shots to the planned boundaries); "
           "BLUR-DRIFT on s05 (spin vortex) and s06 (fly-past). Clean: no decode pulse (0.97-1.14), zoom strips steady, "
           "faces hold, all 8 lines heard in the final mix. Known residue: Kilvish's make-up reads whiter in the wides than "
           "in his grey close-up (s10); the spin is a deliberate motion-blur vortex. 4 lessons appended to "
           ".claude/skills/video-qc/references/lessons.md (2026-12-01)."),
  decisions=[
   "Before reading vqc flags on an edited film, map its detected shots to the planned shot boundaries: post shake shifts the detected cuts by ~0.6 s.",
   "Always check screen direction on a 1-fps scan of a fight; no metric sees it.",
  ],
  next_action="If the founder flags anything, add it to lessons.md as 'caught by: founder' and redo that shot.")),
 ("06_shaktimaan_memory", dict(
  summary=("[BRAIN 6/7 · MEMORY PROCESS: where this project's knowledge lives] 1) Flayel 'Shaktiman video' (this project) "
           "= the shared record; the payload files are brain/flayel-sync/2026-12-01/*.json (generated by "
           "make_shaktimaan.py), sent with brain/sync.py, Flayel's answers in sent.log. 2) Local Claude memory "
           "(cache): ~/.claude/projects/c--Users-nitis-Desktop-MoneyPrinterTurbo/memory/shaktimaan-fight.md + its line in "
           "MEMORY.md, linked to mpt2-engine, realdrama-pipeline, dexter-whatif, video-qc-living-memory. 3) Repo docs: the "
           "'SHAKTIMAAN vs KILVISH' section of MPT2/CLAUDE.md (auto-loaded in any MPT2 session) and film.py's docstring. "
           "4) QC memory: video-qc lessons.md. 5) Machine state: C:\\AI\\mpt2-raw\\shaktimaan\\state.json + "
           "MPT2/runs/shaktimaan/trace.jsonl. 6) The code comments hold each decision's why. Load order for a future "
           "session: get_project_context(Shaktiman video) -> MPT2/CLAUDE.md -> film.py -> state.json -> lessons.md. The "
           "Flayel vision/architecture/decision buckets are not writable over MCP yet (parked A1), so the brain is in "
           "these BRAIN n/7 sessions."),
  decisions=[
   "Every later session on this video writes back the same way: a payload in brain/flayel-sync/<date>/, sync.py, then the MPT2/CLAUDE.md section and the local memory file.",
  ],
  next_action="When Flayel ships update_context/remember (A1), move BRAIN 1-7 into the vision, architecture, decisions and progress buckets.")),
 ("07_shaktimaan_next", dict(
  summary=("[BRAIN 7/7 · NEXT] Status: v1 delivered 2026-12-01, waiting for the founder's verdict. Options, in order: "
           "(a) apply the founder's notes to single shots (cheap: ~1 min GPU per shot + 2 min cut); (b) seamless-loop "
           "posting copy (daily-posts/seamless.py) for Shorts/Reels; (c) Part 2, which the end card teases (Kilvish "
           "returns), with the same bible and rules; (d) a 16:9 version, re-shot at 1280x704 from re-framed stills; "
           "(e) a steadier Kilvish face across shots (keep his close-up grey look, or a small character LoRA). The "
           "founder's standing bar applies: no jitter, blur or invented cuts, real physics, judged as a viewer first."),
  blockers=["Flayel MCP cannot write the vision/architecture/decision buckets yet (parked A1), so the project brain lives in these session logs."],
  next_action="Ask the founder: approve v1, list shot changes, or start Part 2.")),
]

for name, args in S:
    args = dict(project_id=PID, **args)
    assert len(args["summary"]) <= 2000, (name, len(args["summary"]))
    assert len(args.get("next_action", "")) <= 400 and len(args.get("decisions", [])) <= 8, name
    json.dump({"tool": "log_session", "args": args}, open(os.path.join(HERE, name + ".json"), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    print(name, len(args["summary"]), "chars")
