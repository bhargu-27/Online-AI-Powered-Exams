@echo off
setlocal
cd /d "%~dp0"
echo Installing local feedback tools and downloading the English Whisper model.
if not exist .venv\Scripts\python.exe (
    py -3 -m venv .venv || python -m venv .venv || goto failed
)
.venv\Scripts\python.exe -m pip install -r requirements-feedback.txt || goto failed
.venv\Scripts\python.exe -c "import jwt, filelock, assessment; assessment.load()" || goto failed
echo Ready. Close the old server and open Start-CorePrep.bat.
pause
exit /b 0
:failed
echo Setup failed. Check your internet connection and Python installation, then retry.
pause
exit /b 1
