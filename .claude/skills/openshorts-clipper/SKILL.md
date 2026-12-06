---
name: openshorts-clipper
description: Cut long videos (YouTube URL or local file: podcasts, vlogs, our own 16:9 episodes) into viral 9:16 shorts with the user's openshorts checkout, run natively (no Docker) with Claude choosing the clips instead of Gemini. Use when the user says openshorts, "clip this", "make shorts/reels from this video/podcast/URL", "cut highlights", or wants reels from a selfcast/realdrama long video.
---

# openshorts clipper (Claude instead of Gemini, no Docker)

The user's openshorts repo (`Desktop\openshorts`, mutonby/openshorts) stays **unmodified**. Our wrapper
`openshorts-local/clipper.py` imports its pipeline: yt-dlp download, faster-whisper word-timed transcript, transcript
windows, scene-aware 9:16 reframing (YOLO + MediaPipe face tracking), word-snapped cuts, burned captions, hook overlay.
Only "which moments are viral" moves from Gemini to you.

Setup (once, already started 2026-11-25): `openshorts-local\setup.ps1` -> `C:\AI\openshorts-env` (Python 3.12,
CUDA 12.8 torch for the RTX 5070) + `C:\AI\tools\ffmpeg` (modern ffmpeg/ffprobe; the PATH one is a 2013 build).

## Workflow
1. `C:\AI\openshorts-env\Scripts\python.exe openshorts-local\clipper.py prep "<URL or file>" --name <slug>`
   -> prints `JOB <dir>` with `for_claude.md` (windows with timestamps), `transcript.json`, `windows.json`, `source.json`.
2. Read `for_claude.md` fully. Choose clips with openshorts' own rules (`Desktop\openshorts\gemini_worker.py`
   SCORE_PROMPT_TEMPLATE + DETAIL_PROMPT_TEMPLATE):
   - 15-60 s; the **2-second test** (opens on its strongest moment for a cold viewer); **stands alone**
     (no opening pronoun/"so anyway"/answer to an earlier question: move the start earlier, never cut the payoff);
     start slightly before the hook, end just after the payoff; never mid-word; no two clips landing the same point.
   - Count: about `max(3, min(10, duration/90 + 2))` candidates, publishable ones only.
   - Copy in the transcript's language: `viral_hook_text` <= 10 words (open question / hot take / number shock /
     story loop / POV), TikTok + Instagram descriptions (1-2 teasing sentences + 3-5 relevant hashtags),
     YouTube title <= 100 chars, honest `predicted_score`.
3. Write `<job>\clips.json` = `{"shorts": [{start, end, source_window_id, predicted_score, video_description_for_tiktok,
   video_description_for_instagram, video_title_for_youtube_short, viral_hook_text}]}` (absolute seconds).
   Show the user the list (time range, hook, why) before rendering long jobs.
4. `C:\AI\openshorts-env\Scripts\python.exe openshorts-local\clipper.py render <job> [--format both|landscape|vertical] [--no-hook] [--no-captions]`
   -> `<job>\out\source\` (the main video the clips came from), `out\landscape\clip_N.mp4` (clean cut of the original
   16:9 frame, its own subtitles kept, small hook), `out\vertical\clip_N.mp4` (9:16 face-tracked + word captions + hook;
   `vertical\clean\` without captions), `captions.txt`, `metadata.json`, `plan.json`. Default `both`.
   Landscape source with burned subtitles -> landscape is perfect; for vertical, clip a subtitle-free master
   (`realdrama ... cut --clean`). Track it in the studio viewer: `studio\run.py new --kind clips ... --clipjob <job>`.
5. Check a frame from each clip (crop on the speaker? captions readable?) before handing over. For posting, follow
   the studio's loop rule (`daily-posts/seamless.py`) and put copies in `daily-posts/<date>/`.

## Notes
- Tested 2026-11-25 on 3 min of POWER LEVEL: 4 ep02: prep (large-v3-turbo) + 3 clips rendered at 1080x1920 with face-tracked
  crops, word-by-word captions and the hook pill. Output: `clip_N.mp4` = captioned + hook; `out\clean\` = uncaptioned originals.
- Sources that already have burned-in subtitles (our realdrama cuts) get double text and their bottom line cropped:
  render with `--no-captions`, or clip from the subtitle-free render.
- The env pins `av<16` (faster-whisper 1.2.1 breaks on PyAV 16+).
- Defaults: `WHISPER_MODEL=large-v3-turbo` (cached), `FFMPEG_ENCODER=auto` (NVENC), `CLIP_WORKERS=2`. YOLO downloads
  `yolov8n.pt` into the openshorts folder on first run.
- Gemini-only extras we skip: AI effects (editor.py), thumbnails (thumbnail.py), layout picker (off by default),
  silent-video vision clipping. Do them by hand or with our own tools when needed.
- The openshorts dashboard/app.py path still expects a Gemini key; use this CLI path instead.
- openshorts also ships an MCP server (`mcp_server.py`: process_video, get_job_status, list_clips, add_subtitles,
  publish_clip) for when its backend runs; not needed for this flow.
