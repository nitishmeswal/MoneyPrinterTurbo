@echo off
rem MPT2 bench chain: fair split timing (fresh process) -> cu130 env -> cu130 split (profiled) -> A/B/C comparison.
cd /d c:\Users\nitis\Desktop\MoneyPrinterTurbo
set PY=c:\Users\nitis\Desktop\MoneyPrinterTurbo\.venv\Scripts\python.exe
echo %date% %time% chain start>> MPT2\bench\chain.log
%PY% -u MPT2\engine\bench.py cu128fresh > MPT2\bench\cu128fresh.out 2>&1
echo %date% %time% cu128fresh exit %errorlevel%>> MPT2\bench\chain.log
%PY% -u MPT2\engine\setup_env.py build > MPT2\bench\setup_env.out 2>&1
echo %date% %time% setup_env exit %errorlevel%>> MPT2\bench\chain.log
%PY% -u MPT2\engine\bench.py cu130 > MPT2\bench\cu130.out 2>&1
echo %date% %time% cu130 exit %errorlevel%>> MPT2\bench\chain.log
%PY% -u MPT2\engine\bench.py compare > MPT2\bench\compare.out 2>&1
echo %date% %time% compare exit %errorlevel%>> MPT2\bench\chain.log
