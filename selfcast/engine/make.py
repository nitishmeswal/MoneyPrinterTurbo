"""selfcast video maker: a brief -> a reel / vlog starring the AI you, in your voice, on your background.

Run with C:\\AI\\selfcast-env (it drives ComfyUI on C:\\AI over HTTP, like realdrama).
  python make.py <brief> voice     # each beat's line: recorded take or cloned voice (+ Whisper check)
  python make.py <brief> frames    # first frame per beat: you placed into the background (Qwen-Image-Edit-2511) + identity check
  python make.py <brief> clips     # LTX-2.5 image + your voice -> lip-synced clip per beat + identity check
  python make.py <brief> cut       # captions, optional music, 9:16 or 16:9 master -> selfcast/out/<name>.mp4
  python make.py <brief> all       # everything above, skipping what is done
  python make.py <brief> redo b03 [frames|clips|voice]   # throw away one beat's stage and remake it
  python make.py <brief> status
A brief is selfcast/videos/<name>.json:
{
  "title": "5am week", "format": "9:16", "lang": "hinglish",
  "background": "selfcast/backgrounds/my-room.jpg",          # default for every beat; a beat can override it
  "look": {"lighting": "window_day", "outfit": "black tee"},  # picks matching hero refs (falls back to the closest)
  "beats": [
    {"line": "Toh dosto, seedhi baat.", "check": "तो दोस्तों, सीधी बात।", "shot": "selfie", "act": "leans in, half smile"},
    {"line": "...", "shot": "tripod", "framing": "waist", "act": "counts on his fingers", "voice": "recorded:path.wav"}
  ]
}
shot: selfie (arm's length phone, face big) | tripod (phone on a stand, waist-up) | wide (full body in the room)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SELFCAST = HERE.parent
ROOT = SELFCAST.parent
sys.path.insert(0, str(HERE))
import sc_comfy  # noqa: E402
rc = sc_comfy.rc

RAW = Path(r"C:\AI\selfcast-raw")          # renders stay on the NVMe, out of git
# Lip-sync: LTX-2.5 ignores a frozen voice for the lips (SyncNet 0.5-0.7), so LatentSync 1.5 redraws the mouth.
# Stand-in test 2026-11-25: 20 steps/cfg 1.5 -> 4.74, 30/2.0 -> 5.76, 40/2.5 -> 6.33 (LTX's own voice: 6.97).
LS_PY = r"C:\AI\latentsync-env\Scripts\python.exe"
LS_STEPS, LS_CFG = 40, 2.5
SYNC_OK, SYNC_TAKES = 5.5, 2
OUT = SELFCAST / "out"
SIZES = {"9:16": (704, 1280), "16:9": (1280, 704)}   # LTX 12 GB budget: <= 1280*704 px for ~7 s
FINAL = {"9:16": (1080, 1920), "16:9": (1920, 1080)}
FRAMING = {"selfie": "face", "closeup": "face", "tripod": "waist", "wide": "full"}
# The calibration's "waist" shots came out full-length (phone far away), and Qwen-Edit copies the reference's framing:
# first-test b02 (ref waist_front) was knee-up twice and drifted in motion (identity 0.26-0.42). Big-face refs first.
REF_STEPS = {"face": ["face_front", "expr_smile_closed", "expr_talk"], "waist": ["face_front", "waist_selfie", "waist_front"],
             "full": ["full_front", "waist_front", "face_front"]}


# ------------------------------------------------------------------ brief + state
class Video:
    def __init__(self, brief):
        p = Path(brief)
        if not p.exists():
            p = SELFCAST / "videos" / f"{brief}.json"
        self.path = p
        self.b = json.loads(p.read_text(encoding="utf-8"))
        self.name = p.stem
        self.dir = RAW / self.name
        self.dir.mkdir(parents=True, exist_ok=True)
        self.fmt = self.b.get("format", "9:16")
        self.lang = self.b.get("lang", "en")
        self.beats = []
        for i, bt in enumerate(self.b["beats"], 1):
            bt = dict(bt)
            bt["id"] = f"b{i:02d}"
            bt.setdefault("shot", "tripod")
            bt.setdefault("framing", FRAMING.get(bt["shot"], "waist"))
            bt.setdefault("background", self.b.get("background"))
            self.beats.append(bt)
        self.state_p = self.dir / "state.json"
        self.state = json.loads(self.state_p.read_text(encoding="utf-8")) if self.state_p.exists() else {}

    def st(self, bid):
        return self.state.setdefault(bid, {})

    def save(self):
        self.state_p.write_text(json.dumps(self.state, indent=1, ensure_ascii=False), encoding="utf-8")

    def f(self, kind, bid, ext):
        d = self.dir / kind
        d.mkdir(exist_ok=True)
        return d / f"{bid}.{ext}"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ------------------------------------------------------------------ hero references
def hero_refs(v, framing, n=2):
    """Best identity crops + full stills for this framing, preferring the brief's lighting and outfit."""
    import identity
    pk = json.loads((identity.IDDIR / "pack.json").read_text(encoding="utf-8"))
    look = v.b.get("look", {})
    order = REF_STEPS[framing]

    def rank(r):
        step_rank = order.index(r["step"]) if r["step"] in order else 9
        return ((r["lighting"] != look.get("lighting")) + (r["outfit"] != look.get("outfit")), step_rank, -(r["score"] or 0))
    refs = sorted(pk["refs"], key=rank)
    if not refs:
        sys.exit("identity pack is empty: python identity.py pack")
    return refs[:n]


