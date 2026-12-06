# TIME HI PAISA HAI: QC log (frame-sheet review of every cut before it is shown)

STATUS 2026-12-01 17:34: all 10 episodes re-cut on MPT2 (cu130) after 4 fix passes (see CLAUDE.md "2026-12-01
review"). Every redone shot was frame-reviewed; e05 s005 is trimmed to its clean first 1.7 s (TRIM in common.py).
Speech (unprimed Whisper, MPT2/engine/speechqc.py): 0.93-0.99 per episode (e07 0.88 -> 0.97).

STATUS 2026-12-01 00:45: PAUSED by the user (see PAUSED.txt; GPU reserved for MPT2). e01-e06 cut, e07 has 9 clips.
To resume: `run.py make e07 e08 e09 e10`, then the fix pass below (18 shots in e01-e06), then re-QC.

Fix pass runs after `run.py make all` (the GPU is busy until then): `build.py intime.eNN reclip <ids>` then
`run.py make eNN` (skips done stages, re-checks, re-cuts).

## e01 v2 (cut 20:12, 61.7 s)
- OK: lane + palace crowd balances, Vicky's UNLOCKED burst, +/-500 SAAL, Mohan STILL LOCKED shake, stopwatch, dips,
  end card, all Whisper/motion gates passed.
- RECLIP s003: Seth + Vicky lunge at the lens mid-shot; Vicky's square watch turns sideways into a human profile.
- RECLIP s006: Vicky grows black human hair above his watch.
- RECLIP s008: Mohan shows black hair behind his watch when he turns.
- Prompt fix for all later clips: KEEP_LINE now describes the back of the watch heads (smooth metal all round).

## e02 (cut 21:05, 63.8 s; clips encoded before the KEEP_LINE fix)
- OK: recap, door pounding, Tina at the window, Maa's stand, RUK JA freeze (ice clock + flash), Mohan's scream
  (Whisper scores 0 on a bare scream; the audio has it: peak 0.94 at 1.5-2.5 s), end card "PART 3".
- Words: 10/11 lines 0.71-1.0.
- RECLIP s003: Maa turns and her watch becomes a human face with black hair.
- RECLIP s009: inspector and Maa swap places mid-shot.

## e03 (cut 21:54, 53.9 s; first episode with the new KEEP_LINE - no hair seen)
- OK: bus fare -2 GHANTE, Tina's close, Mohan, Vicky/Mohan deal two-shot, Seth's phone call, end card "PART 4".
- Words: 10/10 lines 0.6-1.0.
- RECLIP s001: Tina's and Mohan's heads spin and merge (Mohan's dial inside Tina's pink frame).
- RECLIP s005 s007 s008: a second gold-watch "Vicky" walks in beside him (extra person).

## e04 (cut 22:42, 60.9 s)
- OK: Ghadi Ghar wide, new green-bronze Ret Baba (999Y clock), Mohan's closes, Tina's red 00:58 countdown, end card.
- Words: 11/11 lines 0.9-1.0.
- RECLIP s001: Tina's head swings into the lens.
- RECLIP s003 s010: big grey watch-headed strangers appear beside Tina.
- RECLIP s005: a second Ret Baba walks in.
- Pattern: background watch-head crowds get pulled forward as extra characters (most common fault now).

## e05 (cut 23:20, 47.5 s)
- OK: -44/+44 MINUTE transfer, UNLOCKED! +ANANT burst, gold ∞ on Mohan, Ret Baba, Tina's red countdown to
  00:00:00 as she sinks into Mohan's arms, end card "PART 6". Words 9/9 0.89-1.0 (s008 auto-reclipped).
- RECLIP s005 (key shot): Tina's pink head turns into a pocket watch mid-winding.
- RECLIP s001: Mohan walks into the lens.
- RECLIP s004: Tina's face changes mid-shot.

## e06 (cut 00:07, 55.5 s)
- OK: Mohan's ∞, -100/+100 SAAL revives Tina, Ret Baba, Vicky + inspector, Tina frozen ice-blue with RUK JA!,
  Mohan's "Tina ko chhod do!!", end card "PART 7".
- RECLIP s003: Tina's "Sau saal?! Mohan... tu pagal hai?" is garbled (Whisper 0.23 after one auto reclip).
- RECLIP s008: an extra gold-watch person at the frame edge beside Vicky.
