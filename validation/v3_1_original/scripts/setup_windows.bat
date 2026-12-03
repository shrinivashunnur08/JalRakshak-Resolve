@echo off
setlocal
cd /d "%~dp0.."
echo ===== JalRakshak Resolve v3.1 - Windows setup =====
where py >nul 2>&1
if %errorlevel%==0 (
    py -3.12 --version >nul 2>&1
    if not errorlevel 1 (set "PY=py -3.12") else (
       py -3.13 --version >nul 2>&1
       if not errorlevel 1 (set "PY=py -3.13")
    )
)
if not defined PY (
    echo ERROR: Install Python 3.12 or 3.13 64-bit before running this script.
    echo Check versions with: py -0p
    pause
    exit /b 1
)
echo Using %PY%
%PY% -m venv .venv
if errorlevel 1 (
    echo ERROR: Could not create the virtual environment.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: pip upgrade failed; check internet and proxy settings.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
if errorlevel 1 (
    echo ERROR: Dependency installation failed. No tests were run.
    pause
    exit /b 1
)
if not exist ".env" copy ".env.example" ".env" >nul
if not exist "data" mkdir data
".venv\Scripts\python.exe" -m pip freeze > "data\installed_versions.txt"
".venv\Scripts\python.exe" scripts\verify_environment.py
if errorlevel 1 (
    echo ERROR: Dependency versions do not match the release.
    echo Inspect data\installed_versions.txt
    pause
    exit /b 1
)
echo.
echo SETUP PASSED. Optional: edit .env to configure Gemini.
echo Next: scripts\start_windows.bat
pause
