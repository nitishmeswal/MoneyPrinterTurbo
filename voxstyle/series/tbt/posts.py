"""Write out/POSTING.md: the 20-day posting plan (file, length, caption, hashtags) for TOKEN BY TOKEN.

.venv\\Scripts\\python.exe voxstyle\\series\\tbt\\posts.py
"""
import json
import os
import subprocess

from bible import EPISODES, FORMATS, SERIES

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
BASE_TAGS = "#AI #LLM #LearnAI #ChatGPT #TechTok"
TOPIC = {1: "#HowAIWorks #Autocomplete", 2: "#Tokens #Tokenizer", 3: "#AITraining #RLHF", 4: "#Parameters #NeuralNetworks",
         5: "#ContextWindow #AIMemory", 6: "#Transformer #DeepLearning", 7: "#Attention #Transformers",
         8: "#GPU #Nvidia", 9: "#VRAM #LocalAI", 10: "#Quantization #GGUF", 11: "#Ollama #LocalLLM",
         12: "#Temperature #PromptEngineering", 13: "#Hallucination #RAG", 14: "#Uncensored #Abliteration",
         15: "#LocalLLM #OpenSource", 16: "#ReasoningModels #System2", 17: "#Distillation #DeepSeek",
         18: "#MixtureOfExperts #MoE", 19: "#AIAgents #MCP", 20: "#WorldModels #JEPA"}
LEVEL = {0: "basics", 1: "under the hood", 2: "control + hands-on", 3: "expert"}


KEEP = {"AI", "LLM", "LLMS", "GPU", "GPUS", "GB", "37", "671", "17", "5", "3", "60"}


def sentence(title):
    """'WHY AI CAN'T SPELL STRAWBERRY' -> 'Why AI can't spell strawberry' (acronyms kept)."""
    out = []
    for i, wd in enumerate(title.split()):
        core = wd.strip("?,.\"!")
        if core.upper() in KEEP:
            out.append(wd.replace(core, {"LLMS": "LLMs", "GPUS": "GPUs"}.get(core.upper(), core.upper())))
        else:
            out.append(wd.capitalize() if i == 0 else wd.lower())
    return " ".join(out)


def duration(p):
    ff = os.path.join(HERE, "..", "..", "..", ".venv", "Lib", "site-packages", "imageio_ffmpeg", "binaries",
                      "ffmpeg-win-x86_64-v7.1.exe")
    r = subprocess.run([ff, "-i", p], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "Duration:" in line:
            h, m, s = line.split("Duration:")[1].split(",")[0].strip().split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return None


def main():
    lines = [f"# {SERIES}: posting plan", "", "LLMs from zero to expert, one reel a day for 20 days. 1080x1920, loop-ready "
             "(the last frame dissolves into the first). Post in order; each end card teases the next day.", ""]
    for e in EPISODES:
        d = e["day"]
        f = os.path.join(OUT, f"token-by-token-day{d:02d}.mp4")
        dur = duration(f) if os.path.exists(f) else None
        nxt = next((x for x in EPISODES if x["day"] == d + 1), None)
        cap = (f"{e['beats'][0]}\n\nDay {d}/20 of {SERIES}: LLMs from zero to expert ({LEVEL[e['level']]}). "
               + (f"Tomorrow: {sentence(nxt['title'])}" if nxt else "That's the series. Start again from day 1.")
               + f"\n\n{BASE_TAGS} {TOPIC[d]}")
        lines += [f"## Day {d:02d}: {e['title']}", "",
                  f"- File: `out/token-by-token-day{d:02d}.mp4`" + (f" ({dur:.1f} s)" if dur else " (not built yet)"),
                  f"- Format: {FORMATS[e['fmt']]} · Level {e['level']} ({LEVEL[e['level']]})",
                  f"- Facts used: {e['facts']}", "", "Caption:", "", "```", cap, "```", ""]
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "POSTING.md"), "w", encoding="utf-8").write("\n".join(lines))
    print("wrote", os.path.join(OUT, "POSTING.md"))


if __name__ == "__main__":
    main()
