@echo off
rem 2026-12-01 pass 4: off-screen speakers now pin who is in frame; e05 s005 restaged as a hand-hold two-shot.
rem Renders the 3 missing clips (e04 s003, e05 s005, e07 s007), checks and re-cuts e03-e10 once.
cd /d c:\Users\nitis\Desktop\MoneyPrinterTurbo
set PY=c:\Users\nitis\Desktop\MoneyPrinterTurbo\.venv\Scripts\python.exe
set B=realdrama\engine\build.py
set LOG=realdrama\series\intime\run.log
echo %date:~3,2%-%date:~0,2% %time:~0,8% fix pass 4 started (off-screen pin; re-cut e03-e10)>> %LOG%
%PY% -u %B% intime.e07 pick s007=b >> realdrama\series\intime\build.log 2>&1
%PY% -u %B% intime.e04 pick s003=b >> realdrama\series\intime\build.log 2>&1
%PY% -u realdrama\series\intime\run.py make e03 e04 e05 e06 e07 e08 e09 e10 >> realdrama\series\intime\runner.out 2>&1
echo %date:~3,2%-%date:~0,2% %time:~0,8% fix pass 4 done>> %LOG%
