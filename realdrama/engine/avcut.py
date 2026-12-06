"""Checking + assembly for LTX-2.5 native-audio episodes (ENGINE = "ltx").

check: Whisper listens to every generated clip and compares what was said with the script. Low scores = the model
       mumbled, swapped words or gave the line to nobody -> `build.py <ep> reclip sNNN`. The word timings it finds
       are also what times the subtitles.
cut:   clips are joined with THEIR OWN audio (dialogue, lip-sync, sfx, room tone all come from LTX-2.5). Only the score
       is added underneath, ducked wherever Whisper heard speech. Overlays: title, HUD, subtitles, cards, end sting.
"""

from __future__ import annotations

import difflib
import json
import os
import re
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw

import build as B
import fx

FPS = 24
SR = 48000


_ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def _say(n):
    """Whisper writes '50' / '90 %' where the script says 'Fifty' / 'Ninety percent' (ep02 s016, s042 false fails)."""
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else " " + _ONES[n % 10])
    if n < 1000:
        return _ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + _say(n % 100))
    if 1100 <= n < 2100 and n % 100:                              # years: 1974 -> nineteen seventy four
        return _say(n // 100) + " " + _say(n % 100)
    return _say(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + _say(n % 1000))


def norm(t, lang="en"):
    if lang != "en":                       # Hindi etc. (LANG in the episode): keep Devanagari, fold spelling variants
        import unicodedata
        t = unicodedata.normalize("NFC", t.lower()).replace("़", "").replace("ँ", "ं")
        return re.sub(r"[^ऀ-ॣ०-ॿa-z0-9 ]", " ", t.replace("-", " ")).split()
    t = re.sub(r"(\d+)\s*%", r"\1 percent", t.lower().replace(",", ""))
    t = re.sub(r"\d+", lambda m: " " + _say(int(m.group())) + " ", t) if re.search(r"\d", t) else t
    return re.sub(r"[^a-z' ]", " ", t.replace("-", " ")).split()


def clip_audio(path, sr=SR, ch=2):
    p = subprocess.run([B.FFMPEG, "-v", "error", "-i", path, "-vn", "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    a = np.frombuffer(p.stdout, np.float32)
    return a.reshape(-1, ch) if ch > 1 else a


def clip_frames(path, w=B.W, h=B.H, letterbox=None):
    """letterbox = picture aspect (e.g. 2.22): scale to full width, keep the shape, pad top/bottom with black."""
    vf = f"fps={FPS},scale={w}:{h}:flags=lanczos"
    if letterbox:
        ph = int(round(w / letterbox / 2)) * 2
        vf = f"fps={FPS},scale={w}:{ph}:flags=lanczos,pad={w}:{h}:0:(oh-ih)/2:black"
    p = subprocess.run([B.FFMPEG, "-v", "error", "-i", path, "-vf", vf,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)


# ------------------------------------------------------------------ check
_models = {}
MULTI = "mobiuslabsgmbh/faster-whisper-large-v3-turbo"     # cached locally; used for every LANG other than "en"


def _whisper(name="small.en"):
    if name not in _models:
        from faster_whisper import WhisperModel
        # CPU on purpose: the repo venv has no cuBLAS 12 for ctranslate2, and the GPU is busy with LTX anyway
        _models[name] = WhisperModel(name, device="cpu", compute_type="int8", cpu_threads=8)
    return _models[name]


def listen(path, lang="en", prompt=None):
    a = clip_audio(path, 16000, 1)
    if lang == "en":
        segs, _ = _whisper().transcribe(a, language="en", word_timestamps=True, vad_filter=True,
                                        initial_prompt="Kai, Chloe, Bradley, Doris, Mr. Pham, power level, pearls.")
    else:
        segs, _ = _whisper(MULTI).transcribe(a, language=lang, word_timestamps=True, vad_filter=True, initial_prompt=prompt)
    words = [(w.start, w.end, w.word.strip()) for s in segs for w in (s.words or [])]
    return words


def score(want, heard, lang="en", alt=None):
    """Script vs heard. Non-English: character-level (Whisper spells Hindi loosely), and `alt` (the romanized line)
    also counts when Whisper writes the Hindi in Latin letters."""
    if lang == "en":
        return difflib.SequenceMatcher(None, norm(want), norm(heard)).ratio()
    a, b = " ".join(norm(want, lang)), " ".join(norm(heard, lang))
    best = difflib.SequenceMatcher(None, a, b).ratio()
    if alt:
        best = max(best, difflib.SequenceMatcher(None, " ".join(norm(alt, lang)), b).ratio())
    return best


def stage_check(ep, only=None, quiet=False):
    path = os.path.join(ep.raw, "check.json")
    res = json.load(open(path)) if os.path.exists(path) else {}
    for s in ep.shots():
        sid = s["id"]
        if s.get("card") or (only and sid not in only):
            continue
        clip = ep.clip_of(s)
        if not os.path.exists(clip):
            continue
        mt = os.path.getmtime(clip)
        if sid in res and res[sid].get("mtime") == mt:
            continue
        lang = getattr(ep.m, "LANG", "en")
        words = listen(clip, lang, getattr(ep.m, "WHISPER_PROMPT", None))
        heard = " ".join(w for _, _, w in words)
        want = " ".join(t for _, t, _ in s.get("lines", []))
        if want:
            sc = score(want, heard, lang, " ".join(s["subs"]) if s.get("subs") else None)
        else:
            sc = 1.0 if len(norm(heard, lang)) <= 2 else 0.5      # no lines: penalise invented speech
        res[sid] = dict(mtime=mt, score=round(sc, 2), want=want, heard=heard, words=words)
        json.dump(res, open(path, "w"), indent=1)
        if not quiet:
            print(f"  {sid}  {sc:4.2f}  want: {want[:60]!r}  heard: {heard[:60]!r}", flush=True)
    bad = [k for k, v in res.items() if v["score"] < 0.6]
    print(f"checked {len(res)} clips; below 0.6: {' '.join(sorted(bad)) or 'none'}")
    return res


# ------------------------------------------------------------------ cut
def resample(x, sr_in, sr_out):
    if sr_in == sr_out:
        return x
    n = int(len(x) * sr_out / sr_in)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


def sub_times(s, words, dur, lang="en"):
    """Map each script line onto the heard word timings (by cumulative word count). A shot's `subs` (same order as
    its lines, e.g. Hinglish for Hindi dialogue) is what gets shown."""
    lines = [t for _, t, _ in s.get("lines", [])]
    if not lines:
        return []
    counts = [max(1, len(norm(t, lang))) for t in lines]
    shown = s.get("subs") or lines
    total = sum(counts)
    if words:
        t0, t1 = words[0][0], words[-1][1]
        starts = [w[0] for w in words]
        ends = [w[1] for w in words]
    else:
        t0, t1 = 0.3, max(0.8, dur - 0.3)
    out, acc = [], 0
    for t, c in zip(shown, counts):
        if words:
            i = min(len(words) - 1, int(acc / total * len(words)))
            j = min(len(words) - 1, max(i, int((acc + c) / total * len(words)) - 1))
            a, b = starts[i], ends[j]
        else:
            a = t0 + (t1 - t0) * acc / total
            b = t0 + (t1 - t0) * (acc + c) / total
        out.append((max(0, a - 0.1), min(dur, b + 0.35), t))
        acc += c
    return out


def stage_cut(ep, clean=False):
    """clean=True writes <name>-clean.mp4 without burned subtitles: the master for vertical shorts, which get their own
    word-by-word captions (otherwise the text doubles and the 9:16 crop cuts the subtitle line)."""
    import audio as A
    chk = stage_check(ep, quiet=True)
    tl, t = [], 0.0
    for s in ep.shots():
        if s.get("card"):
            d = s.get("dur", 2.5)
            tl.append(dict(s=s, t0=t, dur=d, frames=None, audio=None, words=[]))
        else:
            fr = None                                            # decoded lazily in the picture loop (RAM)
            au = clip_audio(ep.clip_of(s))
            d = len(clip_frames(ep.clip_of(s), 32, 18)) / FPS
            ws = chk.get(s["id"], {}).get("words", [])
            if getattr(ep.m, "AUTOTRIM", False) and not s.get("trim") and s.get("lines") and ws:
                # sitcom pacing: start just before the first word, end just after the last (longer when a laugh follows)
                head = min(1.2, max(0.0, ws[0][0] - 0.3))
                keep = ws[-1][1] + (0.9 if s.get("laugh") else 0.45)
                s = dict(s, trim=(round(head, 2), round(max(0.0, d - keep), 2)))
            if s.get("trim"):                                    # (head, tail) seconds to drop: tighter cutting
                d -= sum(s["trim"])
                au = au[int(s["trim"][0] * SR):]
            n = int(d * SR)
            au = au[:n].copy() if len(au) >= n else np.pad(au, ((0, n - len(au)), (0, 0)))   # frombuffer is read-only
            f = int(0.012 * SR)                                  # de-click every cut
            ramp = np.linspace(0, 1, f)[:, None]
            au[:f] *= ramp
            au[-f:] *= ramp[::-1]
            words = chk.get(s["id"], {}).get("words", [])
            if s.get("trim"):
                words = [(a - s["trim"][0], b - s["trim"][0], w) for a, b, w in words if a >= s["trim"][0] and b <= s["trim"][0] + d]
            if s.get("freeze"):                                  # name card hold: silence under it, a hit lands on it
                au = np.pad(au, ((0, int(fx.FREEZE * SR)), (0, 0)))
            tl.append(dict(s=s, t0=t, dur=d + (fx.FREEZE if s.get("freeze") else 0), clip_d=d, frames=fr, audio=au, words=words))
        t += tl[-1]["dur"]
    total = t
    end_card = getattr(ep.m, "END_CARD", 4.0)
    n_all = int((total + end_card + 1) * SR)

    # dialogue/sfx bus = the clips' own audio
    dia = np.zeros((n_all, 2))
    speech = np.zeros(n_all)
    for e in tl:
        if e["audio"] is not None:
            i = int(e["t0"] * SR)
            dia[i:i + len(e["audio"])] += e["audio"]
        for a, b, _ in e["words"] and [(w[0], w[1], 0) for w in e["words"]] or []:
            speech[int((e["t0"] + a - 0.15) * SR):int((e["t0"] + b + 0.25) * SR)] = 1
    k = int(0.25 * SR)
    speech = np.convolve(speech, np.ones(k) / k, mode="same")

    # sitcom extras (DEXTER: WHAT IF?): bleeps over a word, a studio-audience laugh track after punchlines
    for e in tl:
        s = e["s"]
        bw = s.get("bleep")
        if bw and e["words"]:
            hit_w = [w for w in e["words"] if norm(w[2]) and norm(w[2])[0].startswith(bw)] or e["words"][-1:]
            a = e["t0"] + hit_w[0][0] + 0.22
            b = e["t0"] + max(hit_w[0][1], e["words"][-1][1]) + 0.25
            i0, i1 = int(a * SR), int(b * SR)
            dia[i0:i1] *= 0.0
            tt_ = np.arange(i1 - i0) / SR
            dia[i0:i1] += (0.32 * np.sin(2 * np.pi * 1000 * tt_) * np.minimum(1, np.minimum(tt_, tt_[::-1]) / 0.01))[:, None]
    laughs = np.zeros((n_all, 2))
    bank = getattr(ep.m, "LAUGHS", None)
    nth = {}
    for e in tl:
        kind = e["s"].get("laugh")
        if not kind or not bank:
            continue
        seeds = sorted(f for f in os.listdir(bank) if f.startswith(kind + "_") and f.endswith(".wav"))
        if not seeds:
            continue
        nth[kind] = nth.get(kind, -1) + 1
        x = clip_audio(os.path.join(bank, seeds[nth[kind] % len(seeds)]))
        x = x.copy()
        x[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]
        fo = int(0.6 * SR)
        x[-fo:] *= np.linspace(1, 0, fo)[:, None]
        at = e["t0"] + e.get("clip_d", e["dur"]) - e["s"].get("laugh_early", 0.15)
        j = int(at * SR)
        laughs[j:j + len(x)] += x[: max(0, n_all - j)] * e["s"].get("laugh_gain", 1.0)
    if laughs.any():
        laughs *= 0.5 / (np.percentile(np.abs(laughs[laughs != 0]), 99.5) + 1e-6)
        dia += laughs * (1 - 0.45 * np.clip(speech, 0, 1))[:, None]

    # score bus: cues from the script, run until the next cue, ducked under speech
    mus = np.zeros(n_all)
    cues = [(e["t0"], e["s"]["music"]) for e in tl if e["s"].get("music")]
    for i, (t0, name) in enumerate(cues):
        t1 = cues[i + 1][0] if i + 1 < len(cues) else total + end_card
        x = resample(A.cue(name, t1 - t0 + 1.0), A.SR, SR)
        x = x[: int((t1 - t0 + 0.8) * SR)]
        fo = min(len(x), int(0.8 * SR))
        x[-fo:] *= np.linspace(1, 0, fo)
        j = int(t0 * SR)
        mus[j:j + len(x)] += x[: n_all - j]
    hit = resample(A.sfx("hit"), A.SR, SR)
    j = int(total * SR)
    mus[j:j + len(hit)] += hit[: n_all - j] * 1.4
    for e in tl:                                                 # drama hits on freeze frames and crash zooms
        s = e["s"]
        at = [e["t0"] + e["clip_d"]] if s.get("freeze") else []
        at += [e["t0"] + s.get("crash_at", 0.0)] if "crash" in s.get("fx", []) else []
        for a in at:
            j = int(a * SR)
            mus[j:j + len(hit)] += hit[: max(0, n_all - j)] * 1.8
    duck = 0.55 - 0.38 * np.clip(speech, 0, 1)
    out = dia * 1.0 + (mus * duck)[:, None]
    out = out[: int((total + end_card) * SR)]
    peak = np.percentile(np.abs(out), 99.9) + 1e-6
    out = np.tanh(out * (0.7 / peak) * 1.15) * 0.96
    fo = int(0.5 * SR)                                           # no click at the very end
    out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    wav = os.path.join(ep.raw, "mix_av.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())

    # picture
    os.makedirs(os.path.join(B.ROOT, "out"), exist_ok=True)
    dst = os.path.join(B.ROOT, "out", ep.name.replace(".", "-").replace("_", "-") + ("-clean" if clean else "") + ".mp4")
    enc = [B.FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{B.W}x{B.H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-shortest",
           "-c:v", "h264_nvenc", "-preset", "p6", "-cq", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst]
    proc = subprocess.Popen(enc, stdin=subprocess.PIPE)
    rng = np.random.default_rng(3)
    lb = getattr(ep.m, "LETTERBOX", None)
    for e in tl:
        s, fxs = e["s"], e["s"].get("fx", [])
        n = int(round(e["dur"] * FPS))
        cd = e.get("clip_d", e["dur"])
        subs = sub_times(s, e["words"], cd, getattr(ep.m, "LANG", "en"))
        overlay = getattr(ep.m, "OVERLAY", None)          # per-series picture overlay (e.g. intime's head clocks)
        head = int(round(s["trim"][0] * FPS)) if s.get("trim") else 0
        if not s.get("card"):
            e["frames"] = clip_frames(ep.clip_of(s), w=B.W, h=B.H, letterbox=lb)
            if s.get("trim"):
                e["frames"] = e["frames"][int(round(s["trim"][0] * FPS)):]
        for i in range(n):
            tt = i / FPS
            if s.get("card"):
                fr = B.card_frame(s["card"], k=tt / e["dur"])
            else:
                fr = e["frames"][min(i, int(cd * FPS) - 1, len(e["frames"]) - 1)]
                if "push" in fxs:
                    fr = fx.push(fr, min(1.0, tt / cd), s.get("push_amt", 0.08), s.get("push_to", (0.5, 0.42)))
                if "crash" in fxs:
                    fr = fx.crash(fr, tt, s.get("crash_at", 0.0), s.get("crash_amt", 0.22), s.get("crash_to", (0.5, 0.40)))
                if "shake" in fxs:
                    dx, dy = rng.integers(-10, 11, 2)
                    fr = np.roll(np.roll(fr, dy, 0), dx, 1)
                fr = fx.flashback(fr, tt, rng) if "flashback" in fxs else B.grade(fr, rng)
                if s.get("freeze") and tt >= cd:
                    fr = fx.freeze_look(fr, (tt - cd) / fx.FREEZE)
                fr = fx.letterbox(fr, lb)
            img = Image.fromarray(fr)
            if overlay and not s.get("card"):
                # src = frame index in the untrimmed clip (head tracks are per clip frame); g = time in the episode
                src = min(i, int(cd * FPS) - 1, len(e["frames"]) - 1) + head
                overlay(img, s, tt, cd, src, e["t0"] + tt)
            if s.get("lower3"):
                fx.lower3(img, *s["lower3"], **({"box": s["lower3_box"]} if s.get("lower3_box") else {}))
            if s.get("freeze") and tt >= cd:
                fx.name_card(img, *s["freeze"], (tt - cd) / fx.FREEZE)
            if "hud" in fxs:
                B.hud(img, tt / e["dur"], ["POWER LEVEL: 4", "CLASS: FRY COOK", "THREAT: NONE"])
            if "hud4" in fxs and tt > 0.4:
                B.hud(img, tt / e["dur"], ["POWER LEVEL: 4", "CLASS: FORMER BILLIONAIRE", "THREAT: NONE"], color=(80, 255, 140))
            if "hud_up" in fxs:
                B.hud(img, tt / e["dur"], [], color=(255, 70, 60), climb=True)
            if "title" in fxs and tt > 1.0:
                k = min(1, (tt - 1.0) / 0.8) * min(1, max(0, (e["dur"] - tt) / 0.6))
                ov = Image.new("RGBA", (B.W, B.H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                d.text((B.W // 2, B.H // 2 - 30), ep.m.TITLE, font=B.font(B.FONT_TITLE, 170), fill=(255, 205, 60, int(255 * k)),
                       anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, int(255 * k)))
                d.text((B.W // 2, B.H // 2 + 95), ep.m.EP, font=B.font(B.FONT_SERIF, 46), fill=(255, 255, 255, int(255 * k)),
                       anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, int(200 * k)))
                img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            if s.get("th") and tt > 0.25:                       # mockumentary talking-head lower third
                fx.th_lower(img, *s["th"], min(1.0, (tt - 0.25) / 0.3))
            if s.get("pow") and tt >= s["pow"][1]:              # comic-book burst
                fx.pow(img, s["pow"][0], min(1.0, (tt - s["pow"][1]) / 0.12))
            if s.get("hook"):
                fx.hook(img, s["hook"], tt, e["dur"])
            for a, b, text in ([] if clean or not getattr(ep.m, "SUBTITLES", True) else subs):
                if a <= tt < b:
                    if B.H > B.W:
                        B.subtitle(img, text, y=int(B.H * 0.80))
                    else:
                        B.subtitle(img, text, y=B.H - 36 if lb else (B.H - 24 if s.get("lower3") else None))  # clear of the TV banner
            if "end" in fxs and tt > e["dur"] - 1.4:
                d = ImageDraw.Draw(img)
                d.text((B.W - 90, B.H - 170), "TO BE CONTINUED...", font=B.font(B.FONT_TITLE, 84), fill=(255, 205, 60),
                       anchor="rs", stroke_width=5, stroke_fill=(0, 0, 0))
            proc.stdin.write(np.asarray(img).tobytes())
        e["frames"] = None
        print(f"  cut {s['id']}  {e['dur']:.1f}s  @{e['t0']:.0f}s", flush=True)
    end_frame = getattr(ep.m, "END_FRAME", None)                  # a series can draw its own end card
    for i in range(int(end_card * FPS)):
        k = i / (end_card * FPS)
        fr = end_frame(k) if end_frame else B.card_frame(ep.m.NEXT, ep.m.NEXT_SUB, k=k)
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    proc.wait()
    print(f"DONE {dst}  {total + end_card:.1f}s")
    return dst
