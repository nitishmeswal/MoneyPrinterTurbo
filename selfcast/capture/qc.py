"""Quality checks for selfcast captures: stills, motion clips, voice takes, and room tone.

Every check returns {"verdict": good|ok|retake, "score": 0-100, "issues": [{code, sev, ...}], "metrics": {...}}.
Issue codes are translated in the browser (static/i18n/*.json -> "issue.<code>"), so the director can
say what to fix in the user's language.

CLI (for files recorded elsewhere, such as phone voice memos):
  python selfcast/capture/qc.py voice  path.wav [--lang en] [--expect "text"]
  python selfcast/capture/qc.py still  path.png
  python selfcast/capture/qc.py clip   path.webm
"""
from __future__ import annotations

import difflib
import json
import math
import re
import subprocess
import sys
import tempfile
import threading
import unicodedata
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[2]
FFMPEG = str(REPO / ".venv" / "Lib" / "site-packages" / "imageio_ffmpeg" / "binaries" / "ffmpeg-win-x86_64-v7.1.exe")

# ---------------------------------------------------------------- thresholds (tune here, not inline)
T = {
    "face_lum": (70, 95, 185, 210),      # bad<70, warn<95, ok..185, warn>185, bad>210  (face mean, 0-255)
    "face_clip": (0.02, 0.06),           # share of blown face pixels: warn, bad
    "balance": (1.45, 2.1),              # brighter/darker face half: warn (side light), bad (half in shadow)
    "backlight": (1.35, 1.8),            # background/face brightness: warn, bad
    "sharp": (45.0, 20.0),               # Laplacian variance on a 256 px face crop: warn below, bad below
    "face_px": (300, 180),               # face box height in pixels: warn below, bad below
    "noise_floor": (-55.0, -45.0),       # room tone dBFS: warn above, bad above
    "speech_lvl": (-30.0, -36.0, -9.0),  # 90th-percentile speech dBFS: warn below, bad below, warn above
    "snr": (35.0, 25.0),                 # dB: warn below, bad below
    "match": (0.78, 0.6),                # script similarity: warn below, bad below
}


def _verdict(issues: list[dict], metrics: dict) -> dict:
    bad = sum(1 for i in issues if i["sev"] == "bad")
    warn = sum(1 for i in issues if i["sev"] == "warn")
    v = "retake" if bad else ("ok" if warn else "good")
    return {"verdict": v, "score": max(0, 100 - 35 * bad - 10 * warn), "issues": issues, "metrics": metrics}


# ---------------------------------------------------------------- images
def _lap_var(g: np.ndarray) -> float:
    k = -4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]
    return float(k.var())


