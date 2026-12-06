# Detached: B vox cut-outs done -> pause the render queue -> LTX previews + finals for the B b-roll -> resume ->
# queue Series B (a NEW render run, so its bundle contains the new b-roll + props). Log: out\broll_b.log
$here = $PSScriptRoot
Set-Location (Split-Path $here)
$log = Join-Path $here 'out\broll_b.log'
function Write-Log($m) { "$m $(Get-Date)" | Out-File $log -Append -Encoding utf8 }
while (Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'voxcut' }) { Start-Sleep 20 }
Write-Log '=== vox cut done, pausing renders'
New-Item -ItemType File -Force (Join-Path $here 'out\PAUSE') | Out-Null
while (Get-CimInstance Win32_Process -Filter "Name='node.exe'" | Where-Object { $_.CommandLine -match 'remotion' -and $_.CommandLine -match ' render ' }) { Start-Sleep 10 }
$b = 'b01-walk','b02-steps','b03-buckets','b04-lens','b05-thought','b06-builder','b07-switch','b08-week','b09-lock','b10-week'
for ($try = 1; $try -le 2; $try++) {
  Write-Log "=== previews try $try"
  & C:\AI\mpt2-env\Scripts\python.exe beat-films-flayel\broll.py previews @b 2>&1 | Select-Object -Last 15 | Out-File $log -Append -Encoding utf8
}
Write-Log '=== finals'
& C:\AI\mpt2-env\Scripts\python.exe beat-films-flayel\broll.py finals @b 2>&1 | Select-Object -Last 15 | Out-File $log -Append -Encoding utf8
Remove-Item (Join-Path $here 'out\PAUSE') -Force
Write-Log '=== resumed renders; queue B'
& .\.venv\Scripts\python.exe beat-films-flayel\plan.py B 2>&1 | Select-Object -Last 2 | Out-File $log -Append -Encoding utf8
Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile -File beat-films-flayel\render_queue.ps1 B'
Write-Log '=== end'