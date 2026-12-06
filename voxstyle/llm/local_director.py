"""Experiment: a local uncensored 9B model (DeepSeek-V4-Pro distilled into Qwen3.5-9B, heretic, GGUF via Ollama)
takes the two jobs Claude does in voxstyle - writer (script.json) and director (film.py) - with no Claude in the loop.

.venv\\Scripts\\python.exe voxstyle\\llm\\local_director.py <film_dir> [write|direct|all] [--gpu]

The engine stages (edge-tts VO, render, score, mux) are plain code and run unchanged. Every prompt, answer, error
and timing goes to <film_dir>/llm_log/.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ENGINE = os.path.join(ROOT, "voxstyle", "engine")
PY = os.path.join(ROOT, ".venv", "Scripts", "python.exe")
MODEL = os.environ.get("LOCAL_MODEL", "dsv4-qwen35-9b-heretic")
OLLAMA = "http://127.0.0.1:11434/api/chat"
LEAD, TAIL = 0.25, 0.32

FACTS = """FLAYEL: "Your AI tools forget. Flayel remembers."
- A memory layer for people who build with AI: solo builders, indie hackers, founders.
- Problem: Claude, ChatGPT, Cursor and Gemini start every chat knowing nothing about your project, so you re-explain your vision, stack, decisions and progress again and again. Projects die quietly between sessions.
- Project Brain: structured memory in up to six buckets: Vision, Architecture, Progress, Decisions, User Feedback, Monetization.
- One click copies a context block formatted for Claude, ChatGPT, Cursor or Gemini.
- The bird, a Chrome extension: on ChatGPT, Claude, Gemini or Cursor press Ctrl+Shift+S to inject your project context into the prompt box. It also captures a finished AI chat back into your brain with secrets redacted, jots a thought or a paper ship (decided but not built yet) from any page, and saves pages for later. It only acts when you click.
- Ship Score: a 0-100 momentum number calculated from what you actually did, never an AI guess.
- The Crown (Pro plan): Flayel reads your memory and answers like a cofounder: remarks, missed potential, this week's todos.
- Free plan to start. Your data stays in your account; export or delete it anytime.
- The website is flayel.com (always this exact domain)."""

ASSETS = """PICTURES YOU MAY USE (nothing else exists; never invent other files):
cutouts (transparent PNG, use with cut(name, height=...)):
  bird          - the Flayel bird: a silver bird mark in flight (the brand mascot)
screenshots (2880x1800 real product screens, use with shot(name, width=...), a torn-edge taped photo print):
  landing_hero  - flayel.com landing page: big headline "Your AI tools forget. Flayel remembers.", the bird, FLAYEL wordmark
  blank_ai      - an AI chat app open with an empty prompt box: the AI knows nothing about your project
  injected      - the same AI chat after the bird injected the project context into the prompt box (vision, last session, blocker, next action, Ship Score 74)
  brain         - the Project Brain screen: six coloured buckets (Vision, Architecture, Progress, Decisions, User Feedback, Monetization), the Decisions bucket open ("Email first. WhatsApp after 100 paying users.")
  tasks         - Tasks & week screen: todo list with priorities, Ship Score 74 "Strong momentum" in the sidebar
  crown         - the Crown screen: Flayel answers like a cofounder from your memory
  voice         - flayel.com onboarding: "speak your project", notes filled in live from your voice
