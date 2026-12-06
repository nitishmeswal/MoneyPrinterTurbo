"""Push a folder of Flayel MCP calls, in file-name order, and keep a log of what was sent and what Flayel said.

Each payload file is {"tool": "<mcp tool>", "args": {...}} (one call) or a list of them.
Files already listed as ok in sent.log are skipped, so a run can be repeated after a failure
or after a tool becomes available (e.g. add_capture once flayel-api PR #26 is deployed).

  .venv\\Scripts\\python.exe brain\\sync.py brain\\flayel-sync\\2026-11-25           # send what is pending
  .venv\\Scripts\\python.exe brain\\sync.py brain\\flayel-sync\\2026-11-25 --dry     # show what would be sent
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import flayel_mcp  # noqa: E402

LIMITS = {"summary": 2000, "next_action": 400}


def check(call: dict) -> list[str]:
    a, errs = call.get("args", {}), []
    for k, n in LIMITS.items():
        if len(a.get(k, "")) > n:
            errs.append(f"{k} is {len(a[k])} chars (max {n})")
    for k in ("decisions", "blockers"):
        if len(a.get(k, [])) > 8:
            errs.append(f"{k} has {len(a[k])} items (max 8)")
    if call.get("tool") == "add_capture" and len(a.get("body", "")) > 4000:
        errs.append("body over 4000 chars")
    return errs


def main() -> None:
    folder = Path(sys.argv[1])
    dry = "--dry" in sys.argv
    log = folder / "sent.log"
    done = set()
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            parts = line.split(" | ")
            if len(parts) >= 3 and parts[2] == "ok":
                done.add(parts[1])
    client = None if dry else flayel_mcp.Client()
    tools = set() if dry else {t["name"] for t in client.tools()["tools"]}
    for f in sorted(folder.glob("*.json")):
        calls = json.loads(f.read_text(encoding="utf-8"))
        calls = calls if isinstance(calls, list) else [calls]
        for i, call in enumerate(calls):
            key = f"{f.name}#{i}"
            if key in done:
                continue
            errs = check(call)
            if errs:
                print(f"SKIP {key}: {'; '.join(errs)}")
                continue
            if dry:
                print(f"would send {key}: {call['tool']} ({len(json.dumps(call['args']))} bytes)")
                continue
            if call["tool"] not in tools:
                print(f"WAIT {key}: Flayel has no '{call['tool']}' tool yet")
                continue
            res = client.call(call["tool"], call["args"]) or {}
            text = " ".join(p.get("text", "") for p in res.get("content", []))
            status = "error" if res.get("isError") else "ok"
            with log.open("a", encoding="utf-8") as fh:
                fh.write(f"{datetime.now().isoformat(timespec='seconds')} | {key} | {status} | {text[:300]}\n")
            print(f"{status.upper():5} {key}: {text[:160]}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