# ------------------------------------------------------------------ stages
def stage_voice(v):
    import voice
    for bt in v.beats:
        s, out = v.st(bt["id"]), v.f("voice", bt["id"], "wav")
        if s.get("voice") and out.exists():
            continue
        src = bt.get("voice", "clone")
        if src.startswith("recorded:"):
            y = voice.normalize(voice.trim(voice.load_mono(ROOT / src.split(":", 1)[1])))
            voice.save(y, out)
            heard = " ".join(w[2] for w in voice.words(out, voice.LANG_OF.get(v.lang, v.lang)))
            s["voice"] = {"wav": str(out), "source": "recorded", "match": round(voice.match(bt.get("check") or bt["line"], heard), 3)}
        else:
            text = bt.get("check") if voice.LANG_OF.get(v.lang, v.lang) == "hi" and bt.get("check") else bt["line"]
            r = voice.say(text, v.lang, out, check_text=bt.get("check") or bt["line"])
            s["voice"] = {**r, "source": "clone"}
        s["voice"]["seconds"] = round(sc_comfy.wav_seconds(str(out)), 2)
        v.save()
        log(bt["id"], "voice", s["voice"]["source"], "match", s["voice"]["match"], f'{s["voice"]["seconds"]} s')
        if s["voice"]["seconds"] > 7.0:
            log(f"  {bt['id']}: {s['voice']['seconds']} s is over the 7 s clip budget; split this beat in the brief")
    release_voice_models()


def release_voice_models():
    """Chatterbox + Whisper live in this process on the GPU (~4-5 GB). Left loaded, LTX's stage 2 hit
    'aimdo memory compile error' (first-test b01, 2026-11-25). Drop them before ComfyUI renders."""
    import voice
    voice._M.clear()
    voice._W = None
    import gc
    gc.collect()
    try:
        import torch
        torch.cuda.empty_cache()
    except Exception:  # noqa: BLE001
        pass


