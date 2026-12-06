@echo off
rem 2026-12-01 consistency fix pass: 26 shots got new stills (BACKGROUND / EMPTY_BG / painted Vicky face), then
rem run.py make renders the missing clips (cu130), checks them and re-cuts each episode. Voices unchanged (user picked A).
cd /d c:\Users\nitis\Desktop\MoneyPrinterTurbo
set PY=c:\Users\nitis\Desktop\MoneyPrinterTurbo\.venv\Scripts\python.exe
echo %date:~3,2%-%date:~0,2% %time:~0,8% fix pass 2 2026-12-01 started (22 shots, new wording)>> realdrama\series\intime\run.log
%PY% -u realdrama\series\intime\run.py make e03 e04 e05 e06 e07 e08 e09 e10 >> realdrama\series\intime\runner.out 2>&1
echo %date:~3,2%-%date:~0,2% %time:~0,8% fix pass 2 2026-12-01 done>> realdrama\series\intime\run.log