plus anything typeset: labels, stamps, typewriter cards, rings, arrows, bars, highlights, tape (see look.py)."""


# ------------------------------------------------------------------ ollama
def chat(messages, log_name, film, num_predict=12000, gpu=False, temperature=0.6):
    body = {"model": MODEL, "messages": messages, "stream": True, "think": False,
            "options": {"num_ctx": 40960, "num_predict": num_predict, "temperature": temperature, "top_p": 0.95,
                        "num_gpu": 99 if gpu else 0}}
    log_dir = os.path.join(film, "llm_log")
    partial = os.path.join(log_dir, log_name + ".partial.txt")
    t0 = time.time()
    out, stats = [], {}

    def go(b):
        req = urllib.request.Request(OLLAMA, json.dumps(b).encode(), {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=7200) as r, open(partial, "w", encoding="utf-8") as pf:
            for line in r:
                if not line.strip():
                    continue
                ev = json.loads(line)
                piece = ev.get("message", {}).get("content", "")
                out.append(piece)
                pf.write(piece)
                pf.flush()
                if ev.get("done"):
                    stats.update({k: ev.get(k) for k in ("prompt_eval_count", "prompt_eval_duration", "eval_count",
                                                         "eval_duration", "total_duration", "done_reason")})
    try:
        go(body)
    except urllib.error.HTTPError as e:            # model template without thinking support: drop the flag
        if e.code == 400 and "think" in e.read().decode(errors="ignore"):
            body.pop("think")
            out.clear()
            go(body)
        else:
            raise
    text = "".join(out)
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    s = {"wall_s": round(time.time() - t0, 1), "prompt_tokens": stats.get("prompt_eval_count"),
         "out_tokens": stats.get("eval_count"), "done_reason": stats.get("done_reason"),
         "prompt_tok_s": round(stats["prompt_eval_count"] / (stats["prompt_eval_duration"] / 1e9), 1)
         if stats.get("prompt_eval_duration") else None,
         "gen_tok_s": round(stats["eval_count"] / (stats["eval_duration"] / 1e9), 2) if stats.get("eval_duration") else None}
    with open(os.path.join(log_dir, log_name + ".json"), "w", encoding="utf-8") as fh:
        json.dump({"stats": s, "messages": messages, "answer": text}, fh, indent=1, ensure_ascii=False)
    os.replace(partial, os.path.join(log_dir, log_name + ".answer.txt"))
    print(f"[{log_name}] {s}", flush=True)
    return text, s


# ------------------------------------------------------------------ stage 1: writer -> script.json
WRITER_SYS = f"""You are the head writer of a Vox-style explainer channel. You write narration for a 16:9 paper-collage
explainer video (cream paper, halftone print cutouts, washi tape, typewriter labels, rubber stamps, one red accent).

Vox beat grammar, in order:
1. cold open: one strange, concrete, specific hook that makes the viewer ask "wait, what?"
2. "To understand X, you have to go back to..." (or a similar turn into the background)
3. escalation: the problem grows, with concrete images and numbers that are TRUE
4. the turn: Flayel enters as the answer (this beat is where the bird appears)
5. how it works, one concrete mechanism per beat
6. complication / honest limit
7. a quotable reframe as the last line, then the domain flayel.com

The film is about the product Flayel. Use ONLY these facts. Never invent features, numbers, prices, customers,
quotes or stories about real people:
{FACTS}

{ASSETS}

Rules:
- 10 to 12 beats. Each beat's narration is 1-3 short spoken sentences. Total narration 150-210 words (about 80 seconds).
- Plain spoken English, no emojis, hashtags, markdown, stage directions or speaker labels. Do not state prices.
- Write numbers the way they should be spoken only if a word is clearer; otherwise digits are fine.
- The last beat ends with the words "flayel.com".
- Every beat's "visual" says exactly which of the listed pictures and typeset elements appear and what they do on
  which spoken words. Only use the listed pictures.
- Pick a fresh angle; do not just list features.

