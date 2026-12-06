"""selfcast voice: the user's own voice for every line of a video.

Order of preference per line:
  1. recorded  - the user recorded the line (studio voice_only-style plan): the real thing, always best.
  2. cloned    - zero-shot clone from a reference cut out of the user's kept voice takes (me/library):
       chatterbox  Resemble AI Chatterbox Multilingual (MIT): en, hi (+ Hinglish written in Devanagari)
       indicf5     AI4Bharat IndicF5 (MIT): hi and Hinglish-in-Devanagari, often more natural Hindi prosody
     Which backend is used per language is decided by an A/B on the user's voice (`voice.py ab`), saved in me/voice/choice.json.

Runs in C:\\AI\\selfcast-env.
  python voice.py refs                          # cut reference clips (en / hi) from the library -> me/voice/ref_<lang>.wav + .txt
  python voice.py say en "Hello there" out.wav  # one line in the chosen backend
  python voice.py ab                            # same test lines through every backend -> me/voice/ab/ to listen and pick
Every generated line is checked: Whisper must hear the words (match >= 0.8), else it is regenerated with a new seed.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
SELFCAST = HERE.parent
LIB = SELFCAST / "me" / "library"
VDIR = SELFCAST / "me" / "voice"
SR = 48000

# ------------------------------------------------------------------ audio helpers
def load_mono(path, sr=SR):
    import librosa
    y, s = librosa.load(str(path), sr=sr, mono=True)
    return y.astype(np.float32)


def normalize(y, peak_db=-1.0, target_rms_db=-20.0):
    rms = np.sqrt(np.mean(y ** 2) + 1e-12)
    y = y * (10 ** (target_rms_db / 20) / rms)
    pk = np.max(np.abs(y)) + 1e-9
    lim = 10 ** (peak_db / 20)
    return (y * min(1.0, lim / pk)).astype(np.float32)


def trim(y, sr=SR, thresh_db=-45, pad=0.08):
    import librosa
    _, (a, b) = librosa.effects.trim(y, top_db=-thresh_db)
    p = int(pad * sr)
    return y[max(0, a - p): min(len(y), b + p)]


def save(y, path, sr=SR):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), y, sr, subtype="PCM_16")
    return str(path)


# ------------------------------------------------------------------ whisper (shared with the studio QC)
_W = None


def whisper():
    global _W
    if _W is None:
        # ctranslate2 (faster-whisper on CUDA) needs cublas64_12.dll; torch cu128 ships it in torch/lib
        import os
        import torch
        lib = os.path.join(os.path.dirname(torch.__file__), "lib")
        os.environ["PATH"] = lib + os.pathsep + os.environ["PATH"]
        os.add_dll_directory(lib)
        from faster_whisper import WhisperModel
        try:
            _W = WhisperModel("large-v3-turbo", device="cuda", compute_type="float16")
        except Exception:  # noqa: BLE001
            _W = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    return _W


def words(path, lang=None):
    # samples, not a path: faster-whisper's file decoder needs an `av` option newer PyAV removed (metadata_errors)
    y = load_mono(path, 16000)
    segs, _ = whisper().transcribe(y, language=lang, word_timestamps=True, vad_filter=True)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in (s.words or [])]


def norm_text(s):
    return re.sub(r"[^\w\s]", " ", s.lower(), flags=re.UNICODE).split()


def match(expect, heard):
    import difflib
    a, b = norm_text(expect), norm_text(heard)
    return difflib.SequenceMatcher(None, a, b).ratio() if a else 0.0


# ------------------------------------------------------------------ references from the library
LANG_OF = {"en": "en", "hi": "hi", "hinglish": "hi"}


def refs(seconds=(6.0, 10.0)):
    """Cut a clean 6-10 s reference per language from the best kept voice takes (passage first, then free talk),
    on word boundaries, with its exact transcript (Whisper)."""
    idx = json.loads((LIB / "index.json").read_text(encoding="utf-8"))
    takes = [it for it in idx["items"] if it["kind"] == "voice"]
    if not takes:
        sys.exit("No kept voice takes yet: finish the voice part of the calibration first.")
    VDIR.mkdir(parents=True, exist_ok=True)
    made = {}
    for lang in sorted({LANG_OF.get((t.get("tags") or {}).get("script_lang", "en"), "en") for t in takes}):
        cand = [t for t in takes if LANG_OF.get((t.get("tags") or {}).get("script_lang", "en"), "en") == lang]
        cand.sort(key=lambda t: (t["step"] != "voice_passage", t["step"] != "voice_free", -(t.get("score") or 0)))
        src = LIB / cand[0]["file"]
        ws = words(src, lang)
        y = load_mono(src)
        best = None
        for i in range(len(ws)):                      # longest window of whole words within the range
            for j in range(i, len(ws)):
                dur = ws[j][1] - ws[i][0]
                if dur > seconds[1]:
                    break
                if dur >= seconds[0] and (best is None or dur > best[2]):
                    best = (i, j, dur)
        if best is None:
            i, j = 0, len(ws) - 1
        else:
            i, j, _ = best
        a, b = max(0.0, ws[i][0] - 0.05), ws[j][1] + 0.12
        clip = normalize(y[int(a * SR): int(b * SR)])
        text = " ".join(w[2] for w in ws[i:j + 1])
        save(clip, VDIR / f"ref_{lang}.wav")
        (VDIR / f"ref_{lang}.txt").write_text(text, encoding="utf-8")
        made[lang] = {"wav": str(VDIR / f"ref_{lang}.wav"), "text": text, "from": cand[0]["file"],
                      "mic": (cand[0].get("tags") or {}).get("mic"), "seconds": round(b - a, 2)}
        print(f"ref_{lang}: {made[lang]['seconds']} s from {cand[0]['step']} ({made[lang]['mic']}): {text}")
    (VDIR / "refs.json").write_text(json.dumps(made, indent=1, ensure_ascii=False), encoding="utf-8")
    return made


def ref(lang):
    lang = LANG_OF.get(lang, lang)
    w, t = VDIR / f"ref_{lang}.wav", VDIR / f"ref_{lang}.txt"
    if not w.exists():
        w, t = VDIR / "ref_en.wav", VDIR / "ref_en.txt"
    if not w.exists():
        sys.exit("No voice reference yet: python voice.py refs")
    return str(w), t.read_text(encoding="utf-8")


# ------------------------------------------------------------------ backends
_M = {}


def _chatterbox(text, lang, ref_wav, seed, exaggeration=0.5, cfg=0.5):
    import torch
    if "cb" not in _M:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        _M["cb"] = ChatterboxMultilingualTTS.from_pretrained(device="cuda")
    m = _M["cb"]
    torch.manual_seed(seed)
    wav = m.generate(text, language_id=LANG_OF.get(lang, lang), audio_prompt_path=ref_wav,
                     exaggeration=exaggeration, cfg_weight=cfg)
    return wav.squeeze(0).cpu().numpy().astype(np.float32), m.sr


def _indicf5(text, lang, ref_wav, ref_text, seed):
    import torch
    if "if5" not in _M:
        from transformers import AutoModel
        _M["if5"] = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True).to("cuda")
    torch.manual_seed(seed)
    y = _M["if5"](text, ref_audio_path=ref_wav, ref_text=ref_text)
    y = np.asarray(y, dtype=np.float32)
    if y.dtype == np.int16 or np.max(np.abs(y)) > 2:
        y = y / 32768.0
    return y, 24000


BACKENDS = {"chatterbox": ["en", "hi"], "indicf5": ["hi"]}


def choice(lang):
    lang = LANG_OF.get(lang, lang)
    p = VDIR / "choice.json"
    if p.exists():
        c = json.loads(p.read_text(encoding="utf-8"))
        if lang in c:
            return c[lang]
    return "chatterbox"


def say(text, lang, out_wav, backend=None, seed=1, tries=3, check_text=None, **kw):
    """One line in the user's cloned voice, checked by Whisper. `check_text` = what Whisper should hear
    (for Hinglish: the Devanagari form). Returns {"wav", "match", "seed", "backend"}."""
    backend = backend or choice(lang)
    ref_wav, ref_text = ref(lang)
    import librosa
    best = None
    for k in range(tries):
        s = seed + k * 101
        if backend == "chatterbox":
            y, sr = _chatterbox(text, lang, ref_wav, s, **kw)
        elif backend == "indicf5":
            y, sr = _indicf5(text, lang, ref_wav, ref_text, s)
        else:
            raise ValueError(backend)
        if sr != SR:
            y = librosa.resample(y, orig_sr=sr, target_sr=SR)
        y = normalize(trim(y))
        save(y, out_wav)
        heard = " ".join(w[2] for w in words(out_wav, LANG_OF.get(lang, lang)))
        m = match(check_text or text, heard)
        res = {"wav": str(out_wav), "match": round(m, 3), "seed": s, "backend": backend, "heard": heard}
        if best is None or m > best["match"]:
            best = res
            if m >= 0.8:
                break
    if best["seed"] != res["seed"]:  # re-render the best take (the last try overwrote the file)
        return say(text, lang, out_wav, backend=backend, seed=best["seed"], tries=1, check_text=check_text, **kw)
    return best


AB_LINES = {
    "en": [("Okay so today I finally tried the thing everyone keeps talking about. Honestly? Not what I expected.", None),
           ("Wait, wait, wait. Did that actually just work? No way!", None)],
    "hi": [("Toh dosto, seedhi baat. Maine poora ek hafta try kiya, aur sach bolun? Kaam kar gaya.",
            "तो दोस्तों, सीधी बात। मैंने पूरा एक हफ्ता ट्राई किया, और सच बोलूं? काम कर गया।")],
}


def ab():
    """The same lines through every backend that speaks the language, for the user to listen and choose."""
    out = VDIR / "ab"
    rows = []
    for lang, lines in AB_LINES.items():
        for back, langs in BACKENDS.items():
            if lang not in langs:
                continue
            for n, (roman, deva) in enumerate(lines, 1):
                text = deva or roman            # Hindi models read Devanagari
                try:
                    r = say(text, lang, out / f"{lang}_{n}_{back}.wav", backend=back, check_text=text)
                    rows.append({"lang": lang, "line": n, **r})
                    print(f"{lang} {n} {back}: match {r['match']}  {r['wav']}")
                except Exception as e:  # noqa: BLE001
                    print(f"{lang} {n} {back}: FAILED {e}")
                    rows.append({"lang": lang, "line": n, "backend": back, "error": str(e)[:300]})
    (out / "ab.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "refs":
        refs()
    elif cmd == "say":
        print(say(sys.argv[3], sys.argv[2], sys.argv[4]))
    elif cmd == "ab":
        ab()
    else:
        print(__doc__)