def frame_prompt(bt, fmt):
    where = {"selfie": "holding a phone at arm's length to film himself, the phone itself out of frame, his face and shoulders big in frame",
             # never name a phone/stand/tripod/camera for the framing: first-test b02 got a phone on a tripod drawn
             # in front of him ("from a phone on a stand"); realdrama learnt the same with "tripod"
             "closeup": ("a chest-up close shot at eye level, seen from about one metre away: the bottom edge of the picture is "
                         "at the middle of his chest and his face is large in the upper half; nothing between him and the viewer"),
             "tripod": ("standing in the room facing the viewer, a medium shot cut at his waist: the bottom edge of the picture "
                        "is at his belt, his head and shoulders fill the upper half; nothing between him and the viewer"),
             "wide": "standing in the room, his whole body in frame from head to shoes"}[bt["shot"]]
    return (f"Image 1 is a room. Put the person from image 2 into this room, {where}. "
            f"{bt.get('act', 'He looks straight at the viewer with a relaxed, natural expression')}. "
            "Keep his face, hairline, skin tone, beard and clothes exactly as in image 2. Keep the room exactly as in image 1. "
            "Light on him matches the light in the room. Photorealistic candid photo, natural indoor light, real skin texture, "
            f"{'vertical 9:16' if fmt == '9:16' else 'horizontal 16:9'} composition.")


def stage_frames(v, seeds=3):
    import identity
    from PIL import Image
    w, h = SIZES[v.fmt]
    for bt in v.beats:
        s, out = v.st(bt["id"]), v.f("frames", bt["id"], "png")
        if s.get("frame") and out.exists():
            continue
        if not bt.get("background"):
            sys.exit(f"{bt['id']}: no background (set 'background' in the brief)")
        bg = ROOT / bt["background"]
        canvas = v.dir / "frames" / f"{bt['id']}_canvas.png"
        im = Image.open(bg).convert("RGB")                       # crop the background to the video's aspect first
        tw, th = (w, h)
        sc = max(tw / im.width, th / im.height)
        im = im.resize((int(im.width * sc) + 1, int(im.height * sc) + 1), Image.LANCZOS)
        x0, y0 = (im.width - tw) // 2, (im.height - th) // 2
        im.crop((x0, y0, x0 + tw, y0 + th)).save(canvas)
        ref = hero_refs(v, bt["framing"], 1)[0]
        best = None
        for k in range(seeds):
            cand = v.dir / "frames" / f"{bt['id']}_s{k}.png"
            rc.edit([str(canvas), ref["file"]], frame_prompt(bt, v.fmt), str(cand), seed=11 + k * 7, size=(w, h))
            sim = identity.score(cand)["sim"]
            log(bt["id"], "frame seed", k, "identity", sim)
            if best is None or sim > best[1]:
                best = (cand, sim)
            if sim >= identity.ID_OK + 0.1:
                break
        shutil.copyfile(best[0], out)
        s["frame"] = {"png": str(out), "identity": best[1], "ref": ref["step"], "ok": best[1] >= identity.ID_OK}
        v.save()
        if best[1] < identity.ID_OK:
            log(f"  {bt['id']}: best frame only {best[1]} similar to you; check {v.dir / 'frames'}")


def clip_prompt(bt):
    cam = {"selfie": "Handheld selfie video: he holds the phone himself, slight natural hand movement",
           "closeup": "A steady chest-up vlog video at eye level",           # no phone/stand/tripod words (they get drawn)
           "tripod": "A steady waist-up vlog video",
           "wide": "A steady wide vlog video"}[bt["shot"]]
    return (f"{cam}. The man talks to the viewer like a vlogger, {bt.get('act', 'relaxed and natural')}, "
            "his lips moving clearly and in time with every word, natural blinks and small head movements. "
            "He stays where he is, at the same distance from the lens, and the framing stays as in the first frame. "
            "He stays the same person the whole time: same face, hair and clothes from the first frame to the last, "
            "and he is the only person in the frame. Real room sound.")


