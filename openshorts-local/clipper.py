"""openshorts, run natively, with Claude choosing the clips instead of Gemini.

Reuses openshorts' own pipeline (Desktop\\openshorts, unmodified): download, faster-whisper transcript,
scene-aware 9:16 reframing with YOLO/MediaPipe, word-snapped cuts, burned captions, hook overlays.
Only the "which moments" step changes: `prep` writes the transcript for Claude to read, Claude writes
clips.json (same fields Gemini returns), `render` makes the shorts.

  C:\\AI\\openshorts-env\\Scripts\\python.exe openshorts-local\\clipper.py prep  <video file | URL> [--name NAME]
  (Claude reads <job>\\for_claude.md and writes <job>\\clips.json)
  C:\\AI\\openshorts-env\\Scripts\\python.exe openshorts-local\\clipper.py render <job dir> [--format both|landscape|vertical] [--no-hook] [--no-captions]

Jobs live in openshorts-local\\jobs\\<name>\\ (gitignored). Output:
  out\\source\\<video>.mp4       the main video the clips were cut from (hard link)
  out\\landscape\\clip_N.mp4     clean cut of the original frame (16:9 / scope), the source's own subtitles kept, + hook
  out\\vertical\\clip_N.mp4      9:16 reframe (face tracking) + word-by-word captions + hook; out\\vertical\\clean\\ = no captions
  out\\captions.txt, out\\metadata.json
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

OPENSHORTS = Path(os.environ.get("OPENSHORTS_DIR", Path.home() / "Desktop" / "openshorts"))
FFMPEG_BIN = Path(os.environ.get("OPENSHORTS_FFMPEG", r"C:\AI\tools\ffmpeg\bin"))
JOBS = Path(__file__).resolve().parent / "jobs"

# Modern ffmpeg/ffprobe first on PATH (openshorts shells out to bare `ffmpeg`/`ffprobe`).
os.environ["PATH"] = str(FFMPEG_BIN) + os.pathsep + os.environ.get("PATH", "")
os.environ.setdefault("WHISPER_MODEL", "large-v3-turbo")
os.environ.setdefault("FFMPEG_ENCODER", "auto")  # NVENC on the RTX 5070, x264 fallback
os.environ.setdefault("CLIP_WORKERS", "2")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CLIP_FIELDS = ["start", "end", "source_window_id", "predicted_score", "video_description_for_tiktok",
               "video_description_for_instagram", "video_title_for_youtube_short", "viral_hook_text"]


def _openshorts():
    """Import openshorts' main module from its own folder (it loads YOLO and fonts by relative path)."""
    if shutil.which("ffprobe") is None:
        sys.exit(f"ffprobe not found in {FFMPEG_BIN}; run openshorts-local\\setup.ps1 first")
    sys.path.insert(0, str(OPENSHORTS))
    os.chdir(OPENSHORTS)
    import main as osm  # noqa: PLC0415
    return osm


