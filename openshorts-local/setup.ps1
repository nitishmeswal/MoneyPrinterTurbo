# One-time setup to run openshorts natively (no Docker) on this PC, with Claude choosing clips instead of Gemini.
#   C:\AI\openshorts-env   Python 3.12 venv: openshorts requirements + CUDA 12.8 torch (RTX 5070 / Blackwell)
#   C:\AI\tools\ffmpeg     modern ffmpeg + ffprobe (the ffmpeg on PATH is a 2013 build; openshorts calls bare ffmpeg/ffprobe)
# Safe to re-run: it skips what is already there.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$repo = "$env:USERPROFILE\Desktop\openshorts"
$envDir = 'C:\AI\openshorts-env'
$tools = 'C:\AI\tools'
$py312 = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"

if (-not (Test-Path "$tools\ffmpeg\bin\ffprobe.exe")) {
    Write-Host '== ffmpeg (gyan.dev release essentials)'
    New-Item -ItemType Directory -Force "$tools\ffmpeg-dl" | Out-Null
    Invoke-WebRequest 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip' -OutFile "$tools\ffmpeg-dl\ffmpeg.zip" -UseBasicParsing
    Expand-Archive "$tools\ffmpeg-dl\ffmpeg.zip" "$tools\ffmpeg-dl\x" -Force
    $inner = Get-ChildItem "$tools\ffmpeg-dl\x" -Directory | Select-Object -First 1
    if (Test-Path "$tools\ffmpeg") { Remove-Item "$tools\ffmpeg" -Recurse -Force }
    Move-Item $inner.FullName "$tools\ffmpeg"
    Remove-Item "$tools\ffmpeg-dl" -Recurse -Force
}
& "$tools\ffmpeg\bin\ffmpeg.exe" -hide_banner -version | Select-Object -First 1

if (-not (Test-Path "$envDir\Scripts\python.exe")) {
    Write-Host '== venv'
    & $py312 -m venv $envDir
}
$py = "$envDir\Scripts\python.exe"
& $py -m pip install -q --upgrade pip
Write-Host '== requirements (torch from the CUDA 12.8 index)'
& $py -m pip install -r "$repo\requirements.txt" --extra-index-url https://download.pytorch.org/whl/cu128
# faster-whisper 1.2.1 calls av.open(metadata_errors=...), which PyAV 16+ removed.
& $py -m pip install -q "av<16"
& $py -c "import torch, cv2, faster_whisper, ultralytics, mediapipe; print('torch', torch.__version__, 'cuda', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')"
Write-Host '== done'