Answer with ONLY one JSON object, no prose before or after, in exactly this shape:
{{"title": "...", "series": "FLAYEL", "source": "flayel facts sheet", "format": "1920x1080, 30 fps, ~80 s",
 "style_seed": "...", "accent_color": "#E0442B", "voice": "en-US-AndrewMultilingualNeural", "rate": "+0%",
 "beats": [{{"id": 1, "narration": "...", "visual": "..."}}, ...]}}"""

EXAMPLE_SCRIPT = os.path.join(ROOT, "voxstyle", "films", "pl4-prenup", "script.json")


def extract_json(text):
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    raw = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    return json.loads(raw)


def check_script(s):
    errs = []
    beats = s.get("beats", [])
    if not 10 <= len(beats) <= 12:
        errs.append(f"{len(beats)} beats; need 10-12")
    words = sum(len(b.get("narration", "").split()) for b in beats)
    if not 140 <= words <= 225:
        errs.append(f"{words} narration words; need 150-210")
    for i, b in enumerate(beats):
        if b.get("id") != i + 1 or not b.get("narration") or not b.get("visual"):
            errs.append(f"beat {i + 1}: needs id={i + 1}, narration and visual")
    if beats and "flayel.com" not in beats[-1].get("narration", "").lower():
        errs.append("last beat must end with flayel.com")
    allt = " ".join(b.get("narration", "") for b in beats)
    if re.search(r"[$₹€£]|\bper month\b|\b\d+\s*(dollars|rupees)\b", allt, re.I):
        errs.append("states a price")
    for bad in re.findall(r"\b[\w-]+\.(?:ai|io|app|co)\b|\bflayel\.(?!com)\w+", allt, re.I):
        errs.append(f"wrong domain {bad}")
    return errs


def write(film, gpu):
    ex = open(EXAMPLE_SCRIPT, encoding="utf-8").read()
    msgs = [{"role": "system", "content": WRITER_SYS},
            {"role": "user", "content": "Here is a finished script from the same channel, for format and tone only "
             "(different show, do not copy its story):\n" + ex +
             "\n\nNow write the Flayel explainer. JSON only."}]
    for attempt in range(3):
        text, _ = chat(msgs, f"write_{attempt}", film, num_predict=6000, gpu=gpu, temperature=0.8)
        try:
            s = extract_json(text)
            errs = check_script(s)
        except Exception as e:  # noqa: BLE001
            s, errs = None, [f"not valid JSON: {e}"]
        print(f"writer attempt {attempt}: {errs or 'OK'}", flush=True)
        if not errs:
            json.dump(s, open(os.path.join(film, "script.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            return s
        msgs += [{"role": "assistant", "content": text},
                 {"role": "user", "content": "Fix these problems and answer with the full corrected JSON only:\n- " +
                  "\n- ".join(errs)}]
    raise SystemExit("writer failed after 3 attempts")


# ------------------------------------------------------------------ stage 2: director -> film.py
def beat_words(film, s):
    lines = []
    for b in s["beats"]:
        w = json.load(open(os.path.join(film, "audio", "vo", f"beat_{b['id']:02d}.words.json")))
        lines.append(f"beat {b['id']}: " + " ".join(x["w"] for x in w))
    return "\n".join(lines)


DIRECTOR_SYS = """You are the motion director and Python developer of a Vox-style paper-collage explainer engine.
A film is one Python file, film.py, whose build() returns an anim.Film. The engine renders it frame by frame.
You write the COMPLETE film.py for a new script, in the same structure and API as the reference film.

