"""QC for audio.py: are the converted lines still the same words, and do they sound like the cast voice now?
selfcast-env:  python discfilm/tools/voice_qc.py <project>"""
import json
import sys
from pathlib import Path

import librosa
import numpy as np
import torch
from faster_whisper import WhisperModel
from huggingface_hub import hf_hub_download
from chatterbox.models.voice_encoder import VoiceEncoder

name = sys.argv[1]
d = Path(r"C:\AI\discfilm-raw") / name
lines = [r for r in json.loads((d / "voice" / "lines.json").read_text()) if r["hero"] and r["t1"] - r["t0"] > 0.8]
old, _ = librosa.load(d / "voice" / "c_voice.wav", sr=16000)
new, _ = librosa.load(d / "voice" / "c_new.wav", sr=16000)
kai, _ = librosa.load(Path(r"C:\AI\discfilm-raw\cast") / "kai_voice.wav", sr=16000)
ve = VoiceEncoder()
ve.load_state_dict(torch.load(hf_hub_download("ResembleAI/chatterbox", "ve.pt"), map_location="cpu"))
ve.eval()
cut = lambda w, r: w[int(r["t0"] * 16000):int(r["t1"] * 16000)]
e_kai = ve.embeds_from_wavs([kai], sample_rate=16000, as_spk=True)
e_old = ve.embeds_from_wavs([cut(old, r) for r in lines], sample_rate=16000)
e_new = ve.embeds_from_wavs([cut(new, r) for r in lines], sample_rate=16000)
nrm = lambda e: e / np.linalg.norm(e, axis=-1, keepdims=True)
s_old, s_new = nrm(e_old) @ nrm(e_kai).T, nrm(e_new) @ nrm(e_kai).T
wm = WhisperModel("small.en", device="cpu", compute_type="int8")
ok = 0
for r, a, b in zip(lines, s_old.ravel(), s_new.ravel()):
    seg, _ = wm.transcribe(cut(new, r).astype(np.float32))
    heard = " ".join(s.text.strip() for s in seg)
    wa, wb = set(r["text"].lower().split()), set(heard.lower().split())
    match = len(wa & wb) / max(1, len(wa))
    ok += match >= 0.6
    print(f"{r['t0']:6.1f} kai-likeness {a:.2f}->{b:.2f} words {match:.0%} | {r['text'][:40]} | heard: {heard[:40]}")
print(f"mean kai-likeness {s_old.mean():.2f} -> {s_new.mean():.2f}; lines intelligible {ok}/{len(lines)}")
