# Render the beat-films v2 (one visual world per song; full songs, 1080x1920, 30 fps) + chapters + ready clips.
#   powershell -File beat-films-v2\render.ps1               # all 20
#   powershell -File beat-films-v2\render.ps1 F06 F09       # just these
#   powershell -File beat-films-v2\render.ps1 -Skip         # skip films whose final mp4 already exists
# Outputs:
#   beat-films-v2\out\<id>-<template>.mp4          the full film, song audio, a chapter per block (scene)
#   beat-films-v2\out\clips\<id>-hook-15s.mp4      first 15 s (the hook)
#   beat-films-v2\out\clips\<id>-drop-20s.mp4      1 bar before the biggest drop + 20 s
#   beat-films-v2\out\clips\<id>-peak-30s.mp4      the loudest 30 s that starts on a block
[CmdletBinding(PositionalBinding = $false)]
param([switch]$Skip, [int]$Concurrency = 10, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Ids)
$here = $PSScriptRoot
$ff = Join-Path (Split-Path $here) '.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe'
$plans = Get-ChildItem "$here\motion\src\plans\*.json" | Sort-Object Name
$clips = Get-Content "$here\analysis\clips.json" -Raw -Encoding UTF8 | ConvertFrom-Json
New-Item -ItemType Directory -Force "$here\out\clips" | Out-Null
Push-Location "$here\motion"
foreach ($p in $plans) {
  $id = $p.BaseName
  $comp = 'F' + $id.Substring(0, 2)
  if ($Ids -and -not ($Ids -contains $comp)) { continue }
  $tpl = ((Get-Content $p.FullName -Raw -Encoding UTF8) | Select-String -Pattern '"template":"(\w+)"').Matches[0].Groups[1].Value
  $final = Join-Path $here "out\$id-$tpl.mp4"
  if ($Skip -and (Test-Path $final)) { "skip $id"; continue }
  $t0 = Get-Date
  $raw = Join-Path $here "out\_$id-raw.mp4"
  & .\node_modules\.bin\remotion.cmd render src/index.ts $comp $raw --codec h264 --video-bitrate 16M --x264-preset medium --audio-codec aac --audio-bitrate 320k --concurrency $Concurrency --gl=angle --log=error 2>&1 | Select-Object -Last 3
  if (-not (Test-Path $raw)) { "FAILED render $id"; continue }
  $chap = Join-Path $here "analysis\$id.chapters.txt"
  & $ff -v error -y -i $raw -i $chap -map 0 -map_metadata 1 -map_chapters 1 -c copy -movflags +faststart $final
  if (-not (Test-Path $final)) { "FAILED mux $id"; continue }
  Remove-Item $raw
  foreach ($c in $clips.$id) {
    $out = Join-Path $here "out\clips\$id-$($c.name).mp4"
    & $ff -v error -y -ss $c.start -i $final -t $c.dur -map 0:v -map 0:a -c:v libx264 -b:v 14M -maxrate 18M -bufsize 36M -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart $out
  }
  "done {0}  ({1:N0}s)" -f $final, ((Get-Date) - $t0).TotalSeconds
}
Pop-Location