def _duration(path: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def _fmt(t: float) -> str:
    return f"{int(t // 60):02d}:{t % 60:05.2f}"


def prep(src: str, name: str | None) -> Path:
    osm = _openshorts()
    slug = re.sub(r"[^A-Za-z0-9_-]+", "-", name or Path(src).stem if not src.startswith("http") else name or "job")
    job = JOBS / f"{time.strftime('%Y%m%d-%H%M')}_{slug.strip('-')[:40] or 'job'}"
    job.mkdir(parents=True, exist_ok=True)
    if src.startswith("http"):
        video, title = osm.download_youtube_video(src, str(job))
    else:
        video, title = str(Path(src).resolve()), Path(src).stem
    duration = _duration(video)
    print(f"Transcribing {video} ({duration:.0f} s) with {os.environ['WHISPER_MODEL']} ...")
    transcript = osm.transcribe_video(video)
    windows = osm.build_transcript_windows(transcript, duration)
    (job / "source.json").write_text(json.dumps({"video": video, "title": title, "duration": duration,
                                                  "source": src}, indent=2, ensure_ascii=False), encoding="utf-8")
    (job / "transcript.json").write_text(json.dumps(transcript, ensure_ascii=False), encoding="utf-8")
    (job / "windows.json").write_text(json.dumps(windows, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = [f"# {title}", f"Duration {duration:.0f} s · language {transcript.get('language')} · {len(windows)} windows", "",
             "Pick clips per openshorts' rules (gemini_worker.py SCORE/DETAIL prompts): 15-60 s, the 2-second test,",
             "stands alone, start slightly before the hook, end after the payoff, no duplicates. Write clips.json:",
             '{"shorts": [{"start": s, "end": s, "source_window_id": "w3", "predicted_score": 0-100,',
             ' "video_description_for_tiktok": "...", "video_description_for_instagram": "...",',
             ' "video_title_for_youtube_short": "...", "viral_hook_text": "max 10 words"}]}', ""]
    for w in windows:
        lines.append(f"## {w['id']}  [{_fmt(w['start'])} - {_fmt(w['end'])}]  ({w['start']:.1f}-{w['end']:.1f} s)")
        lines.append(w["text"].strip())
        lines.append("")
    (job / "for_claude.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"JOB {job}")
    return job


def render(job: Path, fmt: str, hook: bool, captions: bool) -> None:
    osm = _openshorts()
    src = json.loads((job / "source.json").read_text(encoding="utf-8"))
    transcript = json.loads((job / "transcript.json").read_text(encoding="utf-8"))
    clips = json.loads((job / "clips.json").read_text(encoding="utf-8"))
    shorts = clips["shorts"] if isinstance(clips, dict) else clips
    words = [{"w": w["word"], "s": w["start"], "e": w["end"]}
             for seg in transcript.get("segments", []) for w in seg.get("words", [])]
    for s in shorts:
        missing = [k for k in CLIP_FIELDS if k not in s]
        if missing:
            sys.exit(f"clip {s} is missing {missing}")
        if not 5 <= s["end"] - s["start"] <= 180:
            sys.exit(f"clip {s['start']}-{s['end']} has an odd length")
        s["start"], s["end"] = osm.snap_clip_to_words(s["start"], s["end"], words, src["duration"])
    out = job / "out"
    out.mkdir(exist_ok=True)
    (out / "metadata.json").write_text(json.dumps({"shorts": shorts, "transcript": transcript, "picked_by": "claude"},
                                                  indent=1, ensure_ascii=False), encoding="utf-8")
    video = src["video"]
    # The source the clips came from sits next to them (hard link: no extra disk on the same drive).
    srcdir = out / "source"
    srcdir.mkdir(exist_ok=True)
    src_copy = srcdir / Path(video).name
    if not src_copy.exists():
        try:
            os.link(video, src_copy)
        except OSError:
            shutil.copy2(video, src_copy)
    formats = ["landscape", "vertical"] if fmt == "both" else [fmt]
    jobs = [(f, i, c) for f in formats for i, c in enumerate(shorts)]
    # What this render is making (the studio viewer reads it to count progress per format).
    old = json.loads((out / "plan.json").read_text(encoding="utf-8")).get("formats", []) if (out / "plan.json").exists() else []
    (out / "plan.json").write_text(json.dumps({"formats": sorted(set(old) | set(formats)), "clips": len(shorts),
                                               "started": time.strftime("%Y-%m-%dT%H:%M:%S")}), encoding="utf-8")

    def one(form: str, i: int, clip: dict) -> str:
        d = out / form
        d.mkdir(exist_ok=True)
        tmp, final = d / f"temp_clip_{i + 1}.mp4", d / f"clip_{i + 1}.mp4"
        if form == "landscape":
            # A clean cut of the original frame (16:9 / scope, its own subtitles kept): no reframing, full quality.
            subprocess.run(["ffmpeg", "-y", "-ss", str(clip["start"]), "-to", str(clip["end"]), "-i", video,
                            *osm.video_encode_args(osm.QUALITY), *osm.audio_encode_args(), str(final)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)
            return _finish(osm, form, d, final, i, clip, hook, False, transcript)
        subprocess.run(["ffmpeg", "-y", "-ss", str(clip["start"]), "-to", str(clip["end"]), "-i", video,
                        *osm.video_encode_args(osm.QUALITY_FAST), *osm.audio_encode_args(), str(tmp)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=True)
        try:
            if not osm.render_clip(str(tmp), str(final), "vertical" if form == "vertical" else form):
                return f"{form} clip {i + 1}: render failed"
        finally:
            tmp.unlink(missing_ok=True)
        return _finish(osm, form, d, final, i, clip, hook, captions, transcript)

    workers = max(1, int(os.environ.get("CLIP_WORKERS", "2")))
    with ThreadPoolExecutor(max_workers=min(workers, len(jobs))) as pool:
        futs = [pool.submit(one, f, i, c) for f, i, c in jobs]
        for f in as_completed(futs):
            try:
                print(f.result())
            except Exception as e:  # noqa: BLE001
                print(f"FAILED: {type(e).__name__}: {e}")
    posts = [f"## clip_{i + 1}.mp4  [{_fmt(c['start'])}-{_fmt(c['end'])}]\nHook: {c['viral_hook_text']}\n"
             f"YouTube: {c['video_title_for_youtube_short']}\nTikTok: {c['video_description_for_tiktok']}\n"
             f"Instagram: {c['video_description_for_instagram']}\n" for i, c in enumerate(shorts)]
    (out / "captions.txt").write_text("\n".join(posts), encoding="utf-8")
    print(f"OUT {out}  (source/ + {' + '.join(f + '/' for f in formats)})")


def _finish(osm, form: str, d: Path, final: Path, i: int, clip: dict, hook: bool, captions: bool, transcript) -> str:
    """Captions (vertical only by default) and the hook overlay on a rendered clip."""
    if captions:
        # openshorts writes the captioned copy next to the clip (subtitled_<ts>_clip_N.mp4) and keeps the
        # clean one for re-styling; here the captioned copy becomes the deliverable, the clean one is kept.
        captioned = osm.auto_caption_clip(str(final), transcript, clip["start"], clip["end"])
        if captioned and Path(captioned).exists():
            clean = d / "clean"
            clean.mkdir(exist_ok=True)
            os.replace(final, clean / final.name)
            os.replace(captioned, final)
        for ass in d.glob("autosubs_*.ass"):
            ass.unlink(missing_ok=True)
    if hook and clip.get("viral_hook_text"):
        import hooks  # noqa: PLC0415  (openshorts/hooks.py)
        hooked = d / f"clip_{i + 1}_hook.mp4"
        hooks.add_hook_to_video(str(final), clip["viral_hook_text"], str(hooked), position="top", duration=3.0,
                                font_scale=0.55 if form == "landscape" else 1.0)  # hook sized for 9:16 by default
        if hooked.exists():
            os.replace(hooked, final)
    return (f"{form} clip {i + 1}: {final}  [{_fmt(clip['start'])}-{_fmt(clip['end'])}] "
            f"{clip['video_title_for_youtube_short']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prep")
    p.add_argument("src")
    p.add_argument("--name")
    r = sub.add_parser("render")
    r.add_argument("job")
    r.add_argument("--format", default="both", choices=["both", "landscape", "vertical", "square", "auto"],
                   help="landscape = clean cut of the original frame; vertical = 9:16 reframe; both = both folders")
    r.add_argument("--no-hook", action="store_true")
    r.add_argument("--no-captions", action="store_true")
    a = ap.parse_args()
    if a.cmd == "prep":
        prep(a.src, a.name)
    else:
        render(Path(a.job).resolve(), a.format, not a.no_hook, not a.no_captions)
