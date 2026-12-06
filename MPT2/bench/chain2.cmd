@echo off
cd /d c:\Users\nitis\Desktop\MoneyPrinterTurbo
set PY=c:\Users\nitis\Desktop\MoneyPrinterTurbo\.venv\Scripts\python.exe
%PY% -u MPT2\engine\bench.py cu130 > MPT2\bench\cu130.out 2>&1
echo %date% %time% cu130 exit %errorlevel%>> MPT2\bench\chain.log
%PY% -u MPT2\engine\bench.py compare > MPT2\bench\compare.out 2>&1
echo %date% %time% compare exit %errorlevel%>> MPT2\bench\chain.log
