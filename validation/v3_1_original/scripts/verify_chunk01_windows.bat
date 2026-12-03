@echo off
setlocal
cd /d "%~dp0.."
if not exist ".venv\Scripts\python.exe" (
 echo ERROR: Run scripts\setup_windows.bat first.
 pause
 exit /b 1
)
".venv\Scripts\python.exe" -m pytest tests -q
if errorlevel 1 (
 echo CHUNK 01 REGRESSION FAILED. Check output above.
 pause
 exit /b 1
)
echo CHUNK 01 LOCAL REGRESSION PASSED. This does not verify real Gemini.
pause
