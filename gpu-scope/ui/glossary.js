// Every term the app uses, grouped into "collectives". Hover any dotted label
// or (?) in the app to see the entry; the Learn page lists them all.
window.GROUPS = {
  chip:    { name: "Chip & architecture", color: "#5cc8ff", blurb: "What the silicon is and how it is organised." },
  exec:    { name: "How work runs", color: "#4ade80", blurb: "Threads, warps, blocks, kernels: the execution model." },
  memory:  { name: "Memory", color: "#9a8cff", blurb: "Where data lives on and around the GPU, and how fast it moves." },
  clocks:  { name: "Clocks & performance", color: "#f472b6", blurb: "How fast the chip runs right now, and what is stopping it going faster." },
  power:   { name: "Power & thermal", color: "#facc15", blurb: "Energy in, heat out, and the safety limits in between." },
  bus:     { name: "Bus & transfers", color: "#fb923c", blurb: "The PCIe link between your CPU and the GPU." },
  engines: { name: "Engines", color: "#38bdf8", blurb: "Separate hardware blocks inside the GPU that work in parallel." },
  driver:  { name: "Driver & OS", color: "#a3b1c2", blurb: "The software layers between your code and the chip." },
  procs:   { name: "Processes", color: "#94a3b8", blurb: "Who is using the GPU." },
  lab:     { name: "Lab measurements", color: "#c084fc", blurb: "What the Kernel Lab numbers mean." },
  week:    { name: "GPU Week & renting", color: "#34d399", blurb: "The week-long recording and the maths of renting out idle GPU time." },
};

