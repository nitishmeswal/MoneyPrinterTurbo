# gpu-rewards: project brain

The single source of truth for what this project is, why it exists, how it works, what's been proven, and what's next. Mirrored into Flayel (project `gpu-rewards`). Last updated 2026-11-25.

## 1. Vision
**One-liner:** Rent out the GPUs that sit idle in ordinary people's PCs, gaming cafés and studios to anyone who needs GPU time, and pay the owners with every rupee visible, so nobody ever wonders whether they're being scammed.

**The founder's own words (voice note):** "a wireless GPU packet transfer system so that we can utilise idle GPU power… develop the node mesh kind of thing… study Salad… make a Rapido/Uber for GPU renters… contracts with time and limits… a reward system… sell to enterprise with a solid agreement, pay-to-get-in or refundable… all calculations transparent so users don't feel scammed."

**What it means in practice:**
- **Supply:** idle consumer GPUs (friends first → gaming cafés → studios/colleges), like Swiggy aggregating restaurants.
- **Demand:** batch AI generation (ComfyUI images/video), rendering, transcoding, single-GPU fine-tuning. The founder's own content pipeline (MoneyPrinterTurbo: realdrama, animalcam, memelive… multi-day ComfyUI runs) is customer #1.
- **Differentiator:** radical transparency (a public hash-chained ledger, signed metering, every formula shown) plus real hardware trust (proof-of-GPU, re-computed results). Salad was reported running jobs hosts didn't know about; we show the category of every job.
- **Hook for hosts:** money for idle time, shown *net of their own electricity*; plus free GPU health monitoring (GPU Scope) even on days with no jobs.

## 2. What's physically possible (feasibility)
Measured on the founder's RTX 5070 with GPU Scope:
- **PCIe (CPU↔GPU):** 24–26 GB/s pinned, ~8 µs per kernel launch. **Internet/Wi-Fi/5G:** ~10–100 MB/s, 10–50 ms. That's ~250–2,500× less bandwidth and 1,000×+ more latency. So "wireless GPU" means shipping **whole jobs** over the network, never remote driver calls.
- **Fits:** batch AI gen ✅, rendering ✅, NVENC transcoding ✅, LoRA/single-GPU fine-tune ◐, LLM chat API ◐.
- **Doesn't fit:** multi-GPU training over the internet ✗ (needs 100s of GB/s), FP64 science ✗ (GeForce FP64 = 1/64 of FP32: measured 0.46 vs 32 TFLOPS).
- **Cloud gaming on home GPUs:** hardest. Needs the same city (<20–40 ms), host upload bandwidth, VM isolation, and anti-cheat/licence issues. Phase 3 at the earliest.

## 3. Market (mid-2026 research)
- RTX 5070 rents for **$0.08–0.20/hr** on community clouds (Salad cheapest; Vast $0.20–0.67).
- **Supply is easy, demand is hard:** Salad hosts report days without jobs. io.net claims 100k GPUs, independent counts ~6.7k active.
- **Unit economics (RTX 5070 host):** at ₹9/h, 235 W, ₹8/kWh → electricity ₹1.9/h → host nets ≈ ₹6/h after a 15% fee. 10 free h/day ≈ ₹1,800/month *if demand fills it*.
- **Simulation (5 friends, 1 week):** ~55% of job batches found no free GPU at peak. Timing of supply matters as much as volume.

## 4. Architecture (built)
**Control plane + pull-based workers**, the same pattern as Salad's job-queue worker, Vast's host daemon and io.net's head node. Not a "BFF".

```
renter ─HTTPS─▶ coordinator (gpu-rewards/server, Node, no deps)
                 queue (FIFO, 3 retries) · matcher · escrow · hash-chained ledger
                 proof-of-GPU verifier · chunk verifier · dashboard + live SSE
                        ▲ outbound only                ▲ outbound only
                GPU Scope agent (Earn page)     GPU Scope agent …
                RTX 5070 + ComfyUI (port 8189)  any PC behind any router
```

