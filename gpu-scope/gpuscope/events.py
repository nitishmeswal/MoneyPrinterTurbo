"""Read GPU-related entries from the Windows System event log."""
from __future__ import annotations

import xml.etree.ElementTree as ET

try:
    import win32evtlog
except Exception:  # pragma: no cover
    win32evtlog = None

NS = {"e": "http://schemas.microsoft.com/win/2004/08/events/event"}

# What the common IDs mean. NVIDIA does not publish an official table for
# nvlddmkm event IDs, so these are the widely observed meanings.
MEANING = {
    ("nvlddmkm", 13): "Graphics exception (an Xid error): a GPU program faulted. Often a driver/app bug, sometimes unstable clocks.",
    ("nvlddmkm", 14): "Driver-reported GPU error; usually logged together with 153 or 13.",
    ("nvlddmkm", 153): "GPU error / reset report. Usually logged when the driver resets the GPU after it stopped responding (TDR). Most often caused by a long-running or crashed GPU job, not by broken hardware.",
    ("nvlddmkm", 0): "Driver informational message.",
    ("Display", 4101): "'Display driver stopped responding and has successfully recovered' — the Windows TDR watchdog reset the GPU because a job ran longer than ~2 s.",
}

QUERIES = [
    "*[System[Provider[@Name='nvlddmkm']]]",
    "*[System[Provider[@Name='Display'] and (EventID=4101)]]",
    "*[System[Provider[@Name='Microsoft-Windows-WHEA-Logger']]]",
]


def read_events(limit: int = 100) -> dict:
    if win32evtlog is None:
        return {"ok": False, "error": "pywin32 event log API unavailable", "events": []}
    out = []
    for xpath in QUERIES:
        try:
            q = win32evtlog.EvtQuery("System", win32evtlog.EvtQueryReverseDirection, xpath)
        except Exception:
            continue
        while len(out) < limit * len(QUERIES):
            try:
                batch = win32evtlog.EvtNext(q, 50)
            except Exception:
                break
            if not batch:
                break
            for ev in batch:
                try:
                    x = ET.fromstring(win32evtlog.EvtRender(ev, win32evtlog.EvtRenderEventXml))
                    sysn = x.find("e:System", NS)
                    prov = sysn.find("e:Provider", NS).get("Name")
                    eid = int(sysn.find("e:EventID", NS).text)
                    lvl = int(sysn.find("e:Level", NS).text or 0)
                    t = sysn.find("e:TimeCreated", NS).get("SystemTime")
                    data = [d.text or "" for d in x.findall(".//e:EventData/e:Data", NS)]
                    out.append({"time": t, "provider": prov, "id": eid,
                                "level": {1: "Critical", 2: "Error", 3: "Warning", 4: "Info"}.get(lvl, str(lvl)),
                                "data": [d for d in data if d][:4],
                                "meaning": MEANING.get((prov, eid), MEANING.get((prov, 0), "")) if prov != "Microsoft-Windows-WHEA-Logger"
                                else "Hardware error reported by the CPU/PCIe (WHEA). Worth investigating if it repeats."})
                except Exception:
                    continue
            if len(out) >= limit * len(QUERIES):
                break
    out.sort(key=lambda e: e["time"], reverse=True)
    return {"ok": True, "events": out[:limit]}
