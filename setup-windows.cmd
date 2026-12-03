@echo off
setlocal
cd /d "%~dp0"
echo ===============================================
echo  JALRAKSHAK RESOLVE - LOCAL WINDOWS SETUP
echo ===============================================
py -3.12 --version || (echo Python 3.12 required & exit /b 1)
node --version || (echo Node.js required & exit /b 1)
if not exist "backend\.venv\Scripts\python.exe" py -3.12 -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt || exit /b 1
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements-validation.txt || exit /b 1
cd frontend
call npm install || exit /b 1
cd ..
echo SETUP FINISHED. Follow START_HERE_NEW_DRIVE.md and create private accounts.
