# Detached render queue for the 100 films (survives the agent's tool timeouts). Log: out\render_queue.log
#   Start-Process powershell -WindowStyle Hidden -ArgumentList '-NoProfile -File beat-films-flayel\render_queue.ps1 A03 A04 ...'
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Ids)
$here = $PSScriptRoot
$log = Join-Path $here 'out\render_queue.log'
Set-Location (Split-Path $here)
# wait for any other render batch to finish first (one Remotion render at a time keeps the machine stable)
while (Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -match 'render\.ps1' -and $_.ProcessId -ne $PID }) { Start-Sleep 20 }
# the Vox props must all be cut (props.py voxcut) before films that use them render
$need = if ($Ids | Where-Object { $_ -like 'B*' }) { 200 } else { 100 }   # Series B props are the 2nd hundred
for ($i = 0; $i -lt 360; $i++) { if ((Get-ChildItem "$here\motion\public\flayel\props\vox").Count -ge $need) { break }; Start-Sleep 20 }
"=== queue start $(Get-Date) : $Ids" | Out-File $log -Append -Encoding utf8
& powershell -NoProfile -File "$here\render.ps1" @Ids -Skip 2>&1 | Out-File $log -Append -Encoding utf8
"=== queue end $(Get-Date)" | Out-File $log -Append -Encoding utf8
