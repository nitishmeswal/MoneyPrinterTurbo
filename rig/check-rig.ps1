# Hardware + software check for a studio rig. Changes nothing; writes rig\reports\<gpu>-check.json.
#   powershell -ExecutionPolicy Bypass -File rig\check-rig.ps1
# Prints the model tier this PC should use (nvfp4 / int8 / gguf) and every blocker it finds.
$ErrorActionPreference = "Continue"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$r = [ordered]@{ checked = (Get-Date).ToString("s"); blockers = @(); warnings = @() }

# GPU
$smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
if ($smi) {
  $q = (& nvidia-smi --query-gpu=name,memory.total,compute_cap,driver_version,pcie.link.gen.max,pcie.link.width.max,power.limit --format=csv,noheader,nounits | Select-Object -First 1) -split ",\s*"
  $r.gpu = $q[0]; $r.vramGB = [math]::Round([int]$q[1] / 1024, 1); $r.computeCap = [double]$q[2]; $r.driver = $q[3]
  $r.pcie = "Gen$($q[4]) x$($q[5])"; $r.powerLimitW = $q[6]
  $drv = [double]($q[3] -replace "^(\d+\.\d+).*", '$1')
  $r.cudaEnvs = @(); if ($drv -ge 570) { $r.cudaEnvs += "cu128" }; if ($drv -ge 580) { $r.cudaEnvs += "cu130" }
  if ($drv -lt 570) { $r.blockers += "NVIDIA driver $($q[3]) is too old: install the latest Game Ready / Studio driver (570+, 580+ for cu130)" }
  $r.tier = if ($r.computeCap -ge 12) { "nvfp4" } elseif ($r.vramGB -ge 15) { "int8" } elseif ($r.vramGB -ge 7.5) { "gguf" } else { "stills-only" }
  if ($r.tier -eq "stills-only") { $r.blockers += "Under 8 GB VRAM: LTX video will not fit; Z-Image stills and code-only engines still work" }
} else { $r.blockers += "nvidia-smi not found: no NVIDIA GPU or no driver installed"; $r.tier = "none" }

# RAM, CPU, OS
$cs = Get-CimInstance Win32_ComputerSystem; $os = Get-CimInstance Win32_OperatingSystem
$r.ramGB = [math]::Round($cs.TotalPhysicalMemory / 1GB, 1)
$r.cpu = (Get-CimInstance Win32_Processor | Select-Object -First 1).Name.Trim()
$r.os = "$($os.Caption) $($os.BuildNumber)"
if ($r.ramGB -lt 30) { $r.blockers += "RAM $($r.ramGB) GB: the 22B video model + 12B text encoder need 32 GB (64 GB is comfortable)" }
elseif ($r.ramGB -lt 60) { $r.warnings += "RAM $($r.ramGB) GB works but the pagefile gets used; keep a 32 GB+ pagefile on the NVMe" }
$pf = Get-CimInstance Win32_PageFileUsage -ErrorAction SilentlyContinue
$r.pagefileGB = [math]::Round((($pf | Measure-Object AllocatedBaseSize -Sum).Sum) / 1024, 1)

# Disks: which letters are SSD/NVMe vs HDD, free space
$r.drives = @()
foreach ($v in Get-Volume | Where-Object { $_.DriveLetter -and $_.DriveType -eq "Fixed" }) {
  $media = "?"
  try {
    $disk = Get-Partition -DriveLetter $v.DriveLetter -ErrorAction Stop | Get-Disk
    $pd = Get-PhysicalDisk | Where-Object { $_.DeviceId -eq "$($disk.Number)" }
    $media = "$($pd.MediaType)/$($pd.BusType)"
  } catch {}
  $r.drives += [ordered]@{ letter = "$($v.DriveLetter):"; freeGB = [math]::Round($v.SizeRemaining / 1GB); sizeGB = [math]::Round($v.Size / 1GB); media = $media }
}
$c = $r.drives | Where-Object { $_.letter -eq "C:" }
if ($c -and $c.freeGB -lt 130) { $r.blockers += "C: has $($c.freeGB) GB free: models + envs need ~130 GB on C: (must be SSD/NVMe, never an HDD)" }
if ($c -and $c.media -match "HDD") { $r.blockers += "C: is a hard disk: models load ~400x slower from an HDD" }
$r.hasD = [bool]($r.drives | Where-Object { $_.letter -eq "D:" })
if (-not $r.hasD) { $r.warnings += "No D: drive: setup-rig.ps1 maps D: to C:\StudioD (several engines write raw files to D:\<show>-raw)" }

# Tools
function Ver($cmd, $arg) { try { $o = & $cmd $arg 2>$null | Select-Object -First 1; "$o".Trim() } catch { $null } }
$r.git = Ver git "--version"; $r.node = Ver node "--version"; $r.winget = Ver winget "--version"
$py = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
$r.python312 = if (Test-Path $py) { Ver $py "--version" } else { $null }
$r.claude = Ver claude "--version"; $r.gh = Ver gh "--version"
foreach ($t in "git", "node", "python312") { if (-not $r[$t]) { $r.warnings += "$t missing: setup-rig.ps1 -Step prereqs installs it with winget" } }
$r.cudaToolkit = [bool]$env:CUDA_PATH
$repo = (Resolve-Path (Join-Path $here "..")).Path      # not stored in the report (it contains the Windows user name)
$r.existing = [ordered]@{ comfyui = (Test-Path C:\AI\ComfyUI\main.py); comfyEnv = (Test-Path C:\AI\comfy-env\Scripts\python.exe); mpt2Env = (Test-Path C:\AI\mpt2-env\Scripts\python.exe); repoVenv = (Test-Path (Join-Path $repo ".venv\Scripts\python.exe")); MPT_LTX_DIT = [Environment]::GetEnvironmentVariable("MPT_LTX_DIT", "User") }

# Report
$dir = Join-Path $here "reports"; New-Item -ItemType Directory -Force $dir | Out-Null
$slug = (($r.gpu -replace "NVIDIA|GeForce", "").Trim() -replace "[^A-Za-z0-9]+", "-").ToLower()
$out = Join-Path $dir "$slug-check.json"
$r | ConvertTo-Json -Depth 5 | Out-File -Encoding utf8 $out
""
"GPU      : $($r.gpu)  $($r.vramGB) GB  compute $($r.computeCap)  driver $($r.driver)  $($r.pcie)"
"RAM      : $($r.ramGB) GB  (pagefile $($r.pagefileGB) GB)    CPU: $($r.cpu)"
"Drives   : " + (($r.drives | ForEach-Object { "$($_.letter) $($_.freeGB)/$($_.sizeGB) GB free $($_.media)" }) -join " | ")
"Tools    : git=$($r.git) node=$($r.node) python3.12=$($r.python312) claude=$($r.claude)"
"TIER     : $($r.tier)   (video model: " + @{ nvfp4 = "NVFP4, same as the studio PC"; int8 = "INT8 22B, 20 GB"; gguf = "GGUF Q4_K_M 22B, 12.6 GB, streamed"; "stills-only" = "none"; none = "none" }[$r.tier] + ")"
foreach ($b in $r.blockers) { "BLOCKER  : $b" }
foreach ($w in $r.warnings) { "warning  : $w" }
"report   : $out"