Hard rules:
- Output ONLY the full file in one ```python code block. No explanations.
- Keep the reference's Clock class, captions() function, LEAD/TAIL/END_CARD and the build() skeleton (backgrounds, vo,
  per-beat sections, f.end_beat(C.end(k)) after each beat, cams list, f.cam = anim.Camera(cams), captions(f, C)).
- Paths: HERE = folder of film.py. CUT = HERE/frames/cut, PROPS = HERE/frames/props, SHOTS = HERE/frames/shots.
  Cream background: L.paper_bg(os.path.join(PROPS, "paper_11.png")). There are NO episode stills: do not use RAW,
  still(), pearls() or state.json. Define:
      def cut(name, height=None, width=None, red=True, border=9):  (same as reference)
      def shot(name, width=900, seed=7):
          return L.photo_panel(Image.open(os.path.join(SHOTS, name + ".png")).convert("RGB"), width, seed=seed, keep_red=False)
- Only use the pictures listed below. Only call functions that exist in anim.py and look.py (source given).
- C.w(k, "word") / C.we(k, "word") only with words that appear in that beat's word list below (case and punctuation
  do not matter). Use n=2 for a second occurrence.
- Brand: a small Flayel bird badge (cut("bird", height=90) + label "FLAYEL") stays at the top-left in EVERY beat (add it
  per beat, since end_beat removes layers). The big bird cutout appears ONCE as a sting at the beat where Flayel enters.
- End card: "FLAYEL" big display type and a label "flayel.com".
- Every beat: 3-8 layers that move ON the narrator's words (slide/pop/stamp/drop/type/wipe/sweep), a typeset accent,
  and a slow camera push (cams.append((S(k), C.end(k), 1.0, 1.05, fx, fy))). Nothing may leave large empty areas.
  Keep everything inside 1920x1080 and above y=930 (captions live at the bottom).
- f.music must be a dict with ALL of these keys mapped to times (the score's sections; choose by mood):
  open (cold open), flash (background/history), romance (warm/human), law (rules/mechanism), run (one dramatic hard
  stop moment, a single time), wait (sad/slow), kai (upbeat reveal), wedding (busy), clauses (listing mechanism),
  cost (serious complication), chose (reflective), quote (final quote), end (= C.end_card), total (= C.total).
  The times must be increasing in that order of appearance where possible; every key must exist.
"""


def direct(film, gpu, max_fix=3):
    s = json.load(open(os.path.join(film, "script.json"), encoding="utf-8"))
    ref = open(os.path.join(ROOT, "voxstyle", "films", "pl4-prenup", "film.py"), encoding="utf-8").read()
    anim_src = open(os.path.join(ENGINE, "anim.py"), encoding="utf-8").read()
    look_src = open(os.path.join(ENGINE, "look.py"), encoding="utf-8").read()
    user = (f"=== engine/anim.py ===\n{anim_src}\n\n=== engine/look.py ===\n{look_src}\n\n"
            f"=== REFERENCE film.py (another show; copy its structure and craft, not its content) ===\n{ref}\n\n"
            f"=== {ASSETS}\n\n=== NEW script.json ===\n{json.dumps(s, indent=1, ensure_ascii=False)}\n\n"
            f"=== narrator word list per beat (exact words available for C.w) ===\n{beat_words(film, s)}\n\n"
            "Write the complete film.py for the NEW script now.")
    msgs = [{"role": "system", "content": DIRECTOR_SYS}, {"role": "user", "content": user}]
    durs = json.load(open(os.path.join(film, "audio", "vo_durations.json")))["beats"]
    t, times = 0.0, []
    for d in durs:
        times += [round(t + LEAD + d["duration"] * 0.35, 2), round(t + LEAD + d["duration"] * 0.9, 2)]
        t += LEAD + d["duration"] + TAIL
    times.append(round(t + 2.0, 2))
    for attempt in range(max_fix + 1):
        text, _ = chat(msgs, f"direct_{attempt}", film, num_predict=16000, gpu=gpu, temperature=0.4)
        m = re.search(r"```python\s*(.*?)```", text, re.S) or re.search(r"```python\s*(.*)$", text, re.S)
        code = m.group(1) if m else text
        open(os.path.join(film, "film.py"), "w", encoding="utf-8").write(code)
        open(os.path.join(film, "llm_log", f"film_{attempt}.py"), "w", encoding="utf-8").write(code)
        t0 = time.time()
        r = subprocess.run([PY, os.path.join(ENGINE, "render.py"), film, "preview", ",".join(map(str, times))],
                           capture_output=True, text=True, timeout=1800)
        err = (r.stdout + r.stderr)[-3000:]
        print(f"director attempt {attempt}: preview rc={r.returncode} in {time.time() - t0:.0f}s\n{err[-800:]}", flush=True)
        open(os.path.join(film, "llm_log", f"preview_{attempt}.txt"), "w", encoding="utf-8").write(err)
        if r.returncode == 0:
            return True
        msgs += [{"role": "assistant", "content": text},
                 {"role": "user", "content": "Rendering a preview of your film.py failed:\n```\n" + err +
                  "\n```\nFix the cause and answer with the COMPLETE corrected film.py in one ```python block."}]
    return False


def main():
    film = os.path.abspath(sys.argv[1])
    mode = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "all"
    gpu = "--gpu" in sys.argv
    os.makedirs(os.path.join(film, "llm_log"), exist_ok=True)
    if mode in ("write", "all"):
        write(film, gpu)
        subprocess.run([PY, os.path.join(ENGINE, "vo.py"), film], check=True)
    if mode in ("direct", "all"):
        ok = direct(film, gpu)
        print("DIRECTOR", "OK" if ok else "FAILED", flush=True)


if __name__ == "__main__":
    main()
