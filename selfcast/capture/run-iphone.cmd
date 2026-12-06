@echo off
rem selfcast capture studio with the iPhone as the camera.
rem 1. (optional) set up the camera first in your Camera Studio app (C:\Users\nitis\camera\Start-Camera-Studio.bat):
rem    lens, quality, zoom, focus, exposure. Then close ONLY the Camera Studio window, keep its black server window.
rem 2. run this. It reuses the camera server if it is already running (same pairing, your settings kept),
rem    otherwise starts it, then starts the selfcast studio and opens it with the iPhone selected.
cd /d "%~dp0\..\.."
netstat -ano | findstr /R /C:":8443 .*LISTENING" >nul
if errorlevel 1 (
  echo Starting the camera server...
  start "Camera Studio server (iPhone link)" /min cmd /k "cd /d C:\Users\nitis\camera && node server/index.js"
) else (
  echo Camera server already running: keeping it, your camera settings stay.
)
start "" cmd /c "timeout /t 4 /nobreak >nul & start http://127.0.0.1:8765/?cam=iphone"
.venv\Scripts\python.exe selfcast\capture\server.py
pause
