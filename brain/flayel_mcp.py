"""Talk to the Flayel MCP server directly (JSON-RPC over HTTP).

Use it when the flayel MCP tools are not loaded in a Claude Code session (for example, VS Code opens the
repo as c:/... while the server was registered under C:/...).
The bearer token is read at runtime from ~/.claude.json and is never stored in this repo.

  python brain/flayel_mcp.py tools                      # list the server's tools + schemas
  python brain/flayel_mcp.py call list_projects '{}'
  python brain/flayel_mcp.py call get_project_context '{"project_id": "..."}'
  python brain/flayel_mcp.py call log_session @payload.json   # args from a JSON file
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request

CFG = os.path.expanduser("~/.claude.json")


def find_server() -> tuple[str, dict]:
    raw = json.load(open(CFG, encoding="utf-8"), object_pairs_hook=lambda kv: dict(kv))

    def walk(node):
        if isinstance(node, dict):
            servers = node.get("mcpServers")
            if isinstance(servers, dict) and "flayel" in servers:
                return servers["flayel"]
            for v in node.values():
                hit = walk(v)
                if hit:
                    return hit
        return None

    srv = walk(raw)
    if not srv:
        sys.exit("flayel MCP server not found in ~/.claude.json")
    return srv["url"], dict(srv.get("headers") or {})


class Client:
    def __init__(self):
        self.url, self.headers = find_server()
        self.session = None
        self._id = 0
        self._rpc("initialize", {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "flayel-brain-cli", "version": "1.0"},
        })
        self._notify("notifications/initialized")

    def _post(self, body: dict):
        h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream", **self.headers}
        if self.session:
            h["Mcp-Session-Id"] = self.session
        req = urllib.request.Request(self.url, data=json.dumps(body).encode(), headers=h, method="POST")
        with urllib.request.urlopen(req, timeout=60) as r:
            sid = r.headers.get("Mcp-Session-Id")
            if sid:
                self.session = sid
            text = r.read().decode("utf-8", "replace")
            ctype = r.headers.get("Content-Type", "")
        if not text.strip():
            return None
        if "text/event-stream" in ctype:  # take the last data: line that parses
            msg = None
            for line in text.splitlines():
                if line.startswith("data:"):
                    try:
                        msg = json.loads(line[5:].strip())
                    except json.JSONDecodeError:
                        pass
            return msg
        return json.loads(text)

    def _rpc(self, method: str, params: dict):
        self._id += 1
        msg = self._post({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params})
        if msg and "error" in msg:
            raise RuntimeError(json.dumps(msg["error"]))
        return (msg or {}).get("result")

    def _notify(self, method: str):
        try:
            self._post({"jsonrpc": "2.0", "method": method})
        except Exception:
            pass

    def tools(self):
        return self._rpc("tools/list", {})

    def call(self, name: str, args: dict):
        return self._rpc("tools/call", {"name": name, "arguments": args})


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    c = Client()
    if sys.argv[1] == "tools":
        print(json.dumps(c.tools(), indent=2, ensure_ascii=False))
        return
    if sys.argv[1] == "call":
        name = sys.argv[2]
        arg = sys.argv[3] if len(sys.argv) > 3 else "{}"
        args = json.load(open(arg[1:], encoding="utf-8")) if arg.startswith("@") else json.loads(arg)
        res = c.call(name, args)
        for part in (res or {}).get("content", []):
            print(part.get("text", json.dumps(part, ensure_ascii=False)))
        if res and res.get("isError"):
            sys.exit(1)
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
