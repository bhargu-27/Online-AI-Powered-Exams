@echo off
setlocal
cd /d "%~dp0"
echo Installing offline English voices for tests 03 to 30. Model download is about 120 MB.
if not exist .venv\Scripts\python.exe (
    py -3 -m venv .venv || python -m venv .venv || goto failed
)
.venv\Scripts\python.exe -m pip install kokoro-onnx==0.7.0 || goto failed
.venv\Scripts\python.exe mock_audio.py || goto failed
echo Restart Start-CorePrep.bat to use the new voices.
pause
exit /b 0
:failed
echo Setup failed. Check your connection and use 64-bit Python 3.11 or 3.12.
pause
exit /b 1
