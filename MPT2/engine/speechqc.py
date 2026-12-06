"""Speech QC that measures what Whisper's score hides: unnatural stress, broken phrasing, spoken stage directions.

The old checks (realdrama avcut.stage_check, render.do_check) give a 0..1 match score, and avcut primes Whisper with
the cast names (initial_prompt), so a clip can pass while the line sounds wrong. Per clip this measures:
  score_raw   Whisper large-v3-turbo with NO prompt, char-level match to the script line(s)
  spikes      words >= 6 dB louder or >= 5 semitones higher than the clip's median word ("I want an APPLE")
  breaks      gaps >= 0.45 s inside a line (sentence chopped into fragments)
  extra       heard words that match nothing in the script (e.g. the delivery note read aloud: "broken whisper")
  rate        syllables per voiced second (Devanagari vowel count)

  .venv\\Scripts\\python.exe MPT2\\engine\\speechqc.py intime e01 e07          # D:\\intime-raw\\rd\\intime-eNN\\clips
  .venv\\Scripts\\python.exe MPT2\\engine\\speechqc.py turbotoli final|preview  # C:\\AI\\mpt2-raw\\turbotoli
Writes MPT2/runs/speechqc/<name>.json and prints a summary. Run with ComfyUI stopped (Whisper uses the GPU).
"""
import difflib
import json
import os
import re
import subprocess
import sys
import unicodedata

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "MPT2", "runs", "speechqc")
SR = 16000


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def audio(path):
    p = subprocess.run([ffmpeg(), "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True)
    return np.frombuffer(p.stdout, np.float32).copy()


_wm = None


def whisper():
    global _wm
    if _wm is None:
        from faster_whisper import WhisperModel
        dll = r"C:\AI\comfy-env\Lib\site-packages\torch\lib"
        if os.path.isdir(dll):
            os.add_dll_directory(dll)
            os.environ["PATH"] = dll + os.pathsep + os.environ.get("PATH", "")
        try:
            _wm = WhisperModel("large-v3-turbo", device="cuda", compute_type="float16")
            list(_wm.transcribe(np.zeros(SR, np.float32), language="hi")[0])
        except Exception as e:
            print("whisper cuda failed, cpu:", e)
            _wm = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    return _wm


def toks(t):
    t = unicodedata.normalize("NFC", t.lower()).replace("\u093c", "").replace("\u0901", "\u0902")
    return re.sub(r"[^\u0900-\u0963\u0966-\u097fa-z0-9 ]", " ", t.replace("-", " ")).split()


def analyse(path, want):
    a = audio(path)
    if len(a) < SR // 2:
        return None
    # no VAD: it cut short shouted lines ("कान... फट गए!", "टर्बो तूफ़ान!") to nothing -> false fails (2026-12-01)
    segs, _ = whisper().transcribe(a, language="hi", beam_size=5, word_timestamps=True, vad_filter=False)
    words = [(w.start, w.end, w.word.strip()) for s in segs for w in (s.words or []) if w.word.strip()]
    heard = " ".join(w for _, _, w in words)
    sc = difflib.SequenceMatcher(None, " ".join(toks(want)), " ".join(toks(heard))).ratio()
    import librosa
    f0 = librosa.yin(a, fmin=70, fmax=600, sr=SR, frame_length=1024, hop_length=160)
    hop = 160 / SR
    rows = []
    for s, e, w in words:
        i0, i1 = int(s * SR), max(int(s * SR) + 1, int(e * SR))
        seg = a[i0:i1]
        db = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-6)
        fs = f0[int(s / hop):max(int(s / hop) + 1, int(e / hop))]
        fs = fs[(fs > 75) & (fs < 590)]
        st = 12 * np.log2(np.median(fs) / 100) if len(fs) >= 3 else None
        rows.append(dict(w=w, s=round(s, 2), e=round(e, 2), db=round(float(db), 1),
                         st=None if st is None else round(float(st), 1)))
    if not rows:
        return dict(score_raw=round(sc, 2), heard=heard, spikes=[], breaks=0, extra=[], rate=None, words=[])
    mdb = float(np.median([r["db"] for r in rows]))
    sts = [r["st"] for r in rows if r["st"] is not None]
    mst = float(np.median(sts)) if sts else None
    spikes = [r["w"] for r in rows if r["db"] - mdb >= 6 or (mst is not None and r["st"] is not None and r["st"] - mst >= 5)]
    breaks = sum(1 for p, q in zip(rows, rows[1:]) if q["s"] - p["e"] >= 0.45)
    script = toks(want)
    extra = [r["w"] for r in rows for t in [toks(r["w"])] if t and max(
        (difflib.SequenceMatcher(None, t[0], x).ratio() for x in script), default=0) < 0.5]
    voiced = sum(r["e"] - r["s"] for r in rows)
    # syllables ~ independent vowels + consonants not followed by a virama (inherent 'a' or a vowel sign)
    syl = sum(len(re.findall("[\u0905-\u0914]|[\u0915-\u0939\u0958-\u095f](?!\u094d)", r["w"])) for r in rows)
    syl = syl or len(rows)
    return dict(score_raw=round(sc, 2), heard=heard, spikes=spikes, breaks=breaks, extra=extra,
                rate=round(syl / voiced, 1) if voiced else None, words=rows)


def intime_jobs(ep):
    raw = rf"D:\intime-raw\rd\intime-{ep}"
    chk = json.load(open(os.path.join(raw, "check.json"), encoding="utf-8"))
    for sid in sorted(chk):
        p = os.path.join(raw, "clips", f"{sid}.mp4")
        want = chk[sid].get("want", "")
        if want and os.path.exists(p):
            yield f"{ep}/{sid}", p, want, chk[sid].get("score")


def turbotoli_jobs(kind):
    sys.path.insert(0, os.path.join(ROOT, "MPT2", "shows", "turbotoli"))
    sys.path.insert(0, HERE)
    import season as m
    import render
    st = json.load(open(r"C:\AI\mpt2-raw\turbotoli\state.json", encoding="utf-8"))
    for sid, s in render.shots(m, range(1, 11)):
        p = os.path.join(r"C:\AI\mpt2-raw\turbotoli", kind, f"{sid}.mp4")
        if s.lines and os.path.exists(p):
            yield sid, p, " ".join(t.split("||")[0] for _, t, _ in s.lines), st["check"].get(sid, {}).get("score")


def summary(res):
    r = [v for v in res.values() if v]
    n = len(r)
    if not n:
        return {}
    return dict(clips=n,
                score_raw=round(float(np.mean([v["score_raw"] for v in r])), 2),
                score_old_check=round(float(np.mean([v["old"] for v in r if v.get("old") is not None] or [0])), 2),
                clips_with_spike=round(sum(1 for v in r if v["spikes"]) / n, 2),
                spikes_per_clip=round(sum(len(v["spikes"]) for v in r) / n, 2),
                breaks_per_clip=round(sum(v["breaks"] for v in r) / n, 2),
                clips_with_extra_words=round(sum(1 for v in r if v["extra"]) / n, 2),
                rate=round(float(np.median([v["rate"] for v in r if v["rate"]])), 1))


def main():
    show, args = sys.argv[1], sys.argv[2:]
    os.makedirs(OUT, exist_ok=True)
    groups = [(f"intime-{e}", intime_jobs(e)) for e in args] if show == "intime" else \
             [(f"turbotoli-{k}", turbotoli_jobs(k)) for k in args]
    for name, jobs in groups:
        res = {}
        for key, p, want, old in jobs:
            r = analyse(p, want)
            if r:
                r.update(want=want, old=old)
            res[key] = r
        json.dump(res, open(os.path.join(OUT, f"{name}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(name, json.dumps(summary(res)))


if __name__ == "__main__":
    main()
