# Render the design-work style references.
#   powershell -File design-work\render.ps1                 # all, final (motion blur on flagged shots, audio at -16 LUFS)
#   powershell -File design-work\render.ps1 S01 S04         # just these
#   powershell -File design-work\render.ps1 -Draft S01      # quick, no motion blur, out\draft\
# Outputs: design-work\out\<ID>-<slug>.mp4
[CmdletBinding(PositionalBinding = $false)]
param([switch]$Draft, [int]$Samples = 6, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Ids)
$here = $PSScriptRoot
$ff = Join-Path (Split-Path $here) '.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe'
$slugs = @{
  S01 = 'hook-word-slam'; S02 = 'hook-zoom-through-letter'; S03 = 'hook-redacted-reveal'; S04 = 'hook-odometer-counter'; S05 = 'hook-notification-stack'
  S06 = 'anim-swiss-editorial-grid'; S07 = 'anim-liquid-morph'; S08 = 'anim-3d-card-stack'; S09 = 'anim-line-draw-infographic'; S10 = 'anim-isometric-build'
  S11 = 'anim-particle-assemble'; S12 = 'broll-documentary-kenburns'; S13 = 'broll-screen-autozoom'; S14 = 'broll-map-route'; S15 = 'broll-chart-callouts'
  S16 = 'broll-footage-in-type'; S17 = 'cut-whip-pan-chain'; S18 = 'cut-shape-match'; S19 = 'cut-beat-montage-ramp'; S20 = 'cut-captions-punch-in'
  S21 = 'morph-shape-shifter'; S22 = 'morph-cell-division'; S23 = 'morph-plucked-strings'; S24 = 'morph-ripple-field'; S25 = 'morph-jelly-type'
  S26 = 'morph-ferrofluid'; S27 = 'morph-pendulum-wave'; S28 = 'morph-generative-growth'; S29 = 'morph-halftone-field'; S30 = 'morph-paper-fold'
}
if (-not $Ids) { $Ids = $slugs.Keys | Sort-Object }
$outDir = if ($Draft) { Join-Path $here 'out\draft' } else { Join-Path $here 'out' }
New-Item -ItemType Directory -Force $outDir | Out-Null
$props = Join-Path $outDir '_props.json'
if ($Draft) { '{}' | Set-Content $props -Encoding ascii } else { "{`"mb`":true,`"samples`":$Samples}" | Set-Content $props -Encoding ascii }
Push-Location "$here\motion"
foreach ($id in $Ids) {
  $t0 = Get-Date
  $raw = Join-Path $outDir "_$id-raw.mp4"
  $final = Join-Path $outDir "$id-$($slugs[$id]).mp4"
  $crf = if ($Draft) { 23 } else { 16 }
  & .\node_modules\.bin\remotion.cmd render src/index.ts $id $raw --codec h264 --crf $crf --concurrency 8 --gl=angle "--props=$props" --log=error 2>&1 | Select-Object -Last 3
  if (-not (Test-Path $raw)) { "FAILED render $id"; continue }
  & $ff -v error -y -i $raw -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 256k -movflags +faststart $final
  if (Test-Path $final) { Remove-Item $raw; "done {0}  ({1:N0}s)" -f $final, ((Get-Date) - $t0).TotalSeconds } else { "FAILED master $id" }
}
Remove-Item $props -ErrorAction SilentlyContinue
Pop-Location
