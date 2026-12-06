"""TOKEN BY TOKEN, day 19 (TRY IT): how AI agents actually work - the tool loop + MCP (Anthropic, Nov 2024).
The tool calls on screen are real ones from producing this series (2026-11-27): nvidia-smi read 'NVIDIA GeForce
RTX 5070, 12227 MiB'; curl of the GGUF; Get-FileHash SHA OK; ollama create; render.py."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import kit  # noqa: E402
from kit import ACCENT, INK, WHITE, Reel, box, chip, cut, label, mono, panel, stamp, terminal, text  # noqa: E402
import look as L  # noqa: E402

GREEN = (110, 210, 120)


def build():
    R = Reel(__file__)
    w, we, S = R.w, R.we, R.S

    # 1 HOOK: an LLM only writes text - so how does an agent code, search, click? one loop.
    k = 1
    R.beat(k, "ink")
    R.add(text("AN LLM CAN ONLY", 110, WHITE), 540, 440, 0, boil=0.2)
    R.add(text("WRITE TEXT", 160, ACCENT), 540, 580, 0, boil=0.2)
    for i, s in enumerate(["code", "search", "click"]):
        R.add(chip(s + "?", 54, INK, WHITE), 220 + i * 320, 820, w(k, s) - 0.05, enter="pop", dur_in=0.2)
    R.add(cut("robotarm", height=320), 540, 1010, w(k, "agent") - 0.1, enter="pop", dur_in=0.25)
    R.add(stamp("ONE SIMPLE LOOP", 60, rot=-6, color=WHITE), 540, 1275, w(k, "loop") - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.06, 540, 860))

    # 2 STEP 1: your goal + a list of tools
    k = 2
    R.beat(k, "kraft")
    R.chapter("STEP 1", "GOAL + TOOLS", S(k) + 0.02)
    term = R.add(terminal(940, 420, "what the model is given"), 540, 860, w(k, "goal") - 0.2, enter="drop", dur_in=0.2)
    R.typed("goal: \"check my GPU\"", -440, -130, w(k, "goal"), 0.6, size=34, color=WHITE, parent=term)
    for i, (s, cue) in enumerate([("tool: run_command", "command"), ("tool: read_file", "file"),
                                  ("tool: web_search", "web")]):
        R.typed(s, -440, -40 + i * 70, w(k, cue) - 0.3, 0.4, size=34, color=GREEN, parent=term)
    R.add(cut("toolbox", width=300), 880, 1220, w(k, "tools") - 0.1, enter="pop", dur_in=0.2, rot=4)
    R.end(k, (1.0, 1.05, 540, 860))

    # 3 STEP 2: it writes a tool call - "please run this"
    k = 3
    R.beat(k, "kraft")
    R.chapter("STEP 2", "A TOOL CALL", S(k) + 0.02)
    term = R.add(terminal(940, 300, "model output"), 540, 830, w(k, "tool") - 0.3, enter="drop", dur_in=0.2)
    R.typed("{ \"tool\": \"run_command\",\n  \"input\": \"nvidia-smi\" }", -440, -60, w(k, "tool"), 1.0, size=36,
            color=WHITE, parent=term)
    R.add(stamp("= \"PLEASE RUN THIS\"", 64, rot=-5), 540, 1130, w(k, "please") - 0.1, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    # 4 STEP 3: the app runs it, pastes the result back into the context window
    k = 4
    R.beat(k, "kraft")
    R.chapter("STEP 3", "APP RUNS IT", S(k) + 0.02)
    term = R.add(terminal(940, 260, "result (real, this PC)"), 540, 780, w(k, "runs") - 0.1, enter="drop", dur_in=0.2)
    R.typed("NVIDIA GeForce RTX 5070, 12227 MiB", -440, -20, w(k, "runs") + 0.1, 0.9, size=34, color=GREEN, parent=term)
    R.add(kit.arrow(100, -90, color=INK), 540, 990, w(k, "back") - 0.1, enter="wipe_down", dur_in=0.2)
    R.add(box(700, 150, "CONTEXT WINDOW", 60, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 540, 1170,
          w(k, "window") - 0.15, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 5 think -> act -> observe -> repeat until done
    k = 5
    R.beat(k)
    loop = [("THINK", "Think", 280, 640), ("ACT", "act", 800, 640), ("OBSERVE", "observe", 540, 960)]
    for name, cue, x, y in loop:
        R.add(box(360, 170, name, 80, kind="display", bg=ACCENT if name == "ACT" else WHITE,
                  fg=WHITE if name == "ACT" else INK, outline=ACCENT if name == "ACT" else INK), x, y, w(k, cue) - 0.1,
              enter="stamp", dur_in=0.18)
    R.add(kit.arrow(120, 0), 540, 640, w(k, "act") + 0.05, enter="wipe", dur_in=0.15)
    R.add(kit.arrow(110, 225), 720, 820, w(k, "observe") + 0.05, enter="fade", dur_in=0.15)
    R.add(kit.arrow(110, 135), 360, 820, w(k, "Repeat") - 0.05, enter="fade", dur_in=0.15)
    R.add(label("REPEAT UNTIL DONE", 40, WHITE, INK), 540, 1200, w(k, "Repeat"), enter="pop", dur_in=0.2)
    R.add(chip("reads the result", 34), 540, 470, w(k, "reads") - 0.05, enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 820))

    # 6 this series is proof: real tool calls, one at a time
    k = 6
    R.beat(k, "kraft")
    R.add(label("THIS SERIES IS PROOF", 40, WHITE, ACCENT), 540, 450, w(k, "proof") - 0.1, enter="pop", dur_in=0.2)
    term = R.add(terminal(980, 600, "the agent's tool calls (real)"), 540, 860, w(k, "agent") - 0.1, enter="drop",
                 dur_in=0.2)
    calls = [("> curl -L ... Q4_K_M.gguf   5.38 GB", "downloaded"), ("> Get-FileHash model.gguf   SHA OK", "checksum"),
             ("> local_director.py         4 tests", "tests"), ("> render.py video           20 reels", "rendered")]
    for i, (s, cue) in enumerate(calls):
        R.typed(s, -460, -200 + i * 100, w(k, cue) - 0.15, 0.55, size=30, color=GREEN if i % 2 else WHITE, parent=term)
    R.add(stamp("ONE TOOL CALL AT A TIME", 52, rot=-5), 540, 1250, w(k, "One") - 0.05, enter="stamp", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 860))

    # 7 MCP: a standard plug for tools - USB-C for AI
    k = 7
    R.beat(k)
    R.add(text("MCP", 220, ACCENT), 540, 500, w(k, "MCP") - 0.1, enter="stamp", dur_in=0.2)
    R.add(mono("Model Context Protocol · Anthropic · 2024", 26), 540, 640, w(k, "Model") , enter="fade", dur_in=0.2,
          sfx=False)
    for i, s in enumerate(["app", "app", "app"]):
        R.add(chip(s, 40), 200, 790 + i * 110, w(k, "app") - 0.1 + 0.08 * i, enter="pop", dur_in=0.15)
    R.add(box(220, 300, "MCP", 70, kind="display", bg=ACCENT, fg=WHITE, outline=ACCENT), 540, 900, w(k, "plug") - 0.1,
          enter="pop", dur_in=0.2)
    for i in range(3):
        R.add(chip("model", 40, WHITE, INK), 880, 790 + i * 110, w(k, "model", 2) - 0.1 + 0.08 * i, enter="pop",
              dur_in=0.15)
    R.add(kit.usbc_plug(400), 540, 1210, w(k, "USB-C") - 0.2, enter=("slide", "up"), dist=500, rot=-10)
    R.add(label("USB-C FOR AI", 36, WHITE, INK), 830, 1240, w(k, "USB-C"), enter="pop", dur_in=0.2)
    R.end(k, (1.0, 1.05, 540, 840))

    R.teaser(8, "baby", "THE FINALE: WHAT COMES AFTER LLMs", prop_h=380, rot=0)
    return R.finish(drops=[S(2), S(6)])


if __name__ == "__main__":
    print(len(build().layers))
