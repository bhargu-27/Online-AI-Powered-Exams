@echo off
setlocal
cd /d "%~dp0"
if exist .venv\Scripts\python.exe (
    .venv\Scripts\python.exe app.py
    goto done
)
py -3 -c "import sys;sys.exit(sys.version_info < (3,9))" >nul 2>&1
if not errorlevel 1 (
    py -3 app.py
    goto done
)
python -c "import sys;sys.exit(sys.version_info < (3,9))" >nul 2>&1
if not errorlevel 1 (
    python app.py
    goto done
)
echo CorePrep needs Python 3.9 or newer. Install Python from https://www.python.org/downloads/
echo Then run this launcher again.
:done
if errorlevel 1 pause
endlocal
