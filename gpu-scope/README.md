# GPU Scope

A deep monitor and learning lab for your GPU. Built for an RTX 5070 (Blackwell, sm_120), but it works with any NVIDIA GPU and shows other GPUs (such as the AMD integrated GPU) through Windows counters.

**Run it:** `dist\GPUScope.exe` (single file, no install). From source: `.venv\Scripts\python.exe run.py`.

## Pages

| Page | What you get |
|---|---|
| **Overview** | Live load, VRAM, memory-controller load, temperature and thermal headroom, power vs limit, SM/memory/video clocks, fan, PCIe gen/width and live traffic, NVENC/NVDEC/JPEG/OFA, energy since boot. Shows which clock limiter is active right now. History charts covering 1–30 min. Every Windows engine queue. Lifetime throttle counters and VRAM row-remap health. |
| **Inside the GPU** | A live block diagram: CPU → PCIe → host interface → GigaThread scheduler → all SMs → L2 → memory controllers → each GDDR7 chip, plus copy, video, display and power-control blocks. Click any block for an explanation. |
| **Processes** | Every process holding memory or a context on each GPU: type (C/G/C+G), dedicated and shared VRAM, engines in use. **Kill** per row. **Free GPU…** closes the apps you tick. Windows/system/driver processes and the monitor itself are protected and refused server-side. |
| **Kernel Lab** | Hand-written PTX run through the raw CUDA Driver API (no toolkit, no PyTorch). Tests: FP32/FP64/Tensor Core throughput, GDDR7 bandwidth, L1→L2→VRAM latency ladder, which-SM-ran-which-block map, pinned vs pageable PCIe, launch overhead, sustained-load curve, compiler view (registers/occupancy per kernel + the full PTX), and every hardware attribute. |
| **Logs** | A live event stream (P-state changes, limiters on/off, temperature thresholds, PCIe link changes, processes arriving/leaving, lab runs, kills) plus the Windows driver error log with plain-English meanings. |
| **Specs** | Every fixed fact, each tagged with its source: NVML, CUDA (read from the chip), Windows, derived, or published. |
| **Learn** | 100+ terms grouped by topic, how the data is collected, and what no monitor can see (and which profiler to use instead). |

Hover any dotted word or **?** anywhere for its definition.

## Files written

`%LOCALAPPDATA%\GPUScope\logs\`
- `telemetry-YYYY-MM-DD.csv`: one row per sample per GPU. Opens in Excel.
- `events.jsonl`: everything on the Logs page.
- `lab_runs.jsonl`: every Kernel Lab result in full.

## How it works

```
gpuscope/
  app.py         window (pywebview/WebView2) + API exposed to the UI; runs lab tests in a child process
  monitor.py     1 Hz sampler: history ring, state-change detection, CSV/JSONL logging
  nvml_probe.py  NVML (nvml.dll): telemetry for NVIDIA GPUs
  winperf.py     DXGI adapter list + Windows "GPU Engine / Process Memory" counters (any vendor)
  procs.py       process classification, protection rules, kill
  events.py      Windows System log (nvlddmkm, Display 4101, WHEA)
  lab.py         CUDA Driver API via ctypes + PTX kernels; `python -m gpuscope.lab <test>`
ui/              index.html, app.js, style.css, glossary.js
```

The monitor runs on the CPU and only reads. GPU code runs only when you press **Run** in the Kernel Lab. Each lab kernel finishes well under Windows' 2 s TDR watchdog, and each test runs in its own process, so a fault can't take the window down and all its VRAM is freed afterwards.

## Build

```powershell
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.\build.ps1                      # -> dist\GPUScope.exe
dist\GPUScope.exe --selftest     # opens every page, runs a lab test, writes logs\selftest.json, exits
```
