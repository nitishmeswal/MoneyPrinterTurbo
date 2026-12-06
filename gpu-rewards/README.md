# gpu-rewards

Rent out idle consumer GPUs to people and companies who need GPU time, and pay the owners transparently, so nobody ever wonders whether they're being scammed.

This folder contains the **core mechanics** as tested code (no server yet): a hash-chained money ledger, signed usage metering, escrow, refundable host stakes with penalties for cheating, enterprise prepay, a job matcher that explains every decision, and a one-week market simulation.

```powershell
npm test            # 12 tests: ledger tamper detection, forged receipts, escrow, penalties, refunds, proof-of-GPU…
npm run sim         # one simulated week, 5 friends' GPUs, full transparent statement
node sim/week.js path\to\summary.json ...   # same, using real GPU Week exports from GPU Scope
npm start           # the coordinator + dashboard on http://localhost:8797
```

## Run the network (working MVP)

1. `npm start`: starts the coordinator (job queue, scheduler, ledger, proof-of-GPU, dashboard). State is saved in `data/`.
2. On each GPU PC, open **GPU Scope → Earn**, enter the coordinator address and press **Join network & start**. The agent registers, passes proof-of-GPU, then pulls jobs while the owner is away.
3. Open the dashboard → **Rent GPUs**, create an account, add test credits, and submit a *verifiable compute* job or a ComfyUI workflow (API format).
4. Watch it live: assignment → signed receipts every minute → server re-checks the result → escrow settles → **Ledger → Verify**.

For friends on other networks, the coordinator needs a public address: deploy it (any small Node host) or run a tunnel (e.g. Cloudflare Tunnel) to port 8797. Hosts only need outbound internet.

**Tested end to end on an RTX 5070:** proof-of-GPU passed (1.5 GB VRAM, ~530 GB/s). A 40–75 s paid job was metered by 2 signed receipts, 4 random chunks of ~1M were re-computed exactly, escrow settled, and the ledger verified. A fake "RTX 4090" host that invented its proof answer was rejected and never got paid work.

## System design (and how it compares)

