# Builds <Out>\GPUScope.exe (single file, no console window). Default Out = release.
# First time:  py -3.12 -m venv .venv ; .venv\Scripts\pip install -r requirements.txt
param([string]$Out = "release")
Set-Location $PSScriptRoot
& .venv\Scripts\python.exe make_icon.py
& .venv\Scripts\pyinstaller.exe --noconfirm --clean --onefile --windowed `
    --name GPUScope --icon ui\icon.ico `
    --add-data "ui;ui" `
    --hidden-import win32pdh --hidden-import win32evtlog `
    --log-level WARN --distpath $Out `
    run.py
if ($LASTEXITCODE -ne 0) { Write-Host "BUILD FAILED ($LASTEXITCODE) - is $Out\GPUScope.exe still open? Close it, or build with -Out another-folder."; exit $LASTEXITCODE }
Copy-Item FOR-FRIENDS.txt $Out\ -Force
# host kit: setup script + gpumesh ComfyUI node + instructions, for friends who rent out their GPU
New-Item -ItemType Directory -Force "$Out\host-kit" | Out-Null
Copy-Item host-kit\setup-host.ps1, host-kit\HOST-SETUP.txt "$Out\host-kit\" -Force
Copy-Item host-kit\comfyui "$Out\host-kit\" -Recurse -Force
Write-Host "Built: $PSScriptRoot\$Out\GPUScope.exe"