window.TERMS = {
  // ---------------------------------------------------------------- chip
  gpu: ["chip", "GPU", "A processor built for doing the same operation on huge amounts of data at once. Where a CPU has a few big cores, a GPU has thousands of small lanes grouped into SMs."],
  arch: ["chip", "Architecture", "The design generation of the chip. NVIDIA order: Turing (2018) → Ampere (2020) → Ada Lovelace (2022) → Blackwell (2025). Each adds new instructions and units; the 'compute capability' number tells software which ones exist."],
  blackwell: ["chip", "Blackwell", "NVIDIA's 2025 architecture. GeForce Blackwell chips are named GB20x (the RTX 5070 uses GB205) and report compute capability 12.0. Headline additions: 5th-gen Tensor Cores with FP4/FP6 support, 4th-gen RT cores, GDDR7 memory and PCIe 5.0. Datacenter Blackwell (B200) is a different, much larger chip (compute capability 10.0)."],
  cc: ["chip", "Compute capability", "Version of the GPU's feature set as CUDA sees it (major.minor). It decides which instructions and limits exist. 12.0 = Blackwell GeForce/workstation. Compilers target it as sm_120."],
  sm: ["chip", "SM (Streaming Multiprocessor)", "The GPU's core building block. Each SM has its own warp schedulers, register file, L1/shared memory, 128 CUDA cores, 4 Tensor Cores, 1 RT core and texture units. Your work is handed to SMs one thread block at a time. The chip is basically many identical SMs plus a shared L2 cache and memory controllers."],
  cuda_core: ["chip", "CUDA core", "One FP32/INT32 arithmetic lane inside an SM (128 per SM on Blackwell). Not a 'core' like a CPU core: 32 of them execute one warp instruction together. CUDA cores = SMs × 128."],
  tensor_core: ["chip", "Tensor Core", "A matrix-multiply unit. One instruction makes a whole warp multiply small matrix tiles (e.g. 16×8×16) in one go. This is what makes AI fast. 4 per SM. Blackwell's 5th generation adds FP4 and FP6. Measured in the Kernel Lab with real mma.sync instructions."],
  rt_core: ["chip", "RT core", "Hardware for ray tracing: tests rays against bounding boxes and triangles (BVH traversal). 1 per SM. Used by games/renderers, not by CUDA math or AI."],
  gpc: ["chip", "GPC / TPC", "Graphics Processing Cluster: a big group of SMs with its own raster engine. A TPC (Texture Processing Cluster) is a pair of SMs. Drivers don't report these counts, so GPU Scope doesn't draw them."],
  die: ["chip", "Die", "The physical piece of silicon. Cheaper cards often use the same die as bigger ones with some SMs switched off (binning)."],
  vbios: ["chip", "VBIOS", "Firmware stored on the graphics card. It sets the clock/voltage tables, fan curve and power limits that the driver works within."],

  // ---------------------------------------------------------------- execution
  kernel: ["exec", "Kernel", "A function that runs on the GPU. The CPU 'launches' it over a grid of thousands of threads; every thread runs the same code on different data."],
  thread: ["exec", "Thread", "One instance of a kernel. Has its own registers and a unique index (threadIdx / blockIdx) so it knows which data to work on."],
  warp: ["exec", "Warp", "32 threads that execute the same instruction at the same moment (SIMT). The real unit of execution on NVIDIA GPUs. If threads inside a warp take different branches, both paths run one after the other ('divergence') and you lose speed."],
  block: ["exec", "Thread block (CTA)", "A group of up to 1024 threads that always runs on one SM. Threads in a block can share fast shared memory and wait for each other (__syncthreads)."],
  grid: ["exec", "Grid", "All the thread blocks of one kernel launch. Blocks run in any order on any SM; the hardware scheduler decides."],
  gigathread: ["exec", "GigaThread engine", "The global hardware scheduler. It hands thread blocks to SMs as soon as an SM has room. If you launch more blocks than fit at once they run in 'waves'. The SM-map test shows this."],
  occupancy: ["exec", "Occupancy", "How many warps live on an SM compared with the maximum. Limited by registers per thread, shared memory per block and blocks per SM. More resident warps = more chances to hide memory latency by switching to another warp."],
  registers: ["exec", "Registers", "The fastest storage, private to each thread. An SM has 64K 32-bit registers. The more each thread needs, the fewer threads fit (lower occupancy). If a kernel needs too many, they 'spill' to slow local memory."],
  ptx: ["exec", "PTX", "NVIDIA's virtual assembly language. It's portable across GPU generations; the driver compiles it to SASS for your exact chip. Every Kernel Lab test is hand-written PTX so you can read exactly what runs."],
  sass: ["exec", "SASS", "The real machine code for one GPU generation (sm_120 for your card). The driver produces it from PTX. To read it you need cuobjdump / nvdisasm from the CUDA Toolkit."],
  jit: ["exec", "JIT compilation", "'Just in time': the driver compiles PTX to SASS when a program loads it, then caches the result in %APPDATA%\\NVIDIA\\ComputeCache. That's why the first Lab run takes ~300 ms to load and later ones ~1 ms."],
  smid: ["exec", "%smid / %globaltimer", "PTX special registers. %smid tells a thread which SM it's on; %globaltimer is a nanosecond clock shared by the whole GPU; %clock64 counts the SM's own clock cycles."],
  launch: ["exec", "Kernel launch", "The CPU writes a command into a queue in memory; the GPU's front end picks it up and starts the grid. There's a fixed cost of a few microseconds per launch, so very tiny kernels are wasteful."],
  divergence: ["exec", "Warp divergence", "When threads in one warp take different if/else paths the warp runs each path in turn with some lanes switched off. Branch-heavy code wastes lanes."],
  stream: ["exec", "Stream / queue", "An ordered queue of GPU work. Work in one stream runs in order; different streams can overlap (e.g. copy while computing)."],

  // ---------------------------------------------------------------- memory
  vram: ["memory", "VRAM", "The GPU's own memory chips, soldered around the GPU. Models, textures and buffers live here. When it's full, data spills to system RAM over PCIe and everything gets much slower."],
  gddr7: ["memory", "GDDR7", "Graphics memory introduced with Blackwell GeForce. It uses PAM3 signalling (3 voltage levels) to reach ~28–32 Gbps per pin. Your card: 28 Gbps × 192 pins ÷ 8 = 672 GB/s peak."],
  bus_width: ["memory", "Memory bus width", "How many data wires connect the GPU to VRAM. Each GDDR7 chip has a 32-bit interface, so 192-bit = 6 memory chips (6 × 2 GB = 12 GB)."],
  bandwidth: ["memory", "Memory bandwidth", "Bytes per second the chip can move to/from VRAM. Many workloads (especially AI inference, which re-reads all the weights for every token) are limited by bandwidth, not by FLOPS."],
  mem_util: ["memory", "Memory controller load", "NVML's 'memory utilization': the percentage of time in the last sample period that VRAM was being read or written. It's how busy the memory is, NOT how full it is."],
  l1: ["memory", "L1 cache / shared memory", "Fast memory inside each SM, split between an automatic L1 cache and programmer-controlled 'shared memory'. Roughly 15 ns away: see the latency test."],
  l2: ["memory", "L2 cache", "A large cache shared by all SMs, sitting in front of the memory controllers. Read from your chip: see Specs. About 100–120 ns away. Blackwell and Ada have big L2s to make up for narrower memory buses."],
  reserved: ["memory", "Reserved VRAM", "VRAM the driver keeps for itself (page tables, firmware, the display). Apps can never use it."],
  bar1: ["memory", "BAR1 / Resizable BAR", "The window through which the CPU can address VRAM over PCIe. If BAR1 is at least as big as VRAM, Resizable BAR is on and the CPU can map all of VRAM at once. Windows often shows it as almost fully 'used'; that by itself is not a problem."],
  dedicated: ["memory", "Dedicated GPU memory (Windows)", "VRAM a process has allocated on that adapter, as Windows counts it. Windows counts per-process memory differently from NVML, so the desktop compositor (dwm.exe) can even show more than the card physically has. Trust the adapter total."],
  shared_mem: ["memory", "Shared GPU memory", "System RAM the GPU may use when VRAM runs out. It works, but every access crosses PCIe: roughly 20× less bandwidth than VRAM."],
  remap: ["memory", "Row remapping", "If a row of VRAM cells goes bad, the driver can swap in a spare row. 0 remapped / 0 pending = healthy memory. GeForce cards don't have full ECC, so this is the main memory-health signal NVML gives."],
  latency: ["memory", "Latency", "How long one memory access takes, start to finish. GPUs hide latency by having many warps in flight rather than by being fast at single accesses."],
  cache_line: ["memory", "Cache line / sector", "Memory moves in chunks: 128-byte lines made of 32-byte sectors. Reading 4 bytes still costs a whole sector, which is why 'coalesced' access (neighbouring threads reading neighbouring addresses) matters."],

  // ---------------------------------------------------------------- clocks
  sm_clock: ["clocks", "SM / graphics clock", "How fast the SMs are running (MHz). GPU Boost raises it automatically until a limiter kicks in. On your card, graphics and SM clock are the same domain."],
  mem_clock: ["clocks", "Memory clock", "NVML reports 14001 MHz for your GDDR7. The data rate per pin is 2× that = 28 Gbps. Memory clock drops to 405 MHz at idle."],
  video_clock: ["clocks", "Video clock", "The clock domain for the video encoder/decoder engines."],
  boost: ["clocks", "GPU Boost", "NVIDIA's automatic clock control. It keeps stepping the clock (and voltage) up while power, temperature and voltage limits allow, many times per second. 'Max clock' is what the table allows, not what you'll sustain."],
  pstate: ["clocks", "P-state", "Performance state. P0 = maximum performance, P2 = typical when CUDA/compute is running, P5–P8 = light/idle desktop, P12 = minimum. The driver switches automatically based on load."],
  reasons: ["clocks", "Clock limiters", "NVML 'clock event reasons': WHY the GPU isn't clocking higher right now. Something is always the limit: at idle it's 'Idle', under load it's usually Power cap or Reliability (voltage). Thermal limiters mean your cooling is the bottleneck."],
  r_GpuIdle: ["clocks", "Limiter: Idle", "Nothing to do, so clocks drop to save power. Completely normal."],
  r_AppClocks: ["clocks", "Limiter: App clocks", "An application or admin locked the clocks to a set value."],
  r_SwPowerCap: ["clocks", "Limiter: Power cap", "Power draw hit the power limit (TGP), so the driver lowers clocks to stay under it. The most common limiter under heavy load."],
  r_HwSlowdown: ["clocks", "Limiter: HW slowdown", "A hardware emergency slowdown (too hot, or the power supply signalled a problem). Clocks are cut hard. Should be rare."],
  r_SyncBoost: ["clocks", "Limiter: Sync boost", "Clocks matched to another GPU in a group. Not relevant for one GPU."],
  r_SwThermal: ["clocks", "Limiter: SW thermal", "The driver is lowering clocks because the GPU or its memory is near its temperature target."],
  r_HwThermal: ["clocks", "Limiter: HW thermal", "Hardware cut the clocks because the chip got too hot. If this shows up often, improve cooling (dust, airflow, power limit)."],
  r_HwPowerBrake: ["clocks", "Limiter: Power brake", "An external power-brake signal from the board or PSU forced a slowdown."],
  r_DisplayClock: ["clocks", "Limiter: Display clock", "Clocks held at a level the display needs."],
  r_BoardLimit: ["clocks", "Limiter: Board limit", "A limit set by the board design / VBIOS."],
  r_Reliability: ["clocks", "Limiter: Reliability", "Voltage/reliability limit: the chip is at the highest voltage NVIDIA allows for long-term health, so boost can't go higher. Seeing it at full boost is normal and means the chip is protecting itself."],
  perf_levels: ["clocks", "Performance levels", "The driver's table of allowed clock ranges per performance level. The memory clock jumps between fixed steps; the graphics clock moves freely within a range."],

  // ---------------------------------------------------------------- power
  tgp: ["power", "Power limit (TGP)", "Total Graphics Power: the most the whole card may draw. Your card's range is shown in Specs. Lowering it (as admin: nvidia-smi -pl <watts>) cuts heat a lot while costing little speed."],
  power_draw: ["power", "Power draw", "What the board uses right now, measured by sensors on the card. Idle is ~10–20 W; full compute load sits at the power limit."],
  energy: ["power", "Energy since driver start", "Total energy the GPU has consumed since the driver loaded (usually since boot), in kWh. 1 kWh = 1000 W for an hour."],
  temp: ["power", "GPU temperature", "The core (die) sensor temperature. Under ~75 °C under load is comfortable; mid-80s means the cooler is working hard and the chip is close to slowing itself down."],
  temp_margin: ["power", "Thermal headroom", "Degrees left before the GPU starts slowing itself down for heat (NVML 'margin temperature'). Big = relaxed, near 0 = about to throttle."],
  fan: ["power", "Fan speed", "Fan duty as % of maximum. 0 % at idle is normal: most cards stop their fans when cool ('zero-RPM mode'). 100 % under load means the cooler has nothing left to give."],
  violation: ["power", "Time held back", "Total seconds since the driver loaded that clocks were held down by power limits or heat. Thermal time should be close to zero; power-cap time is normal for heavy work."],
  thermal_wear: ["power", "Wear and heat", "Silicon ages faster when hot and at high voltage (electromigration and similar effects). It isn't reversible, but it's slow. Keeping temperatures moderate and power limits sensible is the practical way to slow it."],

  // ---------------------------------------------------------------- bus
  pcie: ["bus", "PCIe", "The link between CPU and GPU. Speed = generation × lanes. Gen4 x16 ≈ 31.5 GB/s each way, Gen5 x16 ≈ 63 GB/s. Everything the CPU sends to the GPU (models, textures, commands) crosses it."],
  pcie_gen: ["bus", "PCIe generation", "Gen1 2.5 GT/s → Gen5 32 GT/s per lane. The link runs at the lowest of what the GPU, the slot and the CPU support, and drops to Gen1 when idle to save power."],
  pcie_tput: ["bus", "PCIe throughput", "Live bytes per second over the link, sampled by NVML: TX = sent by the GPU (to the CPU), RX = received by the GPU (from the CPU)."],
  pcie_replay: ["bus", "PCIe replay counter", "Packets that had to be re-sent because of link errors. Should stay at 0 or very low; if it climbs, reseat the card or check the riser cable."],
  pinned: ["bus", "Pinned (page-locked) memory", "CPU RAM that Windows can't page out, so the GPU's copy engine can read it directly (DMA). Normal 'pageable' memory needs an extra hidden copy first, which is why it's ~3× slower in the PCIe test."],
  dma: ["bus", "DMA / copy engine", "Direct Memory Access: dedicated hardware that moves data over PCIe without involving the SMs, so copies and compute can overlap."],

  // ---------------------------------------------------------------- engines
  engines: ["engines", "GPU engines", "A GPU isn't one processor. It has separate engines with their own queues: 3D/graphics, compute, copy (DMA), video encode, video decode, JPEG, optical flow, security. Windows schedules work on each one separately; Task Manager shows the busiest one as 'GPU %'."],
  e_3D: ["engines", "3D engine", "The graphics queue: games, the Windows desktop (dwm.exe), browsers. It drives the SMs."],
  e_Compute: ["engines", "Compute engine", "Compute queues (Compute 0/1): DirectCompute, DirectML and CUDA work. CUDA work may also be counted under 3D depending on the driver. Either way, the work runs on the same SMs."],
  e_Copy: ["engines", "Copy engine", "DMA transfers between system RAM and VRAM over PCIe, or inside VRAM."],
  e_VideoEncode: ["engines", "Video encode (NVENC)", "A dedicated hardware video encoder (H.264 / HEVC / AV1). Screen recording and streaming use it without loading the SMs."],
  e_VideoDecode: ["engines", "Video decode (NVDEC)", "A dedicated hardware video decoder used for playback and for feeding video into AI or editing pipelines."],
  e_Codec: ["engines", "Video codec", "A combined encode/decode engine. On your system this name comes from the AMD integrated GPU."],
  e_JPEG: ["engines", "JPEG engine (NVJPG)", "Hardware JPEG decoding, used by some image pipelines."],
  e_OFA: ["engines", "Optical Flow Accelerator", "Hardware motion estimation between frames. Used by DLSS Frame Generation and some video tools."],
  e_Security: ["engines", "Security engine", "Handles protected content and secure workloads."],
  e_HighPriority: ["engines", "High-priority queue", "A separate queue for latency-critical work, such as VR compositing."],
  e_Other: ["engines", "Other engine", "A driver-specific engine (timer, VR, etc.)."],

  // ---------------------------------------------------------------- driver
  nvml: ["driver", "NVML", "NVIDIA Management Library (nvml.dll). It's what nvidia-smi uses. It asks the driver, which reads sensors kept by the GPU's on-board microcontroller. Runs on the CPU and puts no load on the GPU."],
  cuda_api: ["driver", "CUDA Driver API", "nvcuda.dll: the lowest public layer for running code on an NVIDIA GPU. PyTorch, TensorRT and the CUDA runtime are all built on it. The Kernel Lab calls it directly."],
  wddm: ["driver", "WDDM", "Windows Display Driver Model. Windows manages the GPU: schedules work from every app, pages memory in and out, and resets the GPU if it hangs. The alternative, TCC, is a compute-only mode for datacenter cards."],
  tdr: ["driver", "TDR (Timeout Detection & Recovery)", "If a GPU job on a display GPU runs longer than ~2 s, Windows resets the driver to keep the screen alive. It shows up as Event 4101 or nvlddmkm errors. That's why every Lab kernel finishes in well under 2 s."],
  xid: ["driver", "nvlddmkm / Xid events", "nvlddmkm.sys is the NVIDIA kernel driver. It writes GPU errors to the Windows System log. NVIDIA doesn't publish a full table; IDs 13/14/153 typically mean a GPU program faulted or the GPU was reset."],
  pdh: ["driver", "Windows GPU counters", "The 'GPU Engine' and 'GPU Process Memory' performance counters that Task Manager reads. They work for every vendor's GPU, which is how GPU Scope sees your AMD integrated GPU too."],
  driver_model: ["driver", "Driver model", "WDDM (Windows-managed, can drive displays) or TCC (compute-only)."],
  compute_mode: ["driver", "Compute mode", "Whether several processes may share the GPU (Default) or only one at a time (Exclusive)."],
  nsight: ["driver", "Nsight Systems / Compute", "NVIDIA's free profilers. Nsight Systems shows a timeline of every kernel and copy a program makes; Nsight Compute dissects a single kernel down to cache hit rates and stall reasons. They need the program launched under them: no tool can silently watch another app's kernels."],

  // ---------------------------------------------------------------- processes
  ptype: ["procs", "C / G / C+G", "C = the process has a compute (CUDA) context on the GPU. G = it has a graphics (DirectX/Vulkan/OpenGL) context. C+G = both. On Windows most windowed apps show C+G because the desktop composites them on the GPU."],
  protected: ["procs", "Protected process", "Windows needs it (desktop, shell, services, drivers) or it's this monitor. GPU Scope will never kill it, even if asked."],
  free_gpu: ["procs", "Free GPU", "Closes the apps you tick that hold GPU memory or contexts, so their VRAM and engines are released. Windows itself keeps a few hundred MB for the desktop no matter what."],

  // ---------------------------------------------------------------- lab
  tflops: ["lab", "TFLOPS", "Trillions of floating-point operations per second. One fused multiply-add (a×b+c) counts as 2. Peak FP32 = CUDA cores × 2 × clock."],
  fp64: ["lab", "FP64 ratio", "GeForce chips have very few 64-bit units: about 1/64 the FP32 rate. Datacenter chips have far more. Your measured ratio is in the compute test."],
  mma: ["lab", "mma.sync (Tensor Core instruction)", "A PTX instruction in which all 32 threads of a warp cooperatively multiply a 16×16 FP16 tile by a 16×8 tile and accumulate: 4096 FLOPs per instruction. GeForce cards run FP16 with FP32 accumulation at half the rate of FP16 accumulation. The test shows both."],
  efficiency: ["lab", "Efficiency", "Measured divided by theoretical. 80–90 % of peak memory bandwidth from a simple copy kernel is excellent; the rest goes to refresh, page switching and the read/write turnaround."],
  launch_overhead: ["lab", "Launch overhead", "Time to start an empty kernel. On Windows (WDDM) it's typically ~5–10 µs. Thousands of tiny kernels lose more time launching than computing, which is why frameworks fuse operations."],
  w_observed: ["week", "Observed time", "Time the PC was switched on and the recorder was running. Gaps longer than three sample intervals (sleep, shutdown) aren't counted, so every percentage is a share of real 'on' time."],
  w_busy: ["week", "Busy", "GPU load at or above 10 %: you (or an app) were really using the GPU."],
  w_rentable: ["week", "Rentable hours", "GPU load under 5 % AND no keyboard or mouse input for at least 10 minutes. This is the time someone else could use the GPU without the owner noticing. It's the supply a GPU-rental network is built on."],
  w_present: ["week", "Idle while you're here", "GPU idle but you're using the PC (browsing, typing). Renting this time out is possible, but the owner might notice lag, so it's counted separately."],
  w_heatmap: ["week", "Availability heatmap", "Each cell is one hour of one weekday. Brighter = a bigger share of that hour was rentable. A renter needs predictable windows, so this pattern matters as much as the total."],
  w_rate: ["week", "Rental rate", "What a renter pays per GPU-hour. Mid-2026 public trackers list an RTX 5070 at roughly $0.08–0.20/hr on community clouds (Salad, Vast.ai). Set it yourself; every number below updates."],
  w_net: ["week", "Net earnings", "gross (hours × rate) − platform fee − the electricity the GPU burns while rented (hours × load watts ÷ 1000 × your price per kWh). Shown with every input, so nothing is hidden."],
  w_load_w: ["week", "Load power", "Watts the GPU draws when fully used: measured from your own full-load samples when there are any, otherwise the power limit (a worst case)."],
  w_node: ["week", "Node card", "What a renter would see about this GPU: measured speed (from the Kernel Lab benchmark), memory, link, and how many hours a day it's typically available. These are measured on the machine, not copied from a spec sheet."],
  w_off: ["week", "Recording gaps", "Every hole in the recording is matched against the Windows power log: shutdown/boot (Kernel-General 13/12), sleep/wake (Kernel-Power 42/107), and restarts without a clean shutdown (Kernel-Power 41: crash, power cut or held power button). A gap with none of these means the PC was on but the recorder wasn't running."],
  e_earn: ["week", "Earn (host agent)", "Turns this PC into a host on a gpu-rewards network. The agent only makes outbound connections (works behind any router), first proves the GPU is real with a challenge the server re-checks, then pulls jobs only when you're away. It signs a usage receipt every minute; you're paid only for signed, verified GPU time."],
  e_proof: ["week", "Proof-of-GPU", "A challenge with a server-chosen random seed: exact integer maths on 65,536 GPU threads plus filling and reading back a block of VRAM. Integer results are bit-identical on every GPU, so the server recomputes them on its CPU. A fake or smaller GPU can't produce the right numbers."],
  e_receipt: ["week", "Signed receipt", "Every minute of a job, this PC signs '(job, time window, measured GPU load)' with its private ed25519 key. The server bills only valid, in-order receipts with real load. Nobody (not even the platform) can forge one for you."],
  w_consent: ["week", "Consent", "Recording starts only after you agree, can be paused or stopped any time, and 'Withdraw & delete' removes everything. Nothing is uploaded: you export a zip and decide who gets it."],
  sustain: ["lab", "Sustained vs burst", "A cold GPU boosts high for the first seconds, then clocks settle as temperature and power stabilise. The sustain test shows that curve."],
};

window.ENGINE_TERM = function (etype) {
  const t = etype.toLowerCase();
  if (t.startsWith("high priority")) return "e_HighPriority";
  if (t.includes("3d")) return "e_3D";
  if (t.includes("compute")) return "e_Compute";
  if (t.includes("copy")) return "e_Copy";
  if (t.includes("encode")) return "e_VideoEncode";
  if (t.includes("jpeg")) return "e_JPEG";
  if (t.includes("decode")) return "e_VideoDecode";
  if (t.includes("codec")) return "e_Codec";
  if (t.includes("ofa")) return "e_OFA";
  if (t.includes("security")) return "e_Security";
  return "e_Other";
};
