@echo off
setlocal
cd /d "%~dp0"
echo.
echo [1/4] Main integrated backend regression suite
pushd backend
.venv\Scripts\python.exe -m pytest tests -q
if errorlevel 1 (popd & echo INTEGRATED BACKEND FAILED & exit /b 1)
popd
echo.
echo [2/4] Database schema and SQLite integrity
pushd backend
.venv\Scripts\python.exe scripts\check_schema.py
if errorlevel 1 (popd & echo DATABASE SCHEMA FAILED & exit /b 1)
popd
echo.
echo [3/4] Original v3.1 safety reference tests (NOT merged runtime parity)
pushd validation\v3_1_original
..\..\backend\.venv\Scripts\python.exe -m pytest tests -q
if errorlevel 1 (popd & echo ORIGINAL SAFETY REGRESSION FAILED & exit /b 1)
popd
echo.
echo [4/4] React Vite production build
pushd frontend
call npm run build
if errorlevel 1 (popd & echo FRONTEND BUILD FAILED & exit /b 1)
popd
echo.
echo ALL FOUR CHECKS PASSED. Next: manual UI, Gemini and field acceptance.
