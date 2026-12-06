@echo off
rem Studio viewer: live progress of the video pipeline in its own window. Optional: a run id.
cd /d "%~dp0\.."
start "Studio" cmd /k ".venv\Scripts\python.exe studio\view.py %*"
