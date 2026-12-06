# Render the Flayel beat-films (1080x1920, 30 fps, song only) and master the audio to -14 LUFS.
#   powershell -File beat-films-flayel\render.ps1 A01-noir | A03 (one topic) | noir (one world) [-Skip]
# Output: beat-films-flayel\out\<id>.mp4   (plan first: .venv\Scripts\python.exe beat-films-flayel\plan.py)
[CmdletBinding(PositionalBinding = $false)]
param([switch]$Skip, [int]$Concurrency = 8, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Ids)
$here = $PSScriptRoot
$ff = Join-Path (Split-Path $here) '.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe'
New-Item -ItemType Directory -Force "$here\out" | Out-Null
Push-Location "$here\motion"
# ONE bundle per run (2026-12-02: each `remotion render src/index.ts` left a 2.34 GB webpack bundle in %TEMP% (public/ is
# copied in) and 128 of them filled C: mid-queue). Bundle once, render every film from it, delete it at the end.
$bundle = Join-Path $here "motion\_bundle_$PID"
& .\node_modules\.bin\remotion.cmd bundle src/index.ts --out-dir $bundle --log=error 2>&1 | Select-Object -Last 3
if (-not (Test-Path "$bundle\index.html")) { "FAILED bundle"; Pop-Location; exit 1 }
foreach ($p in (Get-ChildItem "$here\motion\src\plans\*.json" | Sort-Object Name)) {
  $id = $p.BaseName
  $comp = $id
  if ($Ids -and -not ($Ids | Where-Object { $id -like "$_*" -or $id -like "*-$_" })) { continue }
  if ($Skip -and (Test-Path (Join-Path $here "out\$id.mp4"))) { "skip $id"; continue }
  # out\PAUSE = hand the RAM to an LTX run (Gemma + DiT streaming timed out next to 8 Remotion workers, 2026-12-02)
  while (Test-Path (Join-Path $here 'out\PAUSE')) { Start-Sleep 15 }
  $t0 = Get-Date
  $raw = Join-Path $here "out\_$id-raw.mp4"
  # a transient asset 404 under heavy load (2026-12-02: bird.png) fails a render: retry up to twice
  for ($try = 1; $try -le 3 -and -not (Test-Path $raw); $try++) {
    & .\node_modules\.bin\remotion.cmd render $bundle $comp $raw --codec h264 --video-bitrate 16M --x264-preset medium --audio-codec aac --audio-bitrate 320k --concurrency $Concurrency --gl=angle --timeout 120000 --log=error 2>&1 | Select-Object -Last 3
  }
  if (-not (Test-Path $raw)) { "FAILED render $id"; continue }
  $final = Join-Path $here "out\$id.mp4"
  & $ff -v error -y -i $raw -map 0 -c:v copy -af loudnorm=I=-14:TP=-1.2:LRA=11 -c:a aac -b:a 320k -ar 48000 -movflags +faststart $final
  if (-not (Test-Path $final)) { "FAILED master $id"; continue }
  Remove-Item $raw
  "done {0}  ({1:N0}s)" -f $final, ((Get-Date) - $t0).TotalSeconds
}
Remove-Item $bundle -Recurse -Force -ErrorAction SilentlyContinue
Pop-Location
