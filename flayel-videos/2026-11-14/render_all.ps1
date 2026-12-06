# Render the 2026-11-14 Flayel films and master the audio to -16 LUFS (neat, punchy, not loud).
#   powershell -File flayel-videos\2026-11-14\render_all.ps1                 # all 20
#   powershell -File flayel-videos\2026-11-14\render_all.ps1 Teaser Hero     # just these
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Films)
$here = $PSScriptRoot
$ff = Join-Path (Split-Path (Split-Path $here)) '.venv\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe'
$All = 'Teaser','Intro','Hero','Voice','Cards','Steps','Personality','Momentum','Formats','Brain','Thoughts','Crown','Score','Week','Dash','Bird','Sessions','Milestones','Dump','Cold'
if (-not $Films) { $Films = $All }
Push-Location "$here\motion"
foreach ($f in $Films) {
  $n = [array]::IndexOf($All, $f) + 1   # each film keeps its number, e.g. flayel-09-formats.mp4
  $t0 = Get-Date
  $raw = "..\out\$($f.ToLower())-raw.mp4"
  $final = "..\out\flayel-$($n.ToString('00'))-$($f.ToLower()).mp4"
  npx remotion render src/index.ts $f $raw --codec h264 --crf 16 --concurrency 8 --gl=angle --log=error 2>&1 | Select-Object -Last 2
  & $ff -v error -y -i $raw -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 256k -movflags +faststart $final
  if (Test-Path $final) { Remove-Item $raw; "done $final in $([int]((Get-Date) - $t0).TotalSeconds)s" } else { "FAILED $f" }
}
Pop-Location
