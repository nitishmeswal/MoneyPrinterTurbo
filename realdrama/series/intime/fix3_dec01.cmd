@echo off
rem 2026-12-01 pass 3: same stills as pass 2, clip prompts now say "<other> listens; these two are the only people" and
rem "the watch head keeps facing the viewer; only the painted eyes move" (no gaze line that adds people or turns heads).
cd /d c:\Users\nitis\Desktop\MoneyPrinterTurbo
set PY=c:\Users\nitis\Desktop\MoneyPrinterTurbo\.venv\Scripts\python.exe
set B=realdrama\engine\build.py
set LOG=realdrama\series\intime\run.log
echo %date:~3,2%-%date:~0,2% %time:~0,8% fix pass 3 started (17 reclips + e03 s001 restaged)>> %LOG%
%PY% -u %B% intime.e03 pick s001=a >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e04 reclip s003 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e05 reclip s001 s005 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e06 reclip s003 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e07 reclip s004 s006 s007 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e08 reclip s001 s003 s004 s006 s008 s009 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e09 reclip s004 s005 s010 >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e10 reclip s004 >> realdrama\series\intime\build.log 2>&1
%PY% -u realdrama\series\intime\run.py make e03 e04 e05 e06 e07 e08 e09 e10 >> realdrama\series\intime\runner.out 2>&1
echo %date:~3,2%-%date:~0,2% %time:~0,8% fix pass 3 done>> %LOG%