def stage_clips(v):
    import identity
    release_voice_models()
    w, h = SIZES[v.fmt]
    for bt in v.beats:
        s, out = v.st(bt["id"]), v.f("clips", bt["id"], "mp4")
        if s.get("clip") and out.exists():
            continue
        if not s.get("frame") or not s.get("voice"):
            sys.exit(f"{bt['id']}: run frames and voice first")
        seed = s.get("clip_seed", 1)
        t0 = time.time()
        best = None
        for take in range(SYNC_TAKES):
            raw = v.f("clips", f"{bt['id']}_ltx{take}", "mp4")       # 1. LTX: motion + timing, voice frozen
            for attempt in range(2):
                try:
                    sc_comfy.ia2v_clip(s["frame"]["png"], s["voice"]["wav"], clip_prompt(bt), str(raw), seed=seed + take * 10, w=w, h=h)
                    break
                except RuntimeError as e:
                    if "memory" in str(e).lower() and attempt == 0:   # "out of memory" / "aimdo memory compile error"
                        log("  GPU memory error: restarting ComfyUI and retrying"); rc.restart(); continue
                    raise
            rc.free()                                                 # give LatentSync the card
            ls = v.f("clips", f"{bt['id']}_ls{take}", "mp4")          # 2. LatentSync: mouth to the exact voice
            subprocess.run([LS_PY, str(HERE / "lipsync.py"), str(raw), s["voice"]["wav"], str(ls),
                            "--steps", str(LS_STEPS), "--cfg", str(LS_CFG)], check=True, capture_output=True)
            cand = v.f("clips", f"{bt['id']}_t{take}", "mp4")         # 3. the original 48 kHz voice back on top
            sc_comfy.mux_voice(str(ls), s["voice"]["wav"], str(cand))
            sync = sync_score(cand)
            idsc = identity.score(cand)
            log(bt["id"], f"take {take}", "sync", sync.get("conf"), "identity min", idsc["min"])
            # a take must be in sync AND clearly you: first-test b02 synced (6.0) but drifted (median 0.42)
            rank = (sync.get("conf") or 0) + (0 if idsc["median"] >= identity.ID_OK and idsc["min"] >= identity.ID_FAIL else -10)
            if best is None or rank > best[3]:
                best = (cand, sync, idsc, rank)
            if rank >= SYNC_OK:
                break
        shutil.copyfile(best[0], out)
        s["clip"] = {"mp4": str(out), "seed": seed, "sync": best[1], "identity": best[2], "sec": round(time.time() - t0)}
        v.save()
        flags = []
        if (best[1].get("conf") or 0) < SYNC_OK:
            flags.append("lips weak")
        if best[2]["min"] < identity.ID_FAIL:
            flags.append("face drifts")
        log(bt["id"], "clip", f"{s['clip']['sec']} s", "sync", best[1].get("conf"), "identity min/median",
            best[2]["min"], best[2]["median"], ("  <- " + ", ".join(flags) + ": redo with a new seed") if flags else "")


def sync_score(mp4):
    """SyncNet confidence/offset (syncscore.py, own process so its chdir/PATH changes stay out of this one)."""
    r = subprocess.run([sys.executable, str(HERE / "syncscore.py"), str(mp4)], capture_output=True, text=True, errors="replace")
    import re
    m = re.search(r"SyncNet confidence ([\d.\-]+), offset (-?\d+)", r.stdout)
    return {"conf": float(m[1]), "offset": int(m[2])} if m else {"error": (r.stderr or r.stdout)[-300:]}