def _crop(img: Image.Image, box: dict | None, pad: float = 0.0) -> Image.Image:
    if not box:
        w, h = img.size  # centre third as a stand-in when no face box came along
        return img.crop((w // 3, h // 4, 2 * w // 3, 3 * h // 4))
    W, H = img.size
    x, y, w, h = box["x"] * W, box["y"] * H, box["w"] * W, box["h"] * H
    x0, y0 = max(0, x - pad * w), max(0, y - pad * h)
    x1, y1 = min(W, x + w * (1 + pad)), min(H, y + h * (1 + pad))
    return img.crop((int(x0), int(y0), int(x1), int(y1)))


def image_metrics(img: Image.Image, face_box: dict | None) -> dict:
    img = img.convert("RGB")
    W, H = img.size
    rgb = np.asarray(img, dtype=np.float32)
    lum_all = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    face = _crop(img, face_box)
    f = np.asarray(face, dtype=np.float32)
    fl = f @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    m: dict = {"w": W, "h": H, "frame_lum": round(float(lum_all.mean()), 1)}
    m["face_lum"] = round(float(fl.mean()), 1)
    m["face_clip"] = round(float((fl >= 250).mean()), 4)
    m["face_crush"] = round(float((fl <= 8).mean()), 4)
    half = fl.shape[1] // 2
    a, b = float(fl[:, :half].mean()) + 1, float(fl[:, half:].mean()) + 1
    m["balance"] = round(max(a, b) / min(a, b), 3)
    r, bl = float(f[..., 0].mean()) + 1, float(f[..., 2].mean()) + 1
    m["warmth"] = round(r / bl, 3)
    m["light_temp"] = "warm" if m["warmth"] > 1.75 else ("cool" if m["warmth"] < 1.25 else "neutral")
    if face_box:
        mask = np.ones(lum_all.shape, bool)
        x0, y0 = int(face_box["x"] * W), int(face_box["y"] * H)
        x1, y1 = int((face_box["x"] + face_box["w"]) * W), int((face_box["y"] + face_box["h"]) * H)
        mask[max(0, y0 - (y1 - y0)):min(H, y1 + (y1 - y0)), max(0, x0 - (x1 - x0)):min(W, x1 + (x1 - x0))] = False
        bg = float(lum_all[mask].mean()) if mask.any() else float(lum_all.mean())
        m["bg_lum"] = round(bg, 1)
        m["backlight"] = round((bg + 1) / (m["face_lum"] + 1), 3)
        m["face_px"] = int(face_box["h"] * H)
    g = face.convert("L")
    if g.size[1] > 0:
        g = g.resize((max(1, int(g.size[0] * 256 / g.size[1])), 256))
    m["sharp"] = round(_lap_var(np.asarray(g, dtype=np.float32)), 1)
    return m


def check_still(path: str | Path, meta: dict | None = None) -> dict:
    meta = meta or {}
    img = Image.open(path)
    box = meta.get("face_box")
    m = image_metrics(img, box)
    issues: list[dict] = []
    need_face = meta.get("need_face", True)
    if meta.get("kind") == "plate":
        if meta.get("person_seen"):
            issues.append({"code": "person_in_plate", "sev": "bad"})
        return _verdict(issues, m)
    if need_face and not box:
        issues.append({"code": "no_face", "sev": "bad"})
        return _verdict(issues, m)
    lo_bad, lo_warn, hi_warn, hi_bad = T["face_lum"]
    if m["face_lum"] < lo_bad:
        issues.append({"code": "too_dark", "sev": "bad", "v": m["face_lum"]})
    elif m["face_lum"] < lo_warn and not meta.get("low_light_ok"):
        issues.append({"code": "too_dark", "sev": "warn", "v": m["face_lum"]})
    elif m["face_lum"] > hi_bad:
        issues.append({"code": "too_bright", "sev": "bad", "v": m["face_lum"]})
    elif m["face_lum"] > hi_warn:
        issues.append({"code": "too_bright", "sev": "warn", "v": m["face_lum"]})
    if m["face_clip"] > T["face_clip"][1]:
        issues.append({"code": "face_clipped", "sev": "bad", "v": m["face_clip"]})
    elif m["face_clip"] > T["face_clip"][0]:
        issues.append({"code": "face_clipped", "sev": "warn", "v": m["face_clip"]})
    if not meta.get("side_light_ok"):
        if m["balance"] > T["balance"][1]:
            issues.append({"code": "harsh_side_light", "sev": "bad", "v": m["balance"]})
        elif m["balance"] > T["balance"][0]:
            issues.append({"code": "harsh_side_light", "sev": "warn", "v": m["balance"]})
    bk = m.get("backlight", 0)
    if bk > T["backlight"][1]:
        issues.append({"code": "backlit", "sev": "bad", "v": bk})
    elif bk > T["backlight"][0]:
        issues.append({"code": "backlit", "sev": "warn", "v": bk})
    if m["sharp"] < T["sharp"][1]:
        issues.append({"code": "blurry", "sev": "bad", "v": m["sharp"]})
    elif m["sharp"] < T["sharp"][0]:
        issues.append({"code": "blurry", "sev": "warn", "v": m["sharp"]})
    fp = m.get("face_px")
    if fp is not None and meta.get("framing", "face") == "face":
        if fp < T["face_px"][1]:
            issues.append({"code": "face_small", "sev": "bad", "v": fp})
        elif fp < T["face_px"][0]:
            issues.append({"code": "face_small", "sev": "warn", "v": fp})
    if min(m["w"], m["h"]) < 720:
        issues.append({"code": "low_res", "sev": "warn", "v": f'{m["w"]}x{m["h"]}'})
    if meta.get("eyes_closed"):
        issues.append({"code": "eyes_closed", "sev": "bad"})
    if meta.get("off_target"):
        issues.append({"code": "off_target", "sev": "warn"})
    return _verdict(issues, m)


# ---------------------------------------------------------------- video clips
def _probe(path: str | Path) -> dict:
    p = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True, errors="replace")
    err = p.stderr
    out: dict = {}
    mm = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    if mm and "N/A" not in mm.group(0):
        out["duration"] = int(mm.group(1)) * 3600 + int(mm.group(2)) * 60 + float(mm.group(3))
    mm = re.search(r"Video:.*?(\d{3,5})x(\d{3,5})", err)
    if mm:
        out["w"], out["h"] = int(mm.group(1)), int(mm.group(2))
    mm = re.search(r"([\d.]+) fps", err)
    if mm:
        out["fps"] = float(mm.group(1))
    out["has_audio"] = "Audio:" in err
    return out


def to_mp4(src: Path, dst: Path) -> bool:
    """Constant-frame-rate H.264 copy for the generation tools (MediaRecorder webm has variable timing)."""
    cmd = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-i", str(src), "-r", "30", "-c:v", "libx264",
           "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(dst)]
    return subprocess.run(cmd, capture_output=True).returncode == 0 and dst.exists()


def check_clip(path: str | Path, meta: dict | None = None) -> dict:
    meta = meta or {}
    path = Path(path)
    mp4 = path.with_suffix(".mp4")
    if path.suffix.lower() != ".mp4":
        to_mp4(path, mp4)
    src = mp4 if mp4.exists() else path
    info = _probe(src)
    dur = info.get("duration") or meta.get("seconds_recorded") or 0
    issues: list[dict] = []
    frames = []
    with tempfile.TemporaryDirectory() as td:
        for i, frac in enumerate((0.25, 0.5, 0.75)):
            out = Path(td) / f"f{i}.png"
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{max(0.0, dur * frac):.2f}", "-i", str(src),
                            "-frames:v", "1", str(out)], capture_output=True)
            if out.exists():
                frames.append(image_metrics(Image.open(out), meta.get("face_box")))
    m: dict = {**info, "duration": round(float(dur), 2)}
    if frames:
        for k in ("face_lum", "sharp", "balance", "backlight", "warmth"):
            vals = [f[k] for f in frames if k in f]
            if vals:
                m[k] = round(float(np.median(vals)), 3)
        m["light_temp"] = frames[len(frames) // 2]["light_temp"]
    m["face_ratio"] = meta.get("face_ratio")
    m["motion"] = meta.get("motion")
    if meta.get("need_face", True) and (meta.get("face_ratio") or 0) < 0.85:
        issues.append({"code": "face_missing", "sev": "bad" if (meta.get("face_ratio") or 0) < 0.6 else "warn",
                       "v": meta.get("face_ratio")})
    want = meta.get("seconds") or 0
    if want and dur < want * 0.8:
        issues.append({"code": "too_short", "sev": "warn", "v": round(float(dur), 1)})
    if info.get("fps") and info["fps"] < 24:
        issues.append({"code": "low_fps", "sev": "warn", "v": info["fps"]})
    if "face_lum" in m and m["face_lum"] < T["face_lum"][0] and not meta.get("low_light_ok"):
        issues.append({"code": "too_dark", "sev": "bad", "v": m["face_lum"]})
    if "sharp" in m and m["sharp"] < T["sharp"][1]:
        issues.append({"code": "blurry", "sev": "warn", "v": m["sharp"]})
    if meta.get("min_motion") and (meta.get("motion") or 0) < meta["min_motion"]:
        issues.append({"code": "too_static", "sev": "warn", "v": meta.get("motion")})
    if mp4.exists():
        m["mp4"] = mp4.name
    return _verdict(issues, m)


# ---------------------------------------------------------------- audio
def _db(x: float) -> float:
    return 20 * math.log10(max(x, 1e-9))


def audio_metrics(path: str | Path) -> dict:
    import soundfile as sf

    x, sr = sf.read(str(path), dtype="float32", always_2d=True)
    x = x.mean(axis=1)
    n = max(1, int(sr * 0.05))
    frames = x[: len(x) // n * n].reshape(-1, n) if len(x) >= n else x.reshape(1, -1)
    rms = np.sqrt((frames ** 2).mean(axis=1) + 1e-12)
    rdb = 20 * np.log10(rms + 1e-9)
    m = {
        "sr": int(sr),
        "duration": round(len(x) / sr, 2),
        "peak_db": round(_db(float(np.abs(x).max()) if len(x) else 0.0), 1),
        "clip_frac": round(float((np.abs(x) >= 0.999).mean()), 5),
        "noise_db": round(float(np.percentile(rdb, 10)), 1),
        "speech_db": round(float(np.percentile(rdb, 90)), 1),
        "dc": round(float(x.mean()), 5),
    }
    m["snr"] = round(m["speech_db"] - m["noise_db"], 1)
    m["voiced_frac"] = round(float((rdb > m["noise_db"] + 12).mean()), 3)
    # mains hum (50 Hz in India; 60 Hz checked too) relative to the 20-300 Hz band
    if len(x) > sr:
        spec = np.abs(np.fft.rfft(x[: sr * min(10, len(x) // sr)] * np.hanning(sr * min(10, len(x) // sr))))
        freqs = np.fft.rfftfreq(sr * min(10, len(x) // sr), 1 / sr)
        low = spec[(freqs > 20) & (freqs < 300)].sum() + 1e-9
        hum = sum(spec[(freqs > f - 1.5) & (freqs < f + 1.5)].sum() for f in (50, 100, 150, 60, 120, 180))
        m["hum"] = round(float(hum / low), 3)
    return m


def check_roomtone(path: str | Path, meta: dict | None = None) -> dict:
    m = audio_metrics(path)
    level = float(np.percentile([m["noise_db"], m["speech_db"]], 50))  # room tone has no speech; use the median
    m["room_db"] = round(level, 1)
    issues = []
    if level > T["noise_floor"][1]:
        issues.append({"code": "noisy_room", "sev": "bad", "v": m["room_db"]})
    elif level > T["noise_floor"][0]:
        issues.append({"code": "noisy_room", "sev": "warn", "v": m["room_db"]})
    if m.get("hum", 0) > 0.25:
        issues.append({"code": "hum", "sev": "warn", "v": m["hum"]})
    if m["speech_db"] - m["noise_db"] > 18:
        issues.append({"code": "room_not_quiet", "sev": "warn"})
    return _verdict(issues, m)


# Whisper (multilingual). Loaded once, lazily, in the background; large-v3-turbo by default.
_W = {"model": None, "lock": threading.Lock(), "device": None, "name": None}


def whisper(name: str | None = None):
    import os

    name = name or os.environ.get("SELFCAST_WHISPER", "large-v3-turbo")
    with _W["lock"]:
        if _W["model"] is not None and _W["name"] == name:
            return _W["model"]
        from faster_whisper import WhisperModel

        model = None
        try:
            model = WhisperModel(name, device="cuda", compute_type="float16")
            list(model.transcribe(np.zeros(16000, dtype=np.float32), language="en")[0])
            _W["device"] = "cuda"
        except Exception:
            model = WhisperModel(name, device="cpu", compute_type="int8", cpu_threads=8)
            _W["device"] = "cpu"
        _W["model"], _W["name"] = model, name
        return model


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("़", "").replace("ँ", "ं")  # Devanagari: drop nukta, chandrabindu ~ anusvara
    s = "".join(ch for ch in s if not unicodedata.category(ch).startswith(("P", "S")))
    return re.sub(r"\s+", "", s)


def similarity(expected: str, heard: str) -> float:
    a, b = _norm(expected), _norm(heard)
    if not a or not b:
        return 0.0
    return round(difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(), 3)


def check_voice(path: str | Path, meta: dict | None = None) -> dict:
    meta = meta or {}
    m = audio_metrics(path)
    issues: list[dict] = []
    if m["clip_frac"] > 0.0005 or m["peak_db"] > -0.3:
        issues.append({"code": "clipping", "sev": "bad", "v": m["peak_db"]})
    warn_lo, bad_lo, warn_hi = T["speech_lvl"]
    if m["speech_db"] < bad_lo:
        issues.append({"code": "too_quiet", "sev": "bad", "v": m["speech_db"]})
    elif m["speech_db"] < warn_lo:
        issues.append({"code": "too_quiet", "sev": "warn", "v": m["speech_db"]})
    elif m["speech_db"] > warn_hi:
        issues.append({"code": "too_loud", "sev": "warn", "v": m["speech_db"]})
    if m["snr"] < T["snr"][1]:
        issues.append({"code": "low_snr", "sev": "bad", "v": m["snr"]})
    elif m["snr"] < T["snr"][0]:
        issues.append({"code": "low_snr", "sev": "warn", "v": m["snr"]})
    if m.get("hum", 0) > 0.25:
        issues.append({"code": "hum", "sev": "warn", "v": m["hum"]})
    want = meta.get("min_seconds") or 0
    if want and m["duration"] < want:
        issues.append({"code": "too_short", "sev": "warn", "v": m["duration"]})
    if meta.get("transcribe", True):
        try:
            model = whisper()
            lang = meta.get("whisper_lang") or None
            segs, info = model.transcribe(str(path), language=lang, beam_size=5, vad_filter=True)
            text = " ".join(s.text.strip() for s in segs).strip()
            m["heard"] = text
            m["lang_detected"] = info.language
            m["whisper_device"] = _W["device"]
            exp = meta.get("expect_check") or meta.get("expect")
            if exp:
                sim = similarity(exp, text)
                m["match"] = sim
                if sim < T["match"][1]:
                    issues.append({"code": "script_mismatch", "sev": "bad", "v": sim})
                elif sim < T["match"][0]:
                    issues.append({"code": "script_mismatch", "sev": "warn", "v": sim})
            elif not text:
                issues.append({"code": "no_speech", "sev": "bad"})
        except Exception as e:  # transcription is a bonus; never block the take on it
            m["whisper_error"] = str(e)[:300]
    return _verdict(issues, m)


def _cli():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    kind, path = sys.argv[1], sys.argv[2]
    meta: dict = {}
    if "--lang" in sys.argv:
        meta["whisper_lang"] = sys.argv[sys.argv.index("--lang") + 1]
    if "--expect" in sys.argv:
        meta["expect"] = sys.argv[sys.argv.index("--expect") + 1]
    fn = {"voice": check_voice, "still": check_still, "clip": check_clip, "roomtone": check_roomtone}[kind]
    if kind == "still":
        meta["need_face"] = False
    print(json.dumps(fn(path, meta), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    _cli()
