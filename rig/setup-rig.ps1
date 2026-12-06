# Rebuilds the studio's local video stack on another Windows PC, the same layout as the studio PC:
#   C:\AI\ComfyUI (+ pinned custom nodes), C:\AI\comfy-env (torch cu128), C:\AI\mpt2-env (torch cu130),
#   C:\AI\ComfyUI\models (per GPU tier), <repo>\.venv, Remotion node_modules, GPU Scope.
#
#   powershell -ExecutionPolicy Bypass -File rig\setup-rig.ps1                 # everything, tier auto-detected
#   powershell -ExecutionPolicy Bypass -File rig\setup-rig.ps1 -Step models    # one step: prereqs|dirs|comfyui|envs|models|node|gpuscope
#   ... -Tier gguf        force a tier (nvfp4 = RTX 50, int8 = RTX 30/40 16 GB+, gguf = 8-12 GB cards)
#   ... -Extras           also build vox-env, openshorts-env, selfcast-env, latentsync-env
#   ... -Wan              also download Wan 2.2 (old silent-clip engine, ~26 GB; LTX replaced it)
# Every step is safe to rerun: downloads resume, finished parts are skipped.
param(
  [ValidateSet("all", "prereqs", "dirs", "comfyui", "envs", "models", "node", "gpuscope")][string]$Step = "all",
  [ValidateSet("auto", "nvfp4", "int8", "gguf")][string]$Tier = "auto",
  [switch]$Extras,
  [switch]$Wan
)
$ErrorActionPreference = "Stop"
$RIG = Split-Path -Parent $MyInvocation.MyCommand.Path
$REPO = (Resolve-Path (Join-Path $RIG "..")).Path
$AI = "C:\AI"
$COMFY = "$AI\ComfyUI"
$M = "$COMFY\models"
$PY312 = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
# Pins = the studio PC on 2026-12-07 (ComfyUI commit of 2026-11-21).
$COMFY_PIN = "5df2ce62f1408572c18a12a3aefee326cd2305a5"
$NODES = @(
  @("ComfyUI-GGUF", "https://github.com/city96/ComfyUI-GGUF.git", "6ea2651e7df66d7585f6ffee804b20e92fb38b8a"),
  @("ComfyUI-VideoHelperSuite", "https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git", "4d907bee61e92c2e65af3bd6383a4e4d356126d1"),
  @("ComfyUI-Frame-Interpolation", "https://github.com/Fannovel16/ComfyUI-Frame-Interpolation.git", "26545cc2dd95bc3d27f056016300673bdeee78f5")
)

function Say($t) { Write-Host "`n=== $t" -ForegroundColor Cyan }
function Run($exe, [string[]]$a) { & $exe @a; if ($LASTEXITCODE -ne 0) { throw "failed ($LASTEXITCODE): $exe $($a -join ' ')" } }

function Get-Tier {
  if ($Tier -ne "auto") { return $Tier }
  $q = (& nvidia-smi --query-gpu=memory.total,compute_cap --format=csv,noheader,nounits | Select-Object -First 1) -split ",\s*"
  $vram = [int]$q[0] / 1024; $cc = [double]$q[1]
  if ($cc -ge 12) { "nvfp4" } elseif ($vram -ge 15) { "int8" } else { "gguf" }
}
function Get-DriverMajor { [double](((& nvidia-smi --query-gpu=driver_version --format=csv,noheader) | Select-Object -First 1) -replace "^(\d+\.\d+).*", '$1') }

# ------------------------------------------------------------------ 1. prereqs
function Step-Prereqs {
  Say "prereqs (winget): Git, Python 3.12, Node 24 LTS, VC++ runtime, rclone"
  $pkgs = @(
    @("git", "Git.Git"), @("node", "OpenJS.NodeJS.LTS"), @("rclone", "Rclone.Rclone")
  )
  foreach ($p in $pkgs) { if (-not (Get-Command $p[0] -ErrorAction SilentlyContinue)) { winget install -e --id $p[1] --accept-source-agreements --accept-package-agreements } }
  if (-not (Test-Path $PY312)) { winget install -e --id Python.Python.3.12 --scope user --accept-source-agreements --accept-package-agreements }
  winget install -e --id Microsoft.VCRedist.2015+.x64 --accept-source-agreements --accept-package-agreements 2>$null | Out-Null
  if (-not (Test-Path $PY312)) { throw "Python 3.12 not at $PY312 (open a new terminal after winget, or install python.org 3.12 for this user)" }
  "Python: $(& $PY312 --version)   (close + reopen the terminal if git/node were just installed)"
}

