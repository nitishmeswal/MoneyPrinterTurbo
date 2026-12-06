# Paints the art for one episode (or "all") on the local GPU. Safe to re-run: finished images are skipped.
# Usage:  powershell -ExecutionPolicy Bypass -File spare\run_art.ps1 e01 [-Wait]
#   -Wait  first waits until no other FLUX job is using the GPU.
param([string]$Ep = "e01", [switch]$Wait)
$ErrorActionPreference = "Continue"
$py = "D:\panchtantra-env\Scripts\python.exe"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$jobs = "D:\spare-raw\art\jobs"
$log = "D:\spare-raw\art\paint.log"
New-Item -ItemType Directory -Force "D:\spare-raw\art" | Out-Null
if ($Wait) {
    while (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'imagegen|artgen.py (encode|paint)' }) {
        Start-Sleep -Seconds 60
    }
}
"=== start $(Get-Date)  ep=$Ep" | Out-File -Append -Encoding utf8 $log
& "$root\..\.venv\Scripts\python.exe" "$root\engine\artgen.py" job $Ep | Out-File -Append -Encoding utf8 $log
foreach ($kind in "chars", "scenes") {
    $job = "$jobs\$Ep-$kind.json"
    & $py "$root\engine\artgen.py" encode $job 2>&1 | Where-Object { $_ -notmatch 'Redirects' } | Out-File -Append -Encoding utf8 $log
    & $py "$root\engine\artgen.py" paint $job 2>&1 | Where-Object { $_ -notmatch 'Redirects|float32|inconsistent|expandable|return t.to|CUDAAllocatorConfig' } | Out-File -Append -Encoding utf8 $log
}
& "$root\..\.venv\Scripts\python.exe" "$root\engine\artgen.py" accept $Ep | Out-File -Append -Encoding utf8 $log
"=== done $(Get-Date)" | Out-File -Append -Encoding utf8 $log
Get-Content $log -Tail 6
