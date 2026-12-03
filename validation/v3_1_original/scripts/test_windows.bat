@echo off
setlocal
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (
 echo ERROR: Run scripts\setup_windows.bat first.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" scripts\run_fault_suite.py
if errorlevel 1 (
  echo TEST SUITE FAILED - inspect data\last_fault_report.txt
  pause
  exit /b 1
)
echo TEST SUITE PASSED - see data\last_fault_report.json
pause
