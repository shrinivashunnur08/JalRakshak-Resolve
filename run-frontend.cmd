@echo off
cd /d "%~dp0frontend"
if not exist "node_modules" (
  echo npm packages missing. Run setup-windows.cmd first.
  exit /b 1
)
call npm run dev