| Piece | Where | Rule |
|---|---|---|
| Ledger | core/ledger.js | Double-entry, integer paise, SHA-256 chained; balances recomputed; `verify()` names the tampered line |
| Metering | core/receipts.js + agent | ed25519-signed receipt every 60 s (job, window, GPU load); only valid, in-order, ≥50% load is billed |
| Escrow | core/market.js | Worst case held up front; host paid for verified minutes − fee; the rest refunded immediately |
| Proof-of-GPU | core/proof.js + lab `proof` | On join: random seed → exact integer kernel on 65,536 threads + VRAM fill/readback; server recomputes on CPU |
| Result checks | core/proof.js `verifyChunks` | Compute jobs: 4 random chunks re-computed; faking ⅓ caught ~80%/job; clawback + slash + score drop |
| Reliability | core/nodes.js | (0.4 uptime + 0.4 completion + 0.2 health) × verification²; quarantine < 0.75 |
| Tiers | core/nodes.js | casual (no deposit, leave anytime) / pro (₹500 stake, 1.2×) / enterprise (₹2,500, 1.5×, SLA) |
| Enterprise | core/market.js | Prepay ₹10k+ → +10% credit (₹1L+ → +15%); cash refundable, bonus spend-only; SLA credits from insurance pool |
| Host safety | agent.py | Only works when the owner is away; uses a *separate* ComfyUI; refuses if its queue is busy |

**Repos/folders:** `gpu-rewards/` (core, server, sim, tests, README, this file) · `gpu-scope/` (Windows app: monitor + Kernel Lab + GPU Week + Earn agent; `release-1.2\GPUScope.exe`).

## 5. Proven so far (real, on hardware)
- Proof-of-GPU on the RTX 5070: passed (1.5 GB VRAM, ~530 GB/s); CPU re-check bit-exact.
- Paid compute job: 75 s, ~1M chunks, 2 signed receipts, 4 random chunks verified, escrow settled, ledger verified.
- A fake "RTX 4090" host inventing its proof answer → rejected, got no work.
- 12 automated tests (ledger tamper, forged/replayed receipts, escrow, slashing, enterprise refunds, proof maths vs real GPU output).
- GPU Week recorder running on the founder's PC; detects shutdown/restart/sleep/crash from the Windows power log.

## 6. Not built yet (honest)
Real payments/payouts (test credits only) · KYC + host agreement + enterprise contract/e-sign · legal/tax review · public deployment (coordinator is local) · sandboxing (containers/VM) for untrusted jobs · automatic verification of ComfyUI images · database beyond a JSON state file.

## 7. Decisions
1. First workload = batch ComfyUI/render; the founder is the first renter.
2. Gaming = phase 3; training only where it fits one GPU.
3. Pull-based agents, outbound-only (no port forwarding).
4. Proof-of-GPU before any paid work.
5. Bill only signed receipts; refund everything unused instantly.
6. Casual hosts can stop anytime with no penalty; only staked tiers can be slashed.
7. Friends' data stays local; they export a zip by choice.
8. India-first pricing in ₹ (to confirm), via a licensed payout partner.

## 8. Roadmap
1. **Now:** deploy the coordinator (small Node host or Cloudflare Tunnel); 2–3 friends run GPU Week + Earn (release-1.2).
2. A cross-home test-credit job (founder renter → friend host); collect GPU Week zips → `node sim/week.js summary.json…`.
3. First demand partner (render/AI-gen studio) + first supply partner (one gaming café, night hours).
4. Payouts + KYC + agreements; sandboxing; ComfyUI result review.
5. Gaming pilot in one city.

## 9. Open questions for the founder
- First paying workload: ComfyUI/render (recommended) vs AI chat?
- India-first ₹ + UPI payouts: yes?
- First café/studio partner to approach?

## 10. Context and constraints
- Hardware: RTX 5070 (Blackwell GB205, sm_120, 48 SMs, 12 GB GDDR7, 48 MB L2, 250 W) on ASRock B650M (PCIe Gen4 slot), AMD iGPU; driver 616.92; CUDA Toolkit 13.4.1 installed.
- The card runs hot (81–83 °C at 100% fan under full load); 7 driver resets (Event 153) on Nov 16–22. Suggested power cap of ~200 W for long runs.
- Models/ComfyUI/envs live on **C:\AI** (D: is a slow HDD). The founder's personal ComfyUI is on :8188; never send test jobs to it (its web server stopped after one e2e test, so restart it).
- The founder wants honest, non-hype answers, the truth about what's real vs simulated, and to loop until aligned.
