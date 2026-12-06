"""Write SCRIPT.md (the readable season script) from season.py. Never hand-edit SCRIPT.md."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import season as m  # noqa: E402

NAMES = {"KITTU": "Kittu", "BHOLA": "Bhola", "RANI": "Rani", "TAU": "Tau", "LATA": "Lata Didi", "FAUJI": "Major Fauji",
         "KABAAD": "Kabaad Raja", "DHUAAN": "Dhuaan Rani", "HAWALDAR": "Hawaldar Siren", "NARRATOR": "Narrator",
         "PEHLIBUS": "Pehli Bus"}
out = [f"# {m.TITLE} — Season 1 script (generated from season.py by make_script.py)", "",
       "Vertical 9:16 · Hinglish · each part ends on a cliffhanger card. *Stock* = rendered once, reused every part. "
       "**VOX FILE** = paper-collage info break (origin / power / weapon).", ""]
for p, (title, _) in m.PARTS.items():
    out += [f"## Part {p} — {title}  (~{round(m.runtime(p))} s of shots)", ""]
    n = 0
    for key, i, s in m.expand(p):
        if key:
            sid = f"stock_{key}_{i}"
            head = f"*Stock {key.replace('_', ' ')} {i + 1}*"
        else:
            n += 1
            sid = f"p{p:02d}s{n:02d}"
            head = f"**{n}.**"
        who = ", ".join(NAMES.get(k.split(":")[0], k.split(":")[0].title()) + (" (Rakshak)" if k.endswith(":r") else "")
                        for k in s.frame) or "—"
        out.append(f"{head} {m.PLACES[s.place].split(':')[0].split(',')[0]} — {who}. _{s.act}_")
        for w, t, how in s.lines:
            out.append(f"   - **{NAMES.get(w, w)}** ({how}): \"{t.split('||')[1].strip()}\"")
        fx = [f for f in s.fx if not f.startswith("endcard")]
        if fx:
            out.append(f"   - fx: {', '.join(fx)}")
        for vk, v in m.VOX.items():
            if v["after"] == sid:
                out.append(f"   > **VOX FILE — {v['kicker']}: {v['title']}** · " +
                           " · ".join(f"{a}: {b}" for a, b in v["rows"]) + f" · stamp: *{v['seal']}*")
        for f in s.fx:
            if f.startswith("endcard:"):
                nxt = f.split(":")[1]
                out.append("" if nxt == "S2" else "")
                out.append("_End card: SEASON 2 · JALD HI_" if nxt == "S2" else f"_End card: TO BE CONTINUED... DROP A 🧡 FOR PART {nxt}_")
    out.append("")
open(os.path.join(HERE, "SCRIPT.md"), "w", encoding="utf-8").write("\n".join(out))
print("SCRIPT.md:", sum(1 for l in out if l.strip()), "lines")
