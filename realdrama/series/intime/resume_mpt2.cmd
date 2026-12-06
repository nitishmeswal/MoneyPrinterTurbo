@echo off
rem 2026-12-01: resume TIME HI PAISA HAI on the MPT2 setup (realdrama comfy.py now starts ComfyUI on cu130).
rem Waits until TURBO TOLI's finish.cmd writes "turbotoli done", then: e07-e10, the QC.md reclips, re-cut e01-e06.
cd /d c:\Users\nitis\Desktop\MoneyPrinterTurbo
set PY=c:\Users\nitis\Desktop\MoneyPrinterTurbo\.venv\Scripts\python.exe
set B=realdrama\engine\build.py
set LOG=realdrama\series\intime\run.log
:wait
findstr /c:"turbotoli done" MPT2\runs\turbotoli\season.log >nul 2>&1
if errorlevel 1 ( timeout /t 60 /nobreak >nul & goto wait )
del realdrama\series\intime\PAUSED.txt >nul 2>&1
echo %date:~3,2%-%date:~0,2% %time:~0,8% resumed on MPT2 cu130 (e07-e10, then 18 QC reclips)>> %LOG%
%PY% -u realdrama\series\intime\run.py make e07 e08 e09 e10 >> realdrama\series\intime\runner.out 2>&1
%PY% -u %B% intime.e01 reclip s003 s006 s008 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e02 reclip s003 s009 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e03 reclip s001 s005 s007 s008 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e04 reclip s001 s003 s005 s010 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e05 reclip s001 s004 s005 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e06 reclip s003 s008 >> realdrama\series\intime\build.log 2>&1
%PY% -u realdrama\series\intime\run.py make e01 e02 e03 e04 e05 e06 >> realdrama\series\intime\runner.out 2>&1
echo %date:~3,2%-%date:~0,2% %time:~0,8% intime all done on MPT2>> %LOG%