def stage_cut(v, music=None):
    """Concatenate the beats, burn reel-style captions from Whisper word timings, export the master."""
    import voice
    fw, fh = FINAL[v.fmt]
    clips = [Path(v.st(bt["id"])["clip"]["mp4"]) for bt in v.beats]
    lst = v.dir / "concat.txt"
    lst.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips), encoding="utf-8")
    joined = v.dir / "joined.mp4"
    ff = sc_comfy.ffmpeg()
    subprocess.run([ff, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-vf", f"scale={fw}:{fh}:flags=lanczos,fps=25", "-c:v", "libx264", "-crf", "16", "-preset", "medium",
                    "-c:a", "aac", "-b:a", "256k", str(joined)], check=True)
    # captions: 2-4 word chunks from each beat's own voice timing, offset by where the beat starts
    events, t = [], 0.0
    lang = voice.LANG_OF.get(v.lang, v.lang)
    for bt, c in zip(v.beats, clips):
        ws = voice.words(v.st(bt["id"])["voice"]["wav"], lang)
        # captions always show the brief's own words (Whisper misspells: "my A -Twin" for "my AI twin" in first-test);
        # Whisper only gives the timing
        ws = retime(ws, bt.get("caption") or bt["line"])
        chunk = []
        for w in ws:
            chunk.append(w)
            if len(chunk) >= 3 or w[2].endswith((".", ",", "?", "!")):
                events.append((t + chunk[0][0], t + chunk[-1][1] + 0.05, " ".join(x[2] for x in chunk)))
                chunk = []
        if chunk:
            events.append((t + chunk[0][0], t + chunk[-1][1] + 0.05, " ".join(x[2] for x in chunk)))
        t += probe_seconds(c)
    ass = v.dir / "captions.ass"
    ass.write_text(ass_file(events, fw, fh), encoding="utf-8")
    OUT.mkdir(exist_ok=True)
    final = OUT / f"{v.name}.mp4"
    vf = f"subtitles='{ass.as_posix().replace(':', chr(92) + ':')}'"
    cmd = [ff, "-y", "-loglevel", "error", "-i", str(joined)]
    if music:
        cmd += ["-i", music, "-filter_complex",
                f"[0:v]{vf}[v];[1:a]volume=0.12[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]", "-map", "[v]", "-map", "[a]"]
    else:
        cmd += ["-vf", vf]
    cmd += ["-c:v", "libx264", "-crf", "17", "-preset", "medium", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(final)]
    subprocess.run(cmd, check=True)
    log("master ->", final)
    return final


def retime(ws, text):
    """The brief's words on Whisper's timing: word for word when the counts match, else spread evenly over the
    speech span (Whisper writes Hinglish in Devanagari, splits or merges words)."""
    toks = text.split()
    if not ws or not toks:
        return ws
    if len(ws) == len(toks):
        return [(a, b, tok) for (a, b, _), tok in zip(ws, toks)]
    a, b = ws[0][0], ws[-1][1]
    weights = [max(1, len(x)) for x in toks]
    tot, out, cur = sum(weights), [], a
    for tok, wt in zip(toks, weights):
        d = (b - a) * wt / tot
        out.append((cur, cur + d, tok))
        cur += d
    return out


def probe_seconds(path):
    r = subprocess.run([sc_comfy.ffmpeg(), "-i", str(path)], capture_output=True, text=True, errors="replace")
    import re
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0


def ass_file(events, w, h):
    def ts(x):
        cs = int(round(x * 100))
        return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"
    size = int(h * 0.045)
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\nWrapStyle: 0\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
            "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Cap,Nirmala UI,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,{max(3, size // 12)},0,2,60,60,{int(h * 0.26)},1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    return head + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{txt}\n" for a, b, txt in events)


def status(v):
    for bt in v.beats:
        s = v.st(bt["id"])
        vo, fr, cl = s.get("voice"), s.get("frame"), s.get("clip")
        print(f"{bt['id']} {bt['shot']:6} voice:{(vo or {}).get('match', '-')!s:6} frame-id:{(fr or {}).get('identity', '-')!s:6} "
              f"clip-id:{((cl or {}).get('identity') or {}).get('min', '-')!s:6} | {bt['line'][:60]}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    v = Video(sys.argv[1])
    cmd = sys.argv[2]
    if cmd == "redo":
        bid, what = sys.argv[3], (sys.argv[4] if len(sys.argv) > 4 else "clips")
        key = {"clips": "clip", "frames": "frame", "voice": "voice"}[what]
        s = v.st(bid)
        s.pop(key, None)
        if key == "clip":
            s["clip_seed"] = s.get("clip_seed", 1) + 1
        v.save()
        cmd = what
    stages = {"voice": stage_voice, "frames": stage_frames, "clips": stage_clips, "cut": stage_cut, "status": status}
    if cmd == "all":
        for k in ("voice", "frames", "clips", "cut"):
            stages[k](v)
    else:
        stages[cmd](v)
