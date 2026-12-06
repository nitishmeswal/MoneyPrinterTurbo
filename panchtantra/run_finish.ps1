# Waits for painting to finish, then picks the best candidate for every scene (manual choices in
# D:\panchtantra-raw\overrides.json always win) and renders every video into panchtantra\out\.
# Usage:  powershell -ExecutionPolicy Bypass -File panchtantra\run_finish.ps1  [ids]
param([string]$Ids = "s01-s60,y01-y12", [switch]$NoWait)
$env:PANCH_RAW = "D:\panchtantra-raw"
$py = "D:\panchtantra-env\Scripts\python.exe"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$log = "D:\panchtantra-raw\finish.log"
if (-not $NoWait) {
  while (Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'imagegen.py (encode|paint)|run_paint.ps1' }) { Start-Sleep 60 }
}
"=== finish start $(Get-Date)" | Out-File -Append -Encoding utf8 $log
# pass 2: second candidates (or fresh repaints) for scenes flagged in need2.txt
if (Test-Path D:\panchtantra-raw\need2.txt) {
  & python "$root\engine\jobs.py" pass2 2>&1 | Out-File -Append -Encoding utf8 $log
  & $py "$root\engine\imagegen.py" encode D:\panchtantra-raw\jobs\pass2.json 2>&1 | Where-Object { $_ -notmatch 'Redirects' } | Out-File -Append -Encoding utf8 $log
  & $py "$root\engine\imagegen.py" paint D:\panchtantra-raw\jobs\pass2.json 2>&1 | Where-Object { $_ -notmatch 'Redirects|float32|inconsistent|expandable|return t.to|CUDAAllocatorConfig' } | Out-File -Append -Encoding utf8 $log
}
& python "$root\engine\jobs.py" job finish $Ids 2>&1 | Out-File -Append -Encoding utf8 $log
& $py "$root\engine\imagegen.py" pick D:\panchtantra-raw\jobs\finish.json 2>&1 | Where-Object { $_ -notmatch 'Redirects|Loading weights|expandable|return t.to|CUDAAllocatorConfig' } | Out-File -Append -Encoding utf8 $log
& $py "$root\engine\build.py" video $Ids 2>&1 | Where-Object { $_ -notmatch 'Redirects|not writable|tensor_numpy|return t.to' } | Out-File -Append -Encoding utf8 $log
& python "$root\engine\storybook.py" 2>&1 | Out-File -Append -Encoding utf8 $log
"=== finish done $(Get-Date)" | Out-File -Append -Encoding utf8 $log
