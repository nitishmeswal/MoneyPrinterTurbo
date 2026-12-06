"""VOICE: make the new character sound like himself. Only the old actor's lines change; the other actor, music,
effects and room sound stay the original.

    C:\\AI\\selfcast-env\\Scripts\\python.exe discfilm/engine/audio.py <project> [--who]

(run with selfcast-env: Chatterbox VC + faster-whisper + demucs live there; it uses the CPU so it never fights the
GPU renders)
1. film dialogue sits in the 5.1 centre channel: demucs splits it into voice / rest
2. faster-whisper finds the lines; Chatterbox's speaker encoder sorts them into two voices; the hero's voice is the
   one heard most during the hero's close-ups (cfg "hero_closeups") vs the other actor's (cfg "other_closeups")
3. the hero's lines -> Chatterbox voice conversion into the cast voice (same timing, so the lip-sync holds),
   stretched to the exact length, loudness matched, a little of the room's reverb
4. centre = rest + new voice; other channels untouched -> audio_<cast>.flac (pack.py uses it when it exists)
--who prints the line/speaker table only (to check the assignment).
"""
import json
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(r"C:\AI\discfilm-raw")
KAI_CLIPS = [r"C:\AI\realdrama-raw\powerlevel4-ep02\clips\s0%d.mp4" % i for i in (81, 56, 98, 96)]


def ff_audio(src, out, sr, extra=()):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), *extra, "-ar", str(sr), str(out)], check=True)


def demucs_split(wav, sr):
    """-> (vocals, rest) mono at sr, CPU."""
    import torch
    from demucs.apply import apply_model
    from demucs.pretrained import get_model
    model = get_model("htdemucs").eval()
    x = librosa.resample(wav, orig_sr=sr, target_sr=model.samplerate) if sr != model.samplerate else wav
    t = torch.tensor(np.stack([x, x]), dtype=torch.float32)[None]
    with torch.no_grad():
        out = apply_model(model, t, device="cpu", shifts=1, split=True, overlap=0.25, progress=False)[0]
    voc = out[model.sources.index("vocals")].mean(0).numpy()
    voc = librosa.resample(voc, orig_sr=model.samplerate, target_sr=sr) if sr != model.samplerate else voc
    voc = voc[:len(wav)] if len(voc) >= len(wav) else np.pad(voc, (0, len(wav) - len(voc)))
    return voc, wav - voc


def kai_reference(path):
    if path.exists():
        return path
    parts = []
    for c in KAI_CLIPS:
        tmp = path.with_suffix(".tmp.wav")
        ff_audio(c, tmp, 44100, ["-ac", "1"])
        w, _ = librosa.load(tmp, sr=44100)
        v, _ = demucs_split(w, 44100)
        iv = librosa.effects.split(v, top_db=30)
        if len(iv):
            parts.append(v[iv[0][0]:iv[-1][1]])
            parts.append(np.zeros(int(0.25 * 44100)))
        tmp.unlink()
    ref = np.concatenate(parts)
    ref = ref / (np.abs(ref).max() + 1e-6) * 0.9
    sf.write(path, ref, 44100)
    return path


def frame_spans(m, shots):
    by = {s["id"]: s for s in m["shots"]}
    return [(by[s]["f0"] / m["fps"], by[s]["f1"] / m["fps"]) for s in shots if s in by]


def overlap(a0, a1, spans):
    return sum(max(0, min(a1, b1) - max(a0, b0)) for b0, b1 in spans)


def room_verb(x, sr, mix=0.12):
    """A short, soft early-reflection tail so the converted (dry) voice sits in the room."""
    n = int(0.18 * sr)
    rng = np.random.default_rng(3)
    ir = rng.normal(0, 1, n) * np.exp(-np.linspace(0, 6, n))
    ir[0] = 0
    ir /= np.abs(ir).sum()
    wet = np.convolve(x, ir)[:len(x)]
    return x * (1 - mix) + wet * mix * 4


