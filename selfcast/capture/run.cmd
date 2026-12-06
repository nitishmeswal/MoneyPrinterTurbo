@echo off
rem selfcast capture studio: starts the local server and opens it in your browser (Chrome/Edge/Brave).
cd /d "%~dp0\..\.."
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://127.0.0.1:8765"
.venv\Scripts\python.exe selfcast\capture\server.py
pause
