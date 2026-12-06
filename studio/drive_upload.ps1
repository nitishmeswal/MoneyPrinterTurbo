param([switch]$DryRun, [switch]$Verify)
# Copy the studio's videos to Google Drive (rclone remote "gdrive"). Copy only: never deletes or moves anything.
#   powershell -File studio\drive_upload.ps1 [-DryRun | -Verify]       log: studio\drive_upload.log
#
# Layout on Drive (gdrive:MoneyPrinterTurbo):
#   <project>/<batch>/...           final renders (as the 2026-11-28 offload)
#   <project>/_generations/<what>   raw generations: LTX finals/previews, clips, per-episode work (repo, C:\AI, D:\*-raw)
#   MPT2/...                        the MPT2 engine's own shows, bench runs, voice A/B tests and ComfyUI output history
# Kept OFF Drive on purpose: discfilm (private movie rip), selfcast likeness captures and the first clone test,
# ComfyUI inputs, library sample assets, and the personal D: folders (NVIDIA, backups, downloaded web-animation packs).
$rc   = (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages\Rclone.Rclone_*\rclone-*\rclone.exe" | Select-Object -First 1).FullName
$repo = Split-Path $PSScriptRoot
$dest = 'gdrive:MoneyPrinterTurbo'
$log  = Join-Path $PSScriptRoot 'drive_upload.log'
$vid  = @('--filter', '+ *.{mp4,mov,webm,mkv,MP4,MOV}', '--filter', '- *')

# [source (absolute or repo-relative), destination (under $dest), optional rclone filters (default: videos)]
$map = [System.Collections.Generic.List[object]]::new()
function Add-Map($src, $dst, $flt = $null) { $map.Add(@($src, $dst, $flt)) }

# ---- finals (the earlier offload map; rclone skips what is already there)
foreach ($p in @(
    'animalcam\out|animalcam', 'beat-films\out|beat-films', 'beat-films-v2\out|beat-films-v2', 'blender-fusion\out|blender-fusion',
    'chemistry-lab\out|chemistry-lab', 'design-work\out|design-work', 'doomnote\out|doomnote', 'flayel-videos\out|flayel-videos',
    'flayel-videos\out\launch|flayel-videos/launch', 'flayel-videos\2026-11-14\out|flayel-videos/2026-11-14', 'knownissues\out|knownissues',
    'memelive\out|memelive', 'panchtantra\out\shorts|panchtantra/shorts', 'panchtantra\out\youtube|panchtantra/youtube', 'pastdue\out|pastdue',
    'physics-vault\out|physics-vault', 'realdrama\out|realdrama', 'recaphub-promo\out|recaphub-promo', 'recaphub-videos\out|recaphub-videos',
    'recaphub-videos\2026-11-14\out|recaphub-videos/2026-11-14', 'selfcast\out|selfcast', 'spare\out|spare', 'viral-shorts\out\mech|viral-shorts/mech',
    'viral-shorts\out\play|viral-shorts/play', 'voxstyle\films\pl4-prenup\final|voxstyle/pl4-prenup', 'voxstyle\series\flayel\out|voxstyle/flayel',
    'voxstyle\series\tbt\out|voxstyle/tbt', 'weapon-wars\out\videos|weapon-wars',
    # new finals since 11-29
    'realdrama\out\intime|realdrama/intime', 'realdrama\out\whatif|realdrama/whatif',
    'MPT2\out\turbotoli|MPT2/turbotoli', 'MPT2\out\shaktimaan|MPT2/shaktimaan', 'MPT2\out|MPT2/out', 'MPT2\bench\out|MPT2/bench'
)) { $a = $p.Split('|'); Add-Map $a[0] $a[1] }
Get-ChildItem "$repo\instavideos\out" -Directory | Where-Object Name -ne 'raw' | ForEach-Object { Add-Map "instavideos\out\$($_.Name)" "instavideos/$($_.Name)" }
Get-ChildItem "$repo\daily-posts" -Directory | Where-Object { Get-ChildItem $_.FullName -Filter *.mp4 -File } | ForEach-Object { Add-Map "daily-posts\$($_.Name)" "daily-posts/$($_.Name)" }
Get-ChildItem "$repo\openshorts-local\jobs" -Directory | ForEach-Object {
  foreach ($sub in 'landscape', 'vertical', 'vertical\clean') {
    if (Test-Path "$($_.FullName)\out\$sub") { Add-Map "openshorts-local\jobs\$($_.Name)\out\$sub" "openshorts-local/$($_.Name)/$($sub -replace '\\','/')" }
  }
}
# beat-films-flayel: 400 films sorted by series and cut
Add-Map 'beat-films-flayel\out' 'beat-films-flayel/A-full' @('--filter', '- *-15s.mp4', '--filter', '+ A??-*.mp4', '--filter', '- *')
Add-Map 'beat-films-flayel\out' 'beat-films-flayel/A-15s'  @('--filter', '+ A??-*-15s.mp4', '--filter', '- *')
Add-Map 'beat-films-flayel\out' 'beat-films-flayel/B-full' @('--filter', '- *-15s.mp4', '--filter', '+ B??-*.mp4', '--filter', '- *')
Add-Map 'beat-films-flayel\out' 'beat-films-flayel/B-15s'  @('--filter', '+ B??-*-15s.mp4', '--filter', '- *')
Add-Map 'beat-films-flayel\out\_v1_vocal' 'beat-films-flayel/_archive/v1-with-vocals'

# ---- generations in the repo
foreach ($p in @(
    'instavideos\out\raw|instavideos/_generations/raw', 'viral-shorts\out\raw|viral-shorts/_generations/raw',
    'beat-films\out\clips|beat-films/_generations/clips', 'beat-films-v2\out\clips|beat-films-v2/_generations/clips',
    'blender-fusion\out\raw|blender-fusion/_generations/raw', 'chemistry-lab\out\raw|chemistry-lab/_generations/raw',
    'physics-vault\out\raw|physics-vault/_generations/raw', 'beat-films-flayel\motion\public\flayel\broll|beat-films-flayel/_generations/broll-30fps',
    'MPT2\shows\turbotoli\probe|MPT2/turbotoli/_generations/probe'
)) { $a = $p.Split('|'); Add-Map $a[0] $a[1] }

# ---- generations on C:\AI (MPT2 engine + per-project raw takes)
foreach ($p in @(
    'C:\AI\mpt2-raw\turbotoli\final|MPT2/turbotoli/_generations/ltx-final', 'C:\AI\mpt2-raw\turbotoli\preview|MPT2/turbotoli/_generations/ltx-preview',
    'C:\AI\mpt2-raw\shaktimaan\final|MPT2/shaktimaan/_generations/ltx-final', 'C:\AI\mpt2-raw\shaktimaan\preview|MPT2/shaktimaan/_generations/ltx-preview',
    'C:\AI\mpt2-raw\voiceab|MPT2/voice-ab-tests',
    'C:\AI\mpt2-raw\flayel-beat\final|beat-films-flayel/_generations/ltx-final', 'C:\AI\mpt2-raw\flayel-beat\final30|beat-films-flayel/_generations/ltx-final30',
    'C:\AI\mpt2-raw\flayel-beat\final120|beat-films-flayel/_generations/ltx-final120', 'C:\AI\mpt2-raw\flayel-beat\preview|beat-films-flayel/_generations/ltx-preview',
    'C:\AI\ComfyUI\output\rd_av|MPT2/_comfyui-output/rd_av', 'C:\AI\ComfyUI\output\mpt2_av|MPT2/_comfyui-output/mpt2_av',
    'C:\AI\ComfyUI\output\mpt2_prev|MPT2/_comfyui-output/mpt2_prev', 'C:\AI\ComfyUI\output\mpt2_rife|MPT2/_comfyui-output/mpt2_rife',
    'C:\AI\realdrama-raw\powerlevel4-ep01\clips|realdrama/_generations/powerlevel4-ep01', 'C:\AI\realdrama-raw\powerlevel4-ep01_full\clips|realdrama/_generations/powerlevel4-ep01_full',
    'C:\AI\realdrama-raw\powerlevel4-ep02\clips|realdrama/_generations/powerlevel4-ep02', 'C:\AI\realdrama-raw\powerlevel4-ep02\clips_v1_pulse|realdrama/_generations/powerlevel4-ep02_v1',
    'C:\AI\memelive-raw\clips|memelive/_generations/clips', 'C:\AI\memelive-raw\rejected|memelive/_generations/rejected',
    'C:\AI\animalcam-raw\dogs\clips|animalcam/_generations/dogs', 'C:\AI\animalcam-raw\cats\clips|animalcam/_generations/cats',
    'C:\AI\animalcam-raw\wild\clips|animalcam/_generations/wild'
)) { $a = $p.Split('|'); Add-Map $a[0] $a[1] }

# ---- generations on D: (the studio's *-raw folders only)
Add-Map 'D:\viral-shorts-raw' 'viral-shorts/_generations/d-raw'
Add-Map 'D:\weapon-wars-raw' 'weapon-wars/_generations'
Add-Map 'D:\doomnote-raw' 'doomnote/_generations'
Add-Map 'D:\pastdue-raw' 'pastdue/_generations'
Add-Map 'D:\whatif-raw\laughs' 'realdrama/whatif/_generations/laughs'
Get-ChildItem 'D:\knownissues-raw\work' -Directory -ErrorAction SilentlyContinue | ForEach-Object { Add-Map $_.FullName "knownissues/_generations/$($_.Name)" }
# intime / whatif keep their per-episode sub-folders (videos sit one level deeper): copied as whole trees
Add-Map 'D:\intime-raw\rd' 'realdrama/intime/_generations' 'deep'
Add-Map 'D:\whatif-raw\rd' 'realdrama/whatif/_generations' 'deep'

$common = @('--transfers', '4', '--checkers', '8', '--tpslimit', '8', '--drive-chunk-size', '64M',
            '--stats-one-line', '--stats', '60s', '--log-file', $log, '--log-level', 'INFO')
if ($DryRun) { $common += '--dry-run' }
$i = 0; $totN = 0; $totB = 0
foreach ($m in $map) {
  $i++
  $src = if ([IO.Path]::IsPathRooted($m[0])) { $m[0] } else { Join-Path $repo $m[0] }
  if (-not (Test-Path $src)) { "SKIP (missing) $($m[0])"; continue }
  $d = "$dest/$($m[1])"
  $deep = ($m[2] -eq 'deep')
  $flt = if ($m[2] -and -not $deep) { $m[2] } else { $vid }
  $depth = if ($deep) { @() } else { @('--max-depth', '1') }
  if ($Verify) {
    $out = & $rc check $src $d --one-way --size-only @depth --tpslimit 8 @flt -q 2>&1
    if ($LASTEXITCODE -ne 0) { "MISMATCH $($m[0]) -> $($m[1])"; $out | Select-Object -First 3 } else { "ok  $($m[1])" }
    continue
  }
  if ($DryRun) {
    $j = & $rc size $src @depth @flt --json 2>$null | ConvertFrom-Json
    $totN += $j.count; $totB += $j.bytes
    "{0,4} files {1,7:N2} GB  {2}  ->  {3}" -f $j.count, ($j.bytes / 1GB), $m[0], $m[1]
    continue
  }
  "[$i/$($map.Count)] $($m[0]) -> $($m[1])  $(Get-Date -Format HH:mm)"
  & $rc copy $src $d @depth @flt @common
  if ($LASTEXITCODE -ne 0) { "  !! rclone exit $LASTEXITCODE" }
}
if ($DryRun) { "TOTAL (incl. already on Drive) $totN files, $([math]::Round($totB / 1GB, 1)) GB" }
"DONE $(Get-Date)"
