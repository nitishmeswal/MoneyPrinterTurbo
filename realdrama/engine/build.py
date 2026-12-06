"""realdrama episode builder.

  python realdrama/engine/build.py <series/ep module> stills      paint 2 candidates per shot + contact sheet
  python realdrama/engine/build.py <ep> pick s03=b s07=b           choose candidates (default a)
  python realdrama/engine/build.py <ep> reroll s03 s07             new seeds for these stills (and drop their clips)
  python realdrama/engine/build.py <ep> clips [s01 s02 ...]        Wan 2.2 image-to-video for every shot (skips done)
  python realdrama/engine/build.py <ep> cut                        voices + score + 1080p assembly -> realdrama/out
  python realdrama/engine/build.py <ep> all                        stills -> clips -> cut

ep is e.g. powerlevel4.ep01 (module under realdrama/series). Raw files: D:\\realdrama-raw\\<series>-<ep>.
"""

from __future__ import annotations

import importlib
import json
import os
import re
import subprocess
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "series"))
import comfy  # noqa: E402

W, H, FPS = 1920, 1080, 32
try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG = "ffmpeg"

FONT_SUB = r"C:\Windows\Fonts\arialbd.ttf"
FONT_TITLE = r"C:\Windows\Fonts\impact.ttf"
FONT_SERIF = r"C:\Windows\Fonts\georgiab.ttf"
FONT_MONO = r"C:\Windows\Fonts\consolab.ttf"


def font(p, s):
    return ImageFont.truetype(p, s)


# ------------------------------------------------------------------ episode + paths
def set_frame(w, h):
    """Output frame of the cut (default 1920x1080). Vertical shows (FRAME = (1080, 1920)) call this via Ep."""
    global W, H, VIG, yy, xx
    if (w, h) == (W, H):
        return
    W, H = w, h
    yy, xx = np.mgrid[0:H, 0:W]
    VIG = (1 - 0.35 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4)[..., None].astype(np.float32)
    import fx
    fx.W, fx.H = W, H


