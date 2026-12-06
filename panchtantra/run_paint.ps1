# Paints every Panchtantra illustration on the local GPU. Safe to re-run: finished images are skipped.
# Usage:  powershell -ExecutionPolicy Bypass -File panchtantra\run_paint.ps1  [ids, default s01-s60,y01-y12]
param([string]$Ids = "s01-s60,y01-y12", [int]$Cands = 1)
$ErrorActionPreference = "Continue"
$env:PANCH_RAW = "D:\panchtantra-raw"
$env:CANDS = "$Cands"
$py = "D:\panchtantra-env\Scripts\python.exe"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$log = "D:\panchtantra-raw\paint.log"
"=== start $(Get-Date)  ids=$Ids" | Out-File -Append -Encoding utf8 $log
& python "$root\engine\jobs.py" job all $Ids 2>&1 | Out-File -Append -Encoding utf8 $log
& $py "$root\engine\imagegen.py" encode D:\panchtantra-raw\jobs\all.json 2>&1 | Where-Object { $_ -notmatch 'Redirects' } | Out-File -Append -Encoding utf8 $log
& $py "$root\engine\imagegen.py" paint D:\panchtantra-raw\jobs\all.json 2>&1 | Where-Object { $_ -notmatch 'Redirects|float32|inconsistent|expandable|return t.to|CUDAAllocatorConfig' } | Out-File -Append -Encoding utf8 $log
"=== done $(Get-Date)" | Out-File -Append -Encoding utf8 $log
