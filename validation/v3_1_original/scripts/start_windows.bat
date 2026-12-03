@echo off
setlocal
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (
  echo First run: execute scripts\setup_windows.bat
  pause
  exit /b 1
)
start "JalRakshak Inventory (KEEP OPEN)" cmd /k ".venv\Scripts\python.exe -m uvicorn server.external:app --host 127.0.0.1 --port 8011"
timeout /t 2 /nobreak >nul
start "JalRakshak App (KEEP OPEN)" cmd /k ".venv\Scripts\python.exe -m uvicorn server.app:app --host 127.0.0.1 --port 8000"
timeout /t 3 /nobreak >nul
start "" "http://127.0.0.1:8000"
echo Started mock service on 8011 and UI on 8000.
echo Close both terminal windows to stop the application.
pause