class Ep:
    def __init__(self, name):
        self.name = name
        self.m = importlib.import_module(name)
        if hasattr(self.m, "FRAME"):
            set_frame(*self.m.FRAME)
        # RAW_ROOT per show: stills/clips can live on D: (only model loading must be on the NVMe; 2026-11-30 C: was full)
        self.raw = os.path.join(getattr(self.m, "RAW_ROOT", r"C:\AI\realdrama-raw"), name.replace(".", "-"))
        self.stills = os.path.join(self.raw, "stills")
        self.clips = os.path.join(self.raw, "clips")
        for d in (self.stills, self.clips):
            os.makedirs(d, exist_ok=True)
        self.state_path = os.path.join(self.raw, "state.json")
        self.state = json.load(open(self.state_path)) if os.path.exists(self.state_path) else {"pick": {}, "reroll": {}}

    def save(self):
        json.dump(self.state, open(self.state_path, "w"), indent=1)

    def shots(self):
        return self.m.SHOTS

    def shot(self, sid):
        return next(s for s in self.m.SHOTS if s["id"] == sid)

    def prompt(self, s):
        """Names in CAPS are swapped for proper names; their full descriptions go into a cast/setting appendix,
        which a Qwen3-encoded model like Z-Image follows well and keeps faces consistent across shots."""
        p = s["still"]
        extra = []
        pn = getattr(self.m, "PROMPT_NAME", {})                 # costume tokens read as names (DEXTEROFFICE -> Dexter)
        for k, desc in self.m.CAST.items():
            if re.search(rf"\b{k}\b", p):
                p = re.sub(rf"\b{k}\b", pn.get(k, k.title()), p)
                extra.append(f"{pn.get(k, k.title())} is {desc}.")
        for k, desc in self.m.PLACES.items():
            if re.search(rf"\b{k}\b", p):
                p = re.sub(rf"\b{k}\b", "the " + k.lower(), p)
                extra.append(f"The {k.lower()}: {desc}.")
        return f"{p}. {' '.join(extra)} {self.m.LOOK}"

    # ---------------- LTX-2.5 native audio episodes (ENGINE = "ltx")
    @property
    def ltx(self):
        return getattr(self.m, "ENGINE", "wan") == "ltx"

    def seconds(self, s):
        """Clip length: explicit sec, or enough for the dialogue at a natural pace (LTX times speech as written)."""
        if s.get("sec"):
            return s["sec"]
        lines = s.get("lines", [])
        if not lines:
            return 5
        words = sum(len(t.split()) for _, t, _ in lines)
        return int(max(4, min(10, np.ceil(1.9 + words / 2.4 + 0.7 * (len(lines) - 1)))))

    # 12 GB VRAM budget measured 2026-11-22: 1280x704 x 7 s fits, 704x1280 x 8 s and 1280x704 x 9 s run out of memory
    PX_SEC = 1280 * 704 * 7

    def clip_size(self, secs):
        """Episode frame (ASPECT, default 1280x704); shrink in steps of 64 px until the clip fits the VRAM budget."""
        w, h = getattr(self.m, "ASPECT", (1280, 704))
        while w * h * secs > self.PX_SEC:
            w, h = w - 64, int(round(h * (w - 64) / w / 64)) * 64
        return dict(w=w, h=h)

    def still_size(self):
        return dict(zip("wh", getattr(self.m, "STILL_SIZE", (1408, 768))))

    def av_prompt(self, s):
        """One flowing present-tense paragraph per the LTX-2 prompting guide: action -> quoted dialogue with
        speaker tag, delivery and a fixed voice description -> sound design -> 'no music' -> look."""
        m = self.m
        used = set()

        def tag(k):
            if k in used:
                return m.TAG[k].split(",")[0]
            used.add(k)
            return m.TAG[k]

        act = re.sub(r"\b(" + "|".join(m.TAG) + r")\b", lambda mm: tag(mm.group(1)), s["act"])
        opening = getattr(m, "AV_OPENING", "A single continuous shot from a photorealistic live-action streaming drama, "
                                               "starting from the given first frame.")   # animated shows override the medium
        parts = [opening, act]
        speakers = []
        say = s.get("say")                      # optional spoken form per line (e.g. romanized Hindi); lines stay the script
        for i, (who, text, how) in enumerate(s.get("lines", [])):
            delivery = f" ({how})" if how else ""
            parts.append(f'{tag(who)} says{delivery}, in {m.VOICE[who]}: "{say[i] if say else text}"')
            if who not in speakers:
                speakers.append(who)
        snd = "; ".join(x for x in (m.AMBIENCE.get(s.get("place")), s.get("sound")) if x)
        off = set(getattr(m, "OFFSCREEN", ()))
        if speakers and all(w in off for w in speakers):
            talk = ("The voice is an off-screen voice-over, close and intimate on the microphone; "
                    "nobody on screen speaks, their mouths stay closed or still.")
        elif speakers:
            names = " and ".join(m.TAG[w].split(",")[0] for w in speakers)
            talk = f"Only {names} {'speaks' if len(speakers) == 1 else 'speak'}; clear dialogue in perfect lip sync."
        else:
            talk = "Nobody speaks."
        parts.append(f"Audio: {snd}. {talk} No music, no background score.")
        parts.append(self.realism(s))
        return " ".join(parts)

    def realism(self, s):
        """Fixes from the ep01 review (2026-11-22), phrased positively because the distilled model runs at cfg 1 and
        ignores the negative prompt: LTX invented cuts/new angles, re-drew faces and hair mid-shot (gold hair went
        black, Pham became another man), let strangers walk in, and over-acted quiet lines with big grins."""
        act = s.get("act", "").lower()
        out = []
        # v1 = the ep02 wording; kept so approved takes re-render identically (same prompt + seed = same motion).
        # v2 never names "tripod"/"camera": v1 made LTX draw a tripod in ep02 s019 + s063.
        v1 = s.get("realism", getattr(self.m, "REALISM", 2)) == 1
        if "camera" not in act:
            out.append("The camera stays on a tripod with only a barely perceptible handheld drift and holds this one "
                       "framing for the whole shot, one continuous take." if v1 else
                       "Locked-off static shot: the frame holds this one framing for the whole shot with only a barely "
                       "perceptible drift, one continuous take.")
        out.append(getattr(self.m, "KEEP_LINE", "Every person keeps exactly the same face, hairstyle, hair colour, clothes "
                                                "and props as in the first frame from the first frame to the last, and only "
                                                "the people already in the frame appear."))
        if s.get("lines") or any(k in s.get("act", "") for k in self.m.TAG):
            out.append(getattr(self.m, "ACTING", "Grounded, understated acting like a prestige drama: small natural "
                                                 "movements with real weight, subtle facial expressions, natural blinking and breathing."))
            if "at the camera" not in act and "into the camera" not in act:
                n = len(s.get("clocks", []))                   # people in frame, when the show records them
                if getattr(self.m, "GAZE_BY_COUNT", False) and n in (1, 2):
                    # intime 2026-12-01: "look at each other" in a ONE-person shot made LTX add a partner to look at
                    # (a second Mohan in e07 s006); "looks off to the side" then turned the whole watch head sideways
                    # (back of the head / head swaps, e03 s007 s008). A painted face looks by moving its eyes only.
                    # Opt-in so other shows' prompts stay byte-identical.
                    out.append("The watch head keeps facing the viewer the whole time; only the painted eyes on the "
                               "dial move." if n == 1 else
                               "Both watch heads keep facing the viewer the whole time; only the painted eyes on the "
                               "dials move.")
                else:
                    out.append("The actors look at each other or off-screen, never into the camera lens." if v1 else
                               "The actors look at each other or off to the side of the frame.")
        out.append(getattr(self.m, "REALISM_TAIL", "Real-world physics, natural skin texture, cinematic film look, clean picture."))
        return " ".join(out)

    def still_cand(self, sid, c):
        return os.path.join(self.stills, f"{sid}_{c}.png")

    def still_of(self, s, raw=False):
        """The picked candidate; its face-pass version (_f.png, stage_faces) when one exists."""
        sid = s.get("reuse", s["id"])
        p = self.still_cand(sid, self.state["pick"].get(sid, "a"))
        f = p[:-4] + "_f.png"
        return p if raw or not os.path.exists(f) else f

    # ---------------- identity (Qwen-Image-Edit face pass)
    def identity(self, tok):
        """Costume tokens share a face: KAITUX/HIRO -> KAI (IDENTITY map in the episode)."""
        return getattr(self.m, "IDENTITY", {}).get(tok, tok)

    def ref_path(self, tok):
        """REFS = {identity: "sNNN"} (this episode) or "other.ep:sNNN" (e.g. ep01's faces, so episodes match)."""
        r = getattr(self.m, "REFS", {}).get(self.identity(tok))
        if not r:
            return None, None
        crop = os.path.join(self.raw, "refs", self.identity(tok) + ".png")   # face-only crop (engine/facecrop.py)
        if os.path.exists(crop):
            return crop, (None if ":" in r else r)
        if ":" in r:
            other, sid = r.split(":")
            o = Ep(other)
            return o.still_of(o.shot(sid), raw=True), None
        return self.still_of(self.shot(r), raw=True), r

    def clip_of(self, s):
        return os.path.join(self.clips, f"{s['id']}.mp4")


