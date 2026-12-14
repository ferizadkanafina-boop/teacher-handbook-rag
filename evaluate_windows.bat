@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  echo Run start_windows.bat once to install dependencies first.
  pause
  exit /b 1
)
.venv\Scripts\python.exe evaluate_advanced.py
if errorlevel 1 echo Evaluation failed. Keep this window open to read the error.
pause