def main():
    name = sys.argv[1]
    who_only = "--who" in sys.argv
    cfg = json.loads((ROOT / "projects" / f"{name}.json").read_text())
    m = json.loads((RAW / name / "manifest.json").read_text())
    d = RAW / name
    work = d / "voice"
    work.mkdir(exist_ok=True)
    sr = 48000

    # 1. centre channel -> voice / rest
    six, fsr = sf.read(d / "audio.flac", dtype="float32", always_2d=True)    # 5.1: FL FR FC LFE BL BR
    assert fsr == sr and six.shape[1] == 6, (fsr, six.shape)
    if not (work / "c_voice.wav").exists():
        voc, rest = demucs_split(six[:, 2].copy(), sr)
        sf.write(work / "c_voice.wav", voc, sr)
        sf.write(work / "c_rest.wav", rest, sr)
    voc, _ = librosa.load(work / "c_voice.wav", sr=sr)
    rest, _ = librosa.load(work / "c_rest.wav", sr=sr)

    # 2. lines + who says them
    from faster_whisper import WhisperModel
    wm = WhisperModel("small.en", device="cpu", compute_type="int8")
    v16 = librosa.resample(voc, orig_sr=sr, target_sr=16000).astype(np.float32)
    raw_segs, _ = wm.transcribe(v16, vad_filter=True, word_timestamps=True)   # array: this env's PyAV breaks file input
    # Whisper's segments are coarse and often hold BOTH actors: split at word-level pauses into single-voice utterances
    segs, cur = [], []
    for s in raw_segs:
        for w in s.words:
            if cur and (w.start - cur[-1].end > 0.28):
                segs.append(cur)
                cur = []
            cur.append(w)
        if cur:
            segs.append(cur)
            cur = []
    segs = [(ws[0].start, ws[-1].end, "".join(w.word for w in ws).strip()) for ws in segs]
    segs = [s for s in segs if s[1] - s[0] > 0.25]
    from chatterbox.models.voice_encoder import VoiceEncoder
    ve = VoiceEncoder()
    import torch
    from huggingface_hub import hf_hub_download
    ve.load_state_dict(torch.load(hf_hub_download("ResembleAI/chatterbox", "ve.pt"), map_location="cpu"))
    ve.eval()
    embs = ve.embeds_from_wavs([v16[int(a * 16000):int(b * 16000)] for a, b, _ in segs], sample_rate=16000)
    embs = embs / np.linalg.norm(embs, axis=1, keepdims=True)
    # 2-means on cosine, started from the two most different lines
    sim = embs @ embs.T
    i0, i1 = np.unravel_index(sim.argmin(), sim.shape)
    cen = embs[[i0, i1]]
    for _ in range(20):
        lab = (embs @ cen.T).argmax(1)
        cen = np.stack([embs[lab == k].mean(0) if (lab == k).any() else cen[k] for k in range(2)])
        cen /= np.linalg.norm(cen, axis=1, keepdims=True)
    hero_sp, other_sp = frame_spans(m, cfg.get("hero_closeups", [])), frame_spans(m, cfg.get("other_closeups", []))
    score = [sum(overlap(a, b, hero_sp) - overlap(a, b, other_sp) for (a, b, _), l in zip(segs, lab) if l == k) for k in range(2)]
    hero = int(np.argmax(score))
    table = [{"t0": round(a, 2), "t1": round(b, 2), "hero": bool(l == hero), "text": t} for (a, b, t), l in zip(segs, lab)]
    # Two similar male voices + many 1-2 word lines: the voice clustering is not trustworthy, so the project can list
    # the hero's lines by start time after reading the transcript (--who). Then the list decides, not the clustering.
    if "voice_hero_at" in cfg:
        for r in table:
            r["hero"] = False
        for t in (float(x) for x in cfg["voice_hero_at"]):         # each listed time marks ONLY its nearest line
            r = min(table, key=lambda r: abs(r["t0"] - t))         # (a 0.35 s window also caught "It would be..."
            if abs(r["t0"] - t) < 0.35:                            #  starting 0.26 s after the hero's "Right.")
                r["hero"] = True
    for a, b in cfg.get("voice_hero_extra", []):          # hero words Whisper missed entirely
        table.append({"t0": a, "t1": b, "hero": True, "text": "(untranscribed)"})
    table.sort(key=lambda r: r["t0"])
    (work / "lines.json").write_text(json.dumps(table, indent=1))
    for r in table:
        print(f"{r['t0']:7.2f}-{r['t1']:7.2f} {'KAI ' if r['hero'] else 'prof'} {r['text']}")
    print("cluster scores", [round(s, 1) for s in score])
    if who_only:
        return

    # 3. convert the hero's lines
    import torch
    from chatterbox.vc import ChatterboxVC
    ref = kai_reference(RAW / "cast" / f"{cfg['cast']}_voice.wav")
    vc = ChatterboxVC.from_pretrained("cpu")
    vc.set_target_voice(str(ref))
    new = voc.copy()
    pad = 0.12
    for r in table:
        if not r["hero"]:
            continue
        a, b = max(0, r["t0"] - pad), min(len(voc) / sr, r["t1"] + pad)
        ia, ib = int(a * sr), int(b * sr)
        piece = voc[ia:ib]
        sf.write(work / "seg.wav", piece, sr)
        out = vc.generate(str(work / "seg.wav")).squeeze(0).numpy()
        out = librosa.resample(out, orig_sr=vc.sr, target_sr=sr)
        if abs(len(out) - len(piece)) > sr * 0.01:                  # exact length = lips stay in sync
            out = librosa.effects.time_stretch(out, rate=len(out) / len(piece))
        out = out[:len(piece)] if len(out) >= len(piece) else np.pad(out, (0, len(piece) - len(out)))
        rms_in, rms_out = np.sqrt((piece ** 2).mean()) + 1e-6, np.sqrt((out ** 2).mean()) + 1e-6
        out = room_verb(out * (rms_in / rms_out), sr)
        fade = np.ones(len(piece))
        k = min(int(0.03 * sr), len(piece) // 4)
        fade[:k], fade[-k:] = np.linspace(0, 1, k), np.linspace(1, 0, k)
        new[ia:ib] = new[ia:ib] * (1 - fade) + out * fade
        print("converted", r["t0"], r["text"][:50], flush=True)
    torch.cuda.empty_cache() if torch.cuda.is_available() else None

    # 4. rebuild the 5.1 with the new centre
    centre = rest + new
    sf.write(work / "c_new.wav", centre, sr)
    out6 = six.copy()
    out6[:, 2] = centre[:len(out6)] if len(centre) >= len(out6) else np.pad(centre, (0, len(out6) - len(centre)))
    outp = d / f"audio_{cfg['cast']}.flac"
    sf.write(outp, out6, sr, format="FLAC")
    print("->", outp)


if __name__ == "__main__":
    main()