| | Salad | io.net | Vast.ai | **gpu-rewards** |
|---|---|---|---|---|
| Worker model | Job-queue worker pulls jobs into containers ([docs](https://docs.salad.com/container-engine/explanation/job-processing/job-queues)) | Ray cluster: head node orchestrates workers ([docs](https://docs.io.net/docs/iog-architecture)) | Host daemon connects out; renters get Docker instances + SSH ([docs](https://docs.vast.ai/documentation/instances/connect/networking)) | Agent long-polls the coordinator (outbound only) |
| Failure handling | Up to 3 node failures per job | n/a | Host reliability score | Paid for signed minutes, refund rest, 3 retries |
| GPU verification | n/a (public docs) | Hourly proof-of-work, VRAM check ([docs](https://docs.io.net/docs/proof-of-work)) | Automated verification stages | Proof-of-GPU on join (exact integer + VRAM, re-checked on CPU) |
| Result checking | Customer's job | n/a | n/a | Random chunk re-computation + spot re-runs, clawback |
| Money transparency | Balance in app | Token payments | Billing page | **Public hash-chained ledger anyone can verify** |

Not a "BFF": for compute the right split is a **control plane** (this coordinator: queue, scheduling, money, trust) and a **data plane** (agents on the GPUs that do the work and only ever dial out).

### Not built yet (honest list)
- Real payments/payouts (test credits only), KYC, contracts.
- Sandboxing: ComfyUI jobs run in the host's ComfyUI. Untrusted code would need containers/VMs.
- ComfyUI results aren't automatically verified (images differ across GPUs); renter review + host reputation for now.
- Scale: single coordinator with a JSON state file. Fine for tens of hosts; a database is needed beyond that.

Data comes from [../gpu-scope](../gpu-scope): its **GPU Week** recorder measures, on real PCs, how many hours a GPU is idle while its owner is away, how hot it runs and what it costs in power. That measured profile is the input to everything here.

---

## 1. Feasibility: what's physically possible

### "Wireless GPU" is a network problem, not a GPU problem
Numbers measured on your own RTX 5070 with GPU Scope's Kernel Lab:

| Link | Bandwidth | Latency |
|---|---|---|
| CPU ↔ GPU over PCIe 4.0 x16 (pinned) | **24–26 GB/s** | **~8 µs** to start a kernel |
| Good home internet / 5G / Wi-Fi to a remote PC | ~10–100 MB/s | ~10–50 ms |
| Ratio | **~250–2,500× less** | **~1,000–6,000× more** |

So a remote GPU can never act like a local one at the driver level. Anything that talks to the GPU thousands of times a second (a game engine, a PyTorch training step) breaks.

What works is shipping **whole jobs**: send the inputs once, compute for minutes, send the result back. The "wireless" part is just the last hop of the internet. Every real platform (Salad, Vast.ai, io.net, Render) works this way.

### Which GPU workloads fit (they do NOT all behave the same)

| Workload | What limits it | Fit for idle home GPUs |
|---|---|---|
| **Batch AI generation** (ComfyUI images/video, upscaling, TTS, transcription) | VRAM + compute; inputs/outputs small | **Excellent.** Your own content pipeline is exactly this. |
| **3D rendering** (Blender frames) | compute; every frame independent | **Excellent.** |
| **Video transcoding** | NVENC/NVDEC engines, not SMs | **Good.** |
| **LLM inference API** (chat) | VRAM + memory bandwidth; needs low latency + always-on | **Medium.** Owners come back; models are big to download. |
| **Fine-tuning small models** (LoRA, fits in 12 GB) | VRAM, hours-long, needs checkpoints | **Medium.** Must survive interruptions. |
| **Training big models across many home GPUs** | GPU-to-GPU links need 100s of GB/s | **Poor.** Internet is ~1000× too slow (research methods exist but are niche). |
| **Scientific FP64** | FP64 units | **Poor.** GeForce FP64 is **1/64** of FP32 (measured: 0.46 vs 32 TFLOPS). |
| **Cloud gaming on someone's home GPU** | network latency < ~20–40 ms, upload bandwidth, the owner's PC must be free | **Hardest.** See below. |

### Cloud gaming on rented home GPUs: honest assessment
Possible in principle (NVENC encodes frames, inputs go back up; GeForce NOW does this from data centres), but on *home* PCs:
- The renter has to be in the **same city**: every ~1,000 km adds ~10 ms.
- The host needs ~15–50 Mbps **upload** and must not be using the PC.
- **Security:** a stranger controlling your Windows PC with your files on it. This needs a VM with GPU passthrough, which is hard on consumer Windows.
- **Game licences and anti-cheat** (Vanguard, EAC) often block remote or virtualised play.

**Recommendation:** treat gaming as phase 3. Start with batch AI/rendering jobs, which are safe, profitable and need no real-time network.

### The market reality (mid-2026)
- **RTX 5070 rents for ~$0.08–0.20/hr** on community clouds (Salad cheapest, Vast.ai $0.20–0.67) ([computeprices](https://computeprices.com/providers/salad/gpus/rtx5070), [gpuperhour](https://gpuperhour.com/providers/vastai/rtx-5070), [getdeploying](https://getdeploying.com/gpus/nvidia-rtx-5070)).
- **Supply is easy, demand is hard.** Salad hosts report days without a single job ([Salad](https://salad.com/company), community reports). io.net claims 100k+ GPUs, but independent counts found ~6.7k active.
- **Trust is a real gap.** Salad was reported running adult-content AI jobs on gamers' GPUs without the hosts knowing ([PC Gamer](https://www.pcgamer.com/hardware/an-ai-company-has-been-generating-porn-with-gamers-idle-gpu-time-in-exchange-for-fortnite-skins-and-roblox-gift-cards)). Your "fully transparent" principle is a genuine differentiator: hosts should see the category of every job and be able to opt out.
- Vast.ai hosts set a minimum price near their electricity cost; customers bid above it ([Vast docs](https://docs.vast.ai/documentation/host/hosting-overview)). The pricing module here computes that floor from each host's measured power draw.

### Unit economics for one RTX 5070 host (from the simulation and the GPU Week maths)
At ₹9/GPU-hour, 235 W under load and ₹8/kWh:
electricity ≈ ₹1.9/h, so the host nets ≈ ₹6/h after a 15% fee.
At 10 rentable h/day × 30 days ≈ **₹1,800/month, *if* there's demand for every hour.** The 5-host simulation shows the other side: **~55% of job batches found no free GPU at peak hours.** Both supply timing and demand matter.

---

## 2. Mechanics: how the money and trust work (all implemented in `core/`)

| Piece | File | Rule |
|---|---|---|
| **Ledger** | `ledger.js` | Every rupee is a double-entry line `from → to`, in integer paise. Entries are hash-chained (SHA-256), and balances are recomputed from entries, never stored. Change one old entry and `verify()` names the exact line. Anyone holding the entries can audit everything. |
| **Metering** | `receipts.js` | The host's agent signs a receipt (ed25519) every 5 min: job, seq, time range, GPU load. Only valid, in-order, non-overlapping receipts showing real load (≥50%) are billed. Forged, stretched, replayed or idle receipts are rejected, with the reason shown. |
| **Escrow** | `market.js` | Before a job starts, the renter's worst-case cost is locked in `escrow:<job>`. At the end the host is paid for **verified** time only. The fee goes to the platform and the rest goes straight back to the renter. |
| **Tiers & stake** | `nodes.js` | **Casual**: no deposit, interruptible jobs, can walk away any time without penalty. **Pro**: ₹500 refundable stake + score ≥ 0.85 + 7 days of history, earns 1.2× rate. **Enterprise**: ₹2,500 stake + score ≥ 0.95 + 14 days, earns 1.5×, SLA jobs. Stake is locked until 7 days after the last job. |
| **Reliability score** | `nodes.js` | `(0.4×uptime + 0.4×completion + 0.2×health) × verification²`, all published. Cheating multiplies down; being flaky only subtracts. Below **0.75**: quarantined, no jobs. |
| **Verification** | `market.js` | A deterministic share of jobs (15% casual, 5% pro, 3% enterprise) is re-run on a second GPU. A mismatch claws back that job's earnings to the renter, slashes 50% of stake (70% to the renter, 30% to an insurance pool), and drops the score. |
| **No-shows** | `market.js` | A committed (pro/enterprise) host who drops a job loses 5% of stake. Casual hosts don't. |
| **Enterprise "pay to get in"** | `market.js` | Prepay ₹10k+ and get +10% bonus credit (₹1L+ gets +15%). Unused **cash** is refundable at any time; bonus credit is spendable but never paid out. SLA breaches are credited from the insurance pool. |
| **Matching** | `matcher.js` | Hard filters (VRAM, compute capability, Tensor Cores, tier, models installed, round-trip time) are applied first, each with a stated reason. Then ranking = `0.6×reliability + 0.25×chance it stays free now (from its GPU Week heatmap) + 0.15×speed`. |
| **Pricing** | `pricing.js` | `rate = max(base for VRAM class × tier, host minimum)`. Every quote lists the formula lines. The host floor is their own electricity at load + 25%. |

### Why would anyone opt in? (host rewards)
1. **Money for time the GPU is idle anyway**, shown as net *after* their own electricity, which no competitor shows up front.
2. **Free GPU health monitoring** from GPU Scope (temperatures, throttling, driver errors, power-limit advice). It's useful even on days with no jobs, which is the Salad gap.
3. **Higher tiers pay more** (1.2× / 1.5×) for hosts who prove reliability.
4. *(Later)* Earnings could be spent as credit for renting GPU time back, e.g. gaming hours. That ties the two sides together.

---

## 3. Build order (proposal)
1. **Now:** friends run GPU Scope's **GPU Week** for 7 days, which gives real availability, heat and earnings data. Feed their `summary.json` files into `node sim/week.js`.
2. **MVP (one real user = you):** a coordinator plus a host agent that wraps a friend's local **ComfyUI** (HTTP API `/prompt`, `/history`, `/view`). You submit your own render jobs, they run on a friend's idle GPU, and both sides see the ledger statement.
3. Payouts (UPI via a licensed payout partner, KYC), clickwrap host agreement, enterprise contract + e-sign. Needs a legal/tax review before real money moves.
4. Sandboxing for untrusted jobs (WSL2 containers with GPU), job-category opt-outs for hosts.
5. Gaming: only after 1–4, local-city pilot.