# ------------------------------------------------------------------ stage: stills
def stage_stills(ep, only=None):
    t0 = time.time()
    n = 0
    for s in ep.shots():
        if "still" not in s or (only and s["id"] not in only):
            continue
        rr = ep.state["reroll"].get(s["id"], 0)
        for i, c in enumerate("ab"):
            out = ep.still_cand(s["id"], c)
            if os.path.exists(out):
                continue
            size = ep.still_size() if ep.ltx else {}
            comfy.still(ep.prompt(s), out, seed=1000 + i * 17 + rr * 101 + int(s["id"][1:]) * 7, **size)
            n += 1
            print(f"  still {s['id']}_{c}  ({(time.time() - t0) / n:.1f}s each)", flush=True)
    contact_sheet(ep)


def stage_faces(ep, only=None):
    """Qwen-Image-Edit-2511 face pass on the PICKED still of every shot: each cast member with a reference gets that
    reference's face (max 2 per shot), keeping pose, expression, clothes, light and framing. Fixes the ep01 problem of
    a slightly different Kai/Chloe/Bradley in every shot. Writes sNNN_x_f.png next to the still; clips use it."""
    pairs = []
    for s in ep.shots():
        if "still" not in s or (only and s["id"] not in only):
            continue
        p = ep.still_of(s, raw=True)
        f = p[:-4] + "_f.png"
        if os.path.exists(f) or not os.path.exists(p):
            continue
        toks = sorted({k for k in ep.m.CAST if re.search(rf"\b{k}\b", s["still"])}, key=lambda k: s["still"].find(k))
        refs = []
        for k in toks:
            rp, rsid = ep.ref_path(k)
            if rp and rsid != s["id"] and os.path.exists(rp) and len(refs) < 2:
                refs.append((k, rp))
        canvas = p
        if s.get("fix"):                                 # plain-language repair first (gibberish signs etc.)
            t0 = time.time()
            comfy.edit([p], s["fix"] + " Keep everything else in the image exactly the same. Photorealistic film still.",
                       f, seed=int(s["id"][1:]) * 13 + 1, size=Image.open(p).size)
            canvas = f
            print(f"  fix {s['id']}  {time.time() - t0:.0f}s", flush=True)
            if not refs:
                pairs.append((s["id"], p, f))
        if not refs:
            continue
        who = lambda k: ep.m.TAG.get(k, k).split(", ", 1)[-1]
        # only the facial features move across: the ep01 s069 test copied the reference's black hair onto gold-haired Kai
        lines = [f"Replace only the facial features (eyes, eyebrows, nose, mouth, jawline, skin) of {who(k)} in image 1 with "
                 f"those of the person in image {i + 2}; his or her hair stays exactly as it is in image 1, same colour and style."
                 for i, (k, _) in enumerate(refs)]
        refs_txt = " and ".join(f"image {i + 2}" for i in range(len(refs)))
        prompt = (" ".join(lines) + f" {refs_txt[0].upper() + refs_txt[1:]} {'is a face reference' if len(refs) == 1 else 'are face references'} "
                  "only: take nothing else from them. Keep everything else in image 1 exactly the same: the same people and "
                  "number of people, hair and hair colour, pose, head angle, facial expression, eye direction, clothes, "
                  "framing, lighting, colours, film grain and background. "
                  "Photorealistic film still.")
        t0 = time.time()
        im = Image.open(p)
        comfy.edit([canvas] + [rp for _, rp in refs], prompt, f, seed=int(s["id"][1:]) * 13 + 5, size=im.size)
        pairs.append((s["id"], p, f))
        print(f"  face {s['id']}  {'+'.join(k for k, _ in refs)}  {time.time() - t0:.0f}s", flush=True)
    if pairs:
        tw, th = 560, int(560 * Image.open(pairs[0][1]).size[1] / Image.open(pairs[0][1]).size[0])
        sheet = Image.new("RGB", (tw * 2 + 70, (th + 6) * len(pairs)), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for r, (sid, p, f) in enumerate(pairs):
            sheet.paste(Image.open(p).convert("RGB").resize((tw, th)), (70, r * (th + 6)))
            sheet.paste(Image.open(f).convert("RGB").resize((tw, th)), (70 + tw, r * (th + 6)))
            d.text((4, r * (th + 6) + 4), sid, fill=(255, 255, 0))
        sheet.save(os.path.join(ep.raw, "faces.jpg"), quality=82)
        print("faces sheet:", os.path.join(ep.raw, "faces.jpg"))


def contact_sheet(ep):
    ids = [s["id"] for s in ep.shots() if "still" in s]
    sw, sh = ep.still_size().values()
    tw, th = (480, 274) if sw >= sh else (300, int(300 * sh / sw))      # vertical shows keep their shape
    sheet = Image.new("RGB", (tw * 2 + 30, (th + 8) * len(ids)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for r, sid in enumerate(ids):
        for c, ch in enumerate("ab"):
            p = ep.still_cand(sid, ch)
            if os.path.exists(p):
                sheet.paste(Image.open(p).convert("RGB").resize((tw, th)), (30 + c * tw, r * (th + 8)))
        d.text((2, r * (th + 8) + 4), sid, fill=(255, 255, 0))
    path = os.path.join(ep.raw, "contact.jpg")
    sheet.save(path, quality=82)
    print("contact sheet:", path)


# ------------------------------------------------------------------ stage: clips
def stage_clips(ep, only=None):
    comfy.free()
    if ep.ltx:                                          # encode every prompt first, then free the 14.6 GB encoder
        todo = [s for s in ep.shots() if not s.get("card") and not (only and s["id"] not in only)
                and not os.path.exists(ep.clip_of(s))]
        t0 = time.time()
        comfy.encode(comfy.LTX_NEG)
        for s in todo:
            comfy.encode(ep.av_prompt(s))
        print(f"  encoded {len(todo)} prompts in {time.time() - t0:.0f}s", flush=True)
        if getattr(ep.m, "RESTART_AFTER_ENCODE", False) and todo:
            comfy.restart()             # /free leaves ~14 GB in RAM; the 18 GB DiT then crawls (intime 2026-11-30: 726 s vs 184 s)
        else:
            comfy.free()
    for s in ep.shots():
        if s.get("card") or (only and s["id"] not in only):
            continue
        out = ep.clip_of(s)
        if os.path.exists(out):
            continue
        t0 = time.time()
        if ep.ltx:
            seed = int(s["id"][1:]) * 31 + 977 * ep.state.get("reclip", {}).get(s["id"], 0)
            secs = ep.seconds(s)
            wh = ep.clip_size(secs)
            # 10 = sharper and less drift from the first frame than the template's 18 (2026-11-23 A/B: s060 drift 37 -> 27,
            # +7-12% sharpness, motion -4%); it changes the motion, so older episodes pin IMG_COMPRESSION = 18.
            comfy.LTX_IMG_COMPRESSION = getattr(ep.m, "IMG_COMPRESSION", 10)
            for attempt in range(3):            # restart and retry, then go shorter
                try:
                    comfy.av_clip(ep.still_of(s), ep.av_prompt(s), out, seconds=secs, seed=seed,
                                  img_strength=getattr(ep.m, "IMG_STRENGTH", 1.0), **wh)
                    break
                except RuntimeError as e:
                    low = str(e).lower()
                    if not any(k in low for k in ("vram", "out of memory", "read_file_slice", "not enough memory")) \
                            or attempt == 2:
                        raise
                    print(f"  {s['id']}: out of VRAM at {secs}s, freeing and retrying", flush=True)
                    comfy.restart()                           # a CUDA OOM leaves the server half-dead
                    if attempt == 1:
                        secs = max(4, secs - 1)
            print(f"  av clip {s['id']}  {secs}s of video in {time.time() - t0:.0f}s", flush=True)
            continue
        move = s["move"] + ", realistic natural motion, cinematic film look"
        comfy.clip(ep.still_of(s), move, out, frames=s.get("frames", 81), seed=int(s["id"][1:]) * 31 + 977 * ep.state.get("reclip", {}).get(s["id"], 0))
        print(f"  clip {s['id']}  {time.time() - t0:.0f}s", flush=True)


# ------------------------------------------------------------------ stage: cut (audio + assembly)
def read_frames(path):
    """Decode a clip to 1920x1080 uint8 frames at FPS."""
    p = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3)


def plan(ep, A):
    """Time every shot: long enough for its clip and its dialogue. Returns list of dicts with t0, dur, lines(t, x, text)."""
    tl, t = [], 0.0
    for s in ep.shots():
        lines = []
        lt = 0.3
        for who, text in s.get("lines", []):
            v = dict(ep.m.VOICES[who])
            x = A.voice(text, v)
            lines.append((lt, x, text, who))
            lt += len(x) / A.SR + 0.35
        clip_d = s.get("dur") or (s.get("frames", 81) - 1) / 16
        dur = max(clip_d, lt + 0.15) if lines else clip_d
        tl.append(dict(s=s, t0=t, dur=dur, clip_d=clip_d, lines=lines))
        t += dur
    return tl, t


def subtitle(img, text, y=None):
    """y = baseline of the last line (letterboxed episodes put it inside the bottom bar)."""
    d = ImageDraw.Draw(img)
    f = font(FONT_SUB, 46 if y else 54)
    base = y or H - 92
    rows = [text]
    if H > W:                                                     # vertical: greedy wrap, bigger type, as many lines as needed
        f = font(FONT_SUB, 58)
        rows, cur = [], ""
        for w_ in text.split():
            if cur and d.textlength(cur + " " + w_, font=f) > W - 150:
                rows.append(cur)
                cur = w_
            else:
                cur = (cur + " " + w_).strip()
        rows.append(cur)
    elif d.textlength(text, font=f) > W - 200:                   # too wide: two balanced lines
        ws = text.split()
        cut = min(range(1, len(ws)), key=lambda i: abs(d.textlength(" ".join(ws[:i]), font=f) - d.textlength(" ".join(ws[i:]), font=f)))
        rows = [" ".join(ws[:cut]), " ".join(ws[cut:])]
    for k, row in enumerate(reversed(rows)):
        d.text((W // 2, base - int(f.size * 1.22) * k), row, font=f, fill=(255, 255, 255), anchor="ms", stroke_width=5, stroke_fill=(0, 0, 0))


def hud(img, k, final_text, color=(80, 255, 140), climb=False):
    """Smart-glasses scan overlay. k = 0..1 progress."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    tint = Image.new("RGBA", (W, H), color + (38,))
    ov = Image.alpha_composite(ov, tint)
    d = ImageDraw.Draw(ov)
    c = color + (230,)
    L = 70
    for (x, y, sx, sy) in ((120, 110, 1, 1), (W - 120, 110, -1, 1), (120, H - 110, 1, -1), (W - 120, H - 110, -1, -1)):
        d.line([(x, y), (x + L * sx, y)], fill=c, width=5)
        d.line([(x, y), (x, y + L * sy)], fill=c, width=5)
    cx, cy = W // 2, int(H * 0.42)
    r = 150 + 20 * np.sin(k * 12)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c, width=3)
    d.line([(cx - r - 40, cy), (cx - r + 30, cy)], fill=c, width=3)
    d.line([(cx + r - 30, cy), (cx + r + 40, cy)], fill=c, width=3)
    yscan = int(110 + (H - 220) * ((k * 2.2) % 1))
    d.line([(120, yscan), (W - 120, yscan)], fill=color + (120,), width=2)
    fm, fb = font(FONT_MONO, 34), font(FONT_MONO, 72)
    if climb:
        vals = [5, 18, 120, 500, 2200, 9000, 48000, 999999]
        v = vals[min(len(vals) - 1, int(k * len(vals) * 1.05))]
        txt = "ERROR" if k > 0.85 else f"POWER LEVEL: {v:,}"
        d.text((170, 150), "WARNING  WARNING  WARNING", font=fm, fill=c)
        d.text((170, H - 220), txt, font=fb, fill=c)
    else:
        d.text((170, 150), "SCANNING" + "." * (int(k * 12) % 4), font=fm, fill=c)
        if k > 0.35:
            for i, row in enumerate(final_text):
                if k > 0.35 + i * 0.12:
                    d.text((170, H - 330 + i * 80), row, font=fb if i == 0 else fm, fill=c)
    img.paste(Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB"))


def grade(fr, rng):
    """Cohesive look across clips: gentle S-curve, warm/teal split, vignette, grain."""
    x = fr.astype(np.float32) / 255
    x = x * x * (3 - 2 * x) * 0.35 + x * 0.65
    x[..., 0] *= 1.02
    x[..., 2] *= 0.98
    x *= VIG
    x += rng.normal(0, 0.012, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.35 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.4)[..., None].astype(np.float32)


def card_frame(text, sub=None, k=1.0):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    a = int(255 * min(1, k * 3))
    big = 96 if W > H else 82
    while d.textlength(text, font=font(FONT_SERIF, big)) > W - 80 and big > 30:
        big -= 4
    d.text((W // 2, H // 2), text, font=font(FONT_SERIF, big), fill=(a, a, a), anchor="mm")
    if sub:
        sz = 44
        while d.textlength(sub, font=font(FONT_SERIF, sz)) > W - 80 and sz > 20:
            sz -= 2
        d.text((W // 2, H // 2 + 100), sub, font=font(FONT_SERIF, sz), fill=(int(a * .7),) * 3, anchor="mm")
    return np.asarray(img)


def stage_cut(ep):
    import audio as A
    tl, total = plan(ep, A)
    end_card = 4.0
    total_all = total + end_card
    mix = A.Mix(total_all)
    mix.add("f", A.rain_bed(total_all), 0, 1.0)
    # music cues run until the next cue
    cues = [(e["t0"], e["s"]["music"]) for e in tl if e["s"].get("music")]
    for i, (t0, name) in enumerate(cues):
        t1 = cues[i + 1][0] if i + 1 < len(cues) else total_all
        mix.add("m", A.cue(name, t1 - t0 + 1.0), t0)
    for e in tl:
        for lt, x, text, who in e["lines"]:
            mix.add("v", x, e["t0"] + lt)
        for name, st in e["s"].get("sfx", []):
            mix.add("f", A.sfx(name), e["t0"] + st, 0.7)
    mix.add("f", A.sfx("hit"), total, 0.9)
    wav = os.path.join(ep.raw, "mix.wav")
    mix.write(wav, total_all)

    out_dir = os.path.join(ROOT, "out")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, ep.name.replace(".", "-") + ".mp4")
    enc = [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", wav, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    vcodec = ["-c:v", "h264_nvenc", "-preset", "p6", "-cq", "19", "-pix_fmt", "yuv420p"]
    proc = subprocess.Popen(enc + vcodec + [out], stdin=subprocess.PIPE)
    rng = np.random.default_rng(3)
    for e in tl:
        s = e["s"]
        n = int(round(e["dur"] * FPS))
        if s.get("card"):
            frames = None
        else:
            frames = read_frames(ep.clip_of(s))
        fx = s.get("fx", [])
        subs = [(e2[0], e2[0] + len(e2[1]) / A.SR + 0.15, e2[2]) for e2 in e["lines"]]
        for i in range(n):
            t = i / FPS
            if frames is None:
                fr = card_frame(s["card"], k=t / e["dur"])
            else:
                # stretch up to 1.35x to cover dialogue, then hold the last frame
                speed = max(1 / 1.35, min(1.0, len(frames) / max(1, n)))
                j = min(len(frames) - 1, int(i * speed))
                fr = frames[j]
                if "shake" in fx:
                    dx, dy = rng.integers(-14, 15, 2)
                    fr = np.roll(np.roll(fr, dy, 0), dx, 1)
                fr = grade(fr, rng)
            img = Image.fromarray(fr)
            if "hud" in fx:
                hud(img, t / e["dur"], ["POWER LEVEL: 4", "CLASS: FRY COOK", "THREAT: NONE"])
            if "hud_up" in fx:
                hud(img, t / e["dur"], [], color=(255, 70, 60), climb=True)
            if "title" in fx and t > 0.6:
                k = min(1, (t - 0.6) / 0.6) * min(1, max(0, (e["dur"] - t) / 0.5))
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                d.text((W // 2, H // 2 - 30), ep.m.TITLE, font=font(FONT_TITLE, 170), fill=(255, 205, 60, int(255 * k)),
                       anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, int(255 * k)))
                d.text((W // 2, H // 2 + 95), ep.m.EP, font=font(FONT_SERIF, 46), fill=(255, 255, 255, int(255 * k)),
                       anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0, int(200 * k)))
                img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
            for a, b, text in subs:
                if a <= t < b:
                    subtitle(img, text)
            if "end" in fx and t > e["dur"] - 1.2:
                d = ImageDraw.Draw(img)
                d.text((W - 90, H - 170), "TO BE CONTINUED...", font=font(FONT_TITLE, 84), fill=(255, 205, 60), anchor="rs",
                       stroke_width=5, stroke_fill=(0, 0, 0))
            proc.stdin.write(np.asarray(img).tobytes())
        print(f"  cut {s['id']}  {e['dur']:.1f}s", flush=True)
    nxt = getattr(ep.m, "NEXT", "NEXT EPISODE")
    for i in range(int(end_card * FPS)):
        proc.stdin.write(card_frame(nxt, getattr(ep.m, "NEXT_SUB", None), k=i / (end_card * FPS)).tobytes())
    proc.stdin.close()
    proc.wait()
    print(f"DONE {out}  {total_all:.1f}s")
    return out


# ------------------------------------------------------------------ cli
def main():
    ep = Ep(sys.argv[1])
    cmd = sys.argv[2]
    rest = sys.argv[3:]
    if cmd == "stills":
        stage_stills(ep, rest or None)
    elif cmd == "sheet":
        contact_sheet(ep)
    elif cmd == "faces":                                # Qwen-Image-Edit face pass + `fix` repairs on picked stills
        stage_faces(ep, rest or None)
    elif cmd == "unface":                               # drop face-pass stills (and their clips) to redo or reject
        for sid in rest:
            s = ep.shot(sid)
            f = ep.still_of(s, raw=True)[:-4] + "_f.png"
            if os.path.exists(f):
                os.remove(f)
            for s2 in ep.shots():
                if s2.get("reuse", s2["id"]) == sid and os.path.exists(ep.clip_of(s2)):
                    os.remove(ep.clip_of(s2))
    elif cmd == "pick":
        for p in rest:
            k, v = p.split("=")
            ep.state["pick"][k] = v
        ep.save()
        for p in rest:                                  # the clip depends on the still: drop it
            sid = p.split("=")[0]
            for s in ep.shots():
                if s.get("reuse", s["id"]) == sid and os.path.exists(ep.clip_of(s)):
                    os.remove(ep.clip_of(s))
    elif cmd == "reroll":
        for sid in rest:
            ep.state["reroll"][sid] = ep.state["reroll"].get(sid, 0) + 1
            for c in "ab":
                for p in (ep.still_cand(sid, c), ep.still_cand(sid, c)[:-4] + "_f.png"):
                    if os.path.exists(p):
                        os.remove(p)
            for s in ep.shots():
                if s.get("reuse", s["id"]) == sid and os.path.exists(ep.clip_of(s)):
                    os.remove(ep.clip_of(s))
        ep.save()
    elif cmd == "reclip":
        ep.state.setdefault("reclip", {})
        for sid in rest:
            ep.state["reclip"][sid] = ep.state["reclip"].get(sid, 0) + 1
            if os.path.exists(ep.clip_of(ep.shot(sid))):
                os.remove(ep.clip_of(ep.shot(sid)))
        ep.save()
        stage_clips(ep, rest)                            # regenerate right away (it used to only delete)
    elif cmd == "clips":
        stage_clips(ep, rest or None)
    elif cmd == "check":                                # LTX episodes: Whisper vs script, per clip
        import avcut
        avcut.stage_check(avcut.B.Ep(sys.argv[1]), rest or None)
    elif cmd == "prompt":                               # print the LTX prompt of shots
        for sid in rest:
            print(sid, ep.seconds(ep.shot(sid)), "s\n", ep.av_prompt(ep.shot(sid)), "\n")
    elif cmd == "cut":
        if ep.ltx:
            import avcut
            avcut.stage_cut(avcut.B.Ep(sys.argv[1]), clean="--clean" in rest)   # --clean: no burned subtitles
        else:
            stage_cut(ep)
    elif cmd == "all":
        stage_stills(ep)
        stage_clips(ep)
        stage_cut(ep)


if __name__ == "__main__":
    main()