# ------------------------------------------------------------------ 2. dirs
function Step-Dirs {
  Say "folders"
  New-Item -ItemType Directory -Force $AI, "$AI\condcache", "$AI\mpt2-cache", "$AI\mpt2-raw", "$AI\wheels" | Out-Null
  # Several engines default their raw folders to D:\<show>-raw. No D: here -> map D: to C:\StudioD (also at every logon).
  if (-not (Test-Path "D:\")) {
    New-Item -ItemType Directory -Force C:\StudioD | Out-Null
    subst D: C:\StudioD
    Set-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" -Name "StudioD" -Value "subst D: C:\StudioD"
    "mapped D: -> C:\StudioD (undo: subst D: /d, and remove HKCU Run 'StudioD')"
  } else { "D: exists: raw renders will go to D:\<show>-raw (fine on an HDD; models stay on C:)" }
}

# ------------------------------------------------------------------ 3. ComfyUI + nodes
function Step-Comfy {
  Say "ComfyUI @ $($COMFY_PIN.Substring(0,8)) + custom nodes"
  if (-not (Test-Path "$COMFY\main.py")) { Run git @("clone", "https://github.com/comfyanonymous/ComfyUI.git", $COMFY) }
  Run git @("-C", $COMFY, "fetch", "--quiet", "origin")
  Run git @("-C", $COMFY, "checkout", "--quiet", $COMFY_PIN)
  foreach ($n in $NODES) {
    $d = "$COMFY\custom_nodes\$($n[0])"
    if (-not (Test-Path $d)) { Run git @("clone", "--quiet", $n[1], $d) }
    Run git @("-C", $d, "fetch", "--quiet", "origin"); Run git @("-C", $d, "checkout", "--quiet", $n[2])
  }
  # Studio-only nodes (MPT2 copies its own mpt2_nodes on every start via MPT2/engine/comfyctl.py)
  Copy-Item "$RIG\comfy_nodes\*" "$COMFY\custom_nodes\" -Recurse -Force -Exclude __pycache__
  Copy-Item "$REPO\MPT2\comfy_nodes\mpt2_nodes" "$COMFY\custom_nodes\" -Recurse -Force -Exclude __pycache__
  "nodes: " + ((Get-ChildItem "$COMFY\custom_nodes" -Directory | Where-Object Name -ne "__pycache__").Name -join ", ")
}

# ------------------------------------------------------------------ 4. Python envs
function New-Env($dir, $req, $index, [string[]]$first = @()) {
  $py = "$dir\Scripts\python.exe"
  if (-not (Test-Path $py)) { Run $PY312 @("-m", "venv", $dir) }
  Run $py @("-m", "pip", "install", "-q", "--upgrade", "pip")
  if ($first.Count) { Run $py (@("-m", "pip", "install", "-q", "--index-url", $index, "--extra-index-url", "https://pypi.org/simple") + $first) }
  # --no-deps: the files are complete freezes of the studio envs, so this reproduces them exactly
  $a = @("-m", "pip", "install", "-q", "--no-deps", "-r", $req)
  if ($index) { $a += @("--extra-index-url", $index) }
  Run $py $a
  "  $dir ready: " + (& $py -c "import sys; print(sys.version.split()[0])")
}
function Step-Envs {
  Say "Python envs (Python 3.12.10 venvs, exact versions from rig\requirements)"
  $R = "$RIG\requirements"
  "repo .venv (assembly, edge-tts, whisper, imageio-ffmpeg, MoneyPrinterTurbo app)"
  New-Env "$REPO\.venv" "$R\repo-venv.txt" ""
  "comfy-env (ComfyUI, torch 2.11 cu128)"
  New-Env "$AI\comfy-env" "$R\comfy-env-cu128.txt" "https://download.pytorch.org/whl/cu128"
  "  SageAttention (optional speed-up): needs a matching wheel from github.com/woct0rdho/SageAttention/releases"
  if ((Get-DriverMajor) -ge 580) {
    "mpt2-env (ComfyUI, torch 2.11 cu130: fused NVFP4 kernels on RTX 50; also the default env when present)"
    New-Env "$AI\mpt2-env" "$R\mpt2-env-cu130.txt" "https://download.pytorch.org/whl/cu130" @("torch==2.11.0+cu130", "torchaudio==2.11.0+cu130")
  } else { "skip mpt2-env: driver < 580 cannot run cu130 (update the driver to get it)" }
  if ($Extras) {
    "vox-env (voxstyle cutouts)";        New-Env "$AI\vox-env" "$R\vox-env.txt" ""
    "openshorts-env (clipper)";          New-Env "$AI\openshorts-env" "$R\openshorts-env.txt" "https://download.pytorch.org/whl/cu128"
    "selfcast-env";                      New-Env "$AI\selfcast-env" "$R\selfcast-env.txt" "https://download.pytorch.org/whl/cu128"
    "latentsync-env";                    New-Env "$AI\latentsync-env" "$R\latentsync-env.txt" "https://download.pytorch.org/whl/cu128"
  }
  & "$AI\comfy-env\Scripts\python.exe" -c "import torch; print('  torch', torch.__version__, 'cuda ok:', torch.cuda.is_available(), torch.cuda.get_device_name() if torch.cuda.is_available() else '')"
}

# ------------------------------------------------------------------ 5. models
function Get-HF($repo, $path, $sub) {
  $dir = "$M\$sub"; New-Item -ItemType Directory -Force $dir | Out-Null
  $out = Join-Path $dir (Split-Path $path -Leaf)
  $url = "https://huggingface.co/$repo/resolve/main/$path"
  for ($try = 0; $try -lt 8; $try++) {
    & curl.exe -L -s -S --retry 5 -C - -o $out $url
    if ($LASTEXITCODE -eq 0 -or $LASTEXITCODE -eq 33) { break }      # 33 = already complete (range not satisfiable)
    Start-Sleep 5
  }
  "  {0,-75} {1,6:N2} GB" -f (Split-Path $path -Leaf), ((Get-Item $out).Length / 1GB)
}
function Step-Models {
  $t = Get-Tier
  Say "models for tier '$t' -> $M  (resumable; ~75 GB core)"
  $L = "comfyicu/LTX-2.5"
  # Z-Image-Turbo stills (every show)
  Get-HF "Comfy-Org/z_image_turbo" "split_files/diffusion_models/z_image_turbo_bf16.safetensors" "diffusion_models"
  Get-HF "Comfy-Org/z_image_turbo" "split_files/text_encoders/qwen_3_4b_fp8_mixed.safetensors" "text_encoders"
  Get-HF "Comfy-Org/z_image_turbo" "split_files/vae/ae.safetensors" "vae"
  # LTX-2.5 video + audio (realdrama, MPT2, memelive, animalcam, selfcast, beat-films-flayel, gpu mesh)
  Get-HF $L "vae/ltx-2.5-video-vae-bf16.safetensors" "vae"
  Get-HF $L "vae/ltx-2.5-audio-vae-bf16.safetensors" "vae"
  Get-HF $L "latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors" "latent_upscale_models"
  Get-HF $L "model_patches/ltx-2.5-duration-head-bf16.safetensors" "model_patches"
  Get-HF $L "text_encoders/gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors" "text_encoders"
  switch ($t) {
    "nvfp4" { Get-HF $L "diffusion_models/ltx-2.5-22b-distilled-transformer-nvfp4.safetensors" "diffusion_models"; $dit = $null }
    "int8"  { Get-HF $L "diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors" "diffusion_models"; $dit = "ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors" }
    "gguf"  { Get-HF "unsloth/LTX-2.5-GGUF" "distilled/ltx-2.5-22b-distilled-Q4_K_M.gguf" "unet"; $dit = "ltx-2.5-22b-distilled-Q4_K_M.gguf" }
  }
  [Environment]::SetEnvironmentVariable("MPT_LTX_DIT", $dit, "User")
  $env:MPT_LTX_DIT = $dit
  "  MPT_LTX_DIT = $(if ($dit) { $dit } else { '(unset: NVFP4 default)' })  (user env var; new terminals see it)"
  # Qwen-Image-Edit-2511 (face pass, prop fixes, wildbound evolutions, selfcast frames)
  Get-HF "Comfy-Org/Qwen-Image_ComfyUI" "split_files/vae/qwen_image_vae.safetensors" "vae"
  Get-HF "Comfy-Org/Qwen-Image_ComfyUI" "split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors" "text_encoders"
  Get-HF "lightx2v/Qwen-Image-Edit-2511-Lightning" "Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors" "loras"
  Get-HF "unsloth/Qwen-Image-Edit-2511-GGUF" "qwen-image-edit-2511-Q5_K_M.gguf" "unet"
  # RealESRGAN x2 (Wan path upscale)
  $esr = "$M\upscale_models\RealESRGAN_x2plus.pth"
  if (-not (Test-Path $esr)) { New-Item -ItemType Directory -Force "$M\upscale_models" | Out-Null; & curl.exe -L -s -S -o $esr "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.1/RealESRGAN_x2plus.pth" }
  if ($Wan) {
    "Wan 2.2 I2V (old silent engine)"
    Get-HF "Comfy-Org/Wan_2.2_ComfyUI_Repackaged" "split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors" "text_encoders"
    Get-HF "Comfy-Org/Wan_2.2_ComfyUI_Repackaged" "split_files/vae/wan_2.1_vae.safetensors" "vae"
    Get-HF "lightx2v/Wan2.2-Distill-Loras" "wan2.2_i2v_A14b_high_noise_lora_rank64_lightx2v_4step_1022.safetensors" "loras"
    Get-HF "lightx2v/Wan2.2-Distill-Loras" "wan2.2_i2v_A14b_low_noise_lora_rank64_lightx2v_4step_1022.safetensors" "loras"
    Get-HF "QuantStack/Wan2.2-I2V-A14B-GGUF" "HighNoise/Wan2.2-I2V-A14B-HighNoise-Q4_K_M.gguf" "unet"
    Get-HF "QuantStack/Wan2.2-I2V-A14B-GGUF" "LowNoise/Wan2.2-I2V-A14B-LowNoise-Q4_K_M.gguf" "unet"
  }
}

# ------------------------------------------------------------------ 6. Remotion / Node
function Step-Node {
  Say "Node: Remotion installs (3 real installs, the other motion folders share them by junction)"
  foreach ($d in "recaphub-promo\motion", "flayel-videos\motion", "instavideos\motion") {
    Push-Location "$REPO\$d"; try { if (Test-Path package-lock.json) { npm ci --no-audit --no-fund } else { npm install --no-audit --no-fund } } finally { Pop-Location }
  }
  $junctions = @{
    "beat-films\motion" = "recaphub-promo\motion"; "beat-films-v2\motion" = "recaphub-promo\motion"
    "beat-films-flayel\motion" = "recaphub-promo\motion"; "design-work\motion" = "recaphub-promo\motion"
    "flayel-videos\2026-11-14\motion" = "flayel-videos\motion"; "recaphub-videos\motion" = "flayel-videos\motion"
    "recaphub-videos\2026-11-14\motion" = "flayel-videos\motion"
    "viral-shorts\motion" = "instavideos\motion"; "weapon-wars\motion" = "instavideos\motion"
  }
  foreach ($k in $junctions.Keys) {
    $link = "$REPO\$k\node_modules"; $target = "$REPO\$($junctions[$k])\node_modules"
    if ((Test-Path "$REPO\$k") -and -not (Test-Path $link)) { New-Item -ItemType Junction -Path $link -Target $target | Out-Null; "  junction $k\node_modules" }
  }
  "Remotion downloads its headless Chrome on the first render."
}

# ------------------------------------------------------------------ 7. GPU Scope + host kit
function Step-GpuScope {
  Say "GPU Scope (GPU monitor + every GPU process + Earn page) -> $AI\GPUScope"
  New-Item -ItemType Directory -Force "$AI\GPUScope" | Out-Null
  $exe = "$AI\GPUScope\GPUScope.exe"
  $url = "https://github.com/nitishmeswal/MoneyPrinterTurbo/releases/download/gpuscope-v1.3/GPUScope.exe"
  & curl.exe -L -s -S -f -o $exe $url
  if ($LASTEXITCODE -ne 0) {
    "release download failed -> building from source (gpu-scope\build.ps1)"
    Push-Location "$REPO\gpu-scope"
    try {
      if (-not (Test-Path .venv\Scripts\python.exe)) { Run $PY312 @("-m", "venv", ".venv") }
      Run .venv\Scripts\python.exe @("-m", "pip", "install", "-q", "-r", "requirements.txt")
      & .\build.ps1 -Out "$AI\GPUScope"
    } finally { Pop-Location }
  }
  Copy-Item "$REPO\gpu-scope\host-kit" "$AI\GPUScope\" -Recurse -Force
  Copy-Item "$REPO\gpu-scope\FOR-FRIENDS.txt" "$AI\GPUScope\" -Force -ErrorAction SilentlyContinue
  "GPU Scope: $exe   (selftest: GPUScope.exe --selftest)"
  "Mesh host: powershell -ExecutionPolicy Bypass -File $AI\GPUScope\host-kit\setup-host.ps1 -ComfyDir $COMFY -Python $AI\comfy-env\Scripts\python.exe"
}

switch ($Step) {
  "prereqs" { Step-Prereqs } "dirs" { Step-Dirs } "comfyui" { Step-Comfy } "envs" { Step-Envs }
  "models" { Step-Models } "node" { Step-Node } "gpuscope" { Step-GpuScope }
  "all" { Step-Prereqs; Step-Dirs; Step-Comfy; Step-Envs; Step-Models; Step-Node; Step-GpuScope
          Say "done. Next: .venv\Scripts\python.exe rig\smoke.py   (first still + first LTX clip, timings -> rig\reports)" }
}
