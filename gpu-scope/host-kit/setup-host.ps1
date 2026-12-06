# GPU mesh host setup: prepares a ComfyUI so this PC can run rented LTX-2.5 video clips.
#
#   powershell -ExecutionPolicy Bypass -File setup-host.ps1 -ComfyDir "C:\ComfyUI_windows_portable\ComfyUI"
#
# What it does (rerun any time; downloads resume):
#   1. copies the gpumesh node (safe loader for pre-encoded prompts) into ComfyUI\custom_nodes
#   2. installs ComfyUI-VideoHelperSuite (writes the mp4 with sound) and its Python requirements
#   3. downloads the LTX-2.5 video files (~20 GB). NOT the 14 GB text encoder: renters send prompts pre-encoded.
#   4. writes start-rented-comfyui.bat: a separate ComfyUI on port 8189 with its own input/output folders,
#      so rented jobs never touch your own ComfyUI or your files.
#
# Put ComfyUI on an SSD/NVMe drive: loading these models from a hard disk is ~400x slower.
#
# The video model file depends on the card (-Dit auto picks it from nvidia-smi):
#   RTX 50-series            -> nvfp4 (17.4 GB)  ltx-2.5-22b-distilled-transformer-nvfp4.safetensors
#   RTX 30/40, 16 GB or more -> int8  (20.0 GB)  ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors
#   RTX 30/40, 8-12 GB       -> gguf  (12.6 GB)  ltx-2.5-22b-distilled-Q4_K_M.gguf (needs ComfyUI-GGUF; installed here)
# Tell the renter which one you have: mpt_clip.py --dit <file> --vram <GB>.
param(
  [Parameter(Mandatory = $true)][string]$ComfyDir,
  [string]$Python = "",
  [ValidateSet("auto", "nvfp4", "int8", "gguf")][string]$Dit = "auto"
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$ComfyDir = (Resolve-Path $ComfyDir).Path
if (-not (Test-Path (Join-Path $ComfyDir "main.py"))) { throw "$ComfyDir has no main.py: point -ComfyDir at the folder that contains ComfyUI's main.py" }

if (-not $Python) {
  foreach ($c in @((Join-Path $ComfyDir "..\python_embeded\python.exe"), (Join-Path $ComfyDir ".venv\Scripts\python.exe"), (Join-Path $ComfyDir "venv\Scripts\python.exe"))) {
    if (Test-Path $c) { $Python = (Resolve-Path $c).Path; break }
  }
}
if (-not $Python -or -not (Test-Path $Python)) { throw "Could not find ComfyUI's python.exe: pass -Python C:\path\to\python.exe" }
"ComfyUI: $ComfyDir"
"Python : $Python"

# 0. disk space
$drive = (Get-Item $ComfyDir).PSDrive
$freeGB = [math]::Round($drive.Free / 1GB, 1)
"Free space on ${drive}: $freeGB GB"
if ($freeGB -lt 25) { throw "Need about 25 GB free on ${drive}: for the models" }

# 1. gpumesh node
$cn = Join-Path $ComfyDir "custom_nodes"
Copy-Item (Join-Path $here "comfyui\gpumesh_nodes") $cn -Recurse -Force
"[1/4] gpumesh node installed"

# 2. VideoHelperSuite
$vhs = Join-Path $cn "ComfyUI-VideoHelperSuite"
if (-not (Test-Path $vhs)) {
  if (Get-Command git -ErrorAction SilentlyContinue) {
    git clone --depth 1 https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite $vhs
  } else {
    $zip = Join-Path $env:TEMP "vhs.zip"
    Invoke-WebRequest "https://codeload.github.com/Kosinkadink/ComfyUI-VideoHelperSuite/zip/refs/heads/main" -OutFile $zip -UseBasicParsing
    Expand-Archive $zip $cn -Force
    Rename-Item (Join-Path $cn "ComfyUI-VideoHelperSuite-main") "ComfyUI-VideoHelperSuite"
  }
}
& $Python -m pip install -q -r (Join-Path $vhs "requirements.txt")
"[2/4] VideoHelperSuite ready"

# 3. LTX-2.5 models (ungated mirror with the official file names; LTX-2.x Community License)
$M = Join-Path $ComfyDir "models"
$R = "comfyicu/LTX-2.5"
if ($Dit -eq "auto") {
  $q = (& nvidia-smi --query-gpu=name,memory.total,compute_cap --format=csv,noheader,nounits | Select-Object -First 1) -split ",\s*"
  $vram = [int]$q[1] / 1024; $cc = [double]$q[2]
  $Dit = if ($cc -ge 12) { "nvfp4" } elseif ($vram -ge 15) { "int8" } else { "gguf" }
  "GPU: $($q[0]), $([math]::Round($vram)) GB, compute $cc -> video model: $Dit"
}
$ditFile = @{
  nvfp4 = @($R, "diffusion_models/ltx-2.5-22b-distilled-transformer-nvfp4.safetensors", "diffusion_models")
  int8  = @($R, "diffusion_models/ltx-2.5-22b-distilled-transformer-comfy-int8-convrot.safetensors", "diffusion_models")
  gguf  = @("unsloth/LTX-2.5-GGUF", "distilled/ltx-2.5-22b-distilled-Q4_K_M.gguf", "unet")
}[$Dit]
if ($Dit -eq "gguf" -and -not (Test-Path (Join-Path $cn "ComfyUI-GGUF"))) {
  git clone --depth 1 https://github.com/city96/ComfyUI-GGUF (Join-Path $cn "ComfyUI-GGUF")
  & $Python -m pip install -q -r (Join-Path $cn "ComfyUI-GGUF\requirements.txt")
}
$files = @(
  @($R, "vae/ltx-2.5-video-vae-bf16.safetensors", "vae"),
  @($R, "vae/ltx-2.5-audio-vae-bf16.safetensors", "vae"),
  @($R, "latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors", "latent_upscale_models"),
  $ditFile
)
foreach ($f in $files) {
  $repo, $path, $sub = $f
  $dir = Join-Path $M $sub
  New-Item -ItemType Directory -Force $dir | Out-Null
  $out = Join-Path $dir (Split-Path $path -Leaf)
  if ((Test-Path $out) -and (Get-Item $out).Length -gt 100MB -and $path -match "transformer|gguf") { "    {0} already here" -f (Split-Path $path -Leaf); continue }
  $url = "https://huggingface.co/$repo/resolve/main/$path"
  for ($try = 0; $try -lt 8; $try++) {
    & curl.exe -L -s -S --retry 5 -C - -o $out $url
    if ($LASTEXITCODE -eq 0) { break }
    Start-Sleep 5
  }
  "    {0}  {1:N2} GB" -f (Split-Path $path -Leaf), ((Get-Item $out).Length / 1GB)
}
"[3/4] LTX-2.5 models downloaded"

# 4. start script for the rented ComfyUI (port 8189, separate folders)
$work = Join-Path $env:LOCALAPPDATA "GPUMesh"
foreach ($d in "input", "output", "temp") { New-Item -ItemType Directory -Force (Join-Path $work $d) | Out-Null }
$bat = Join-Path $here "start-rented-comfyui.bat"
$lines = @(
  "@echo off",
  "rem Rented-jobs ComfyUI: port 8189, its own input/output folders. Leave this window open while you earn.",
  "`"$Python`" `"$ComfyDir\main.py`" --listen 127.0.0.1 --port 8189 --disable-auto-launch --input-directory `"$work\input`" --output-directory `"$work\output`" --temp-directory `"$work\temp`""
)
Set-Content -Path $bat -Value $lines -Encoding ASCII
"[4/4] wrote $bat"
""
"Next: double-click start-rented-comfyui.bat, then open GPU Scope > Earn and press Join."
"Tell the renter: --dit $(Split-Path $ditFile[1] -Leaf)"
