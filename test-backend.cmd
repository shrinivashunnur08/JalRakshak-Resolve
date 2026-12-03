@echo off
cd /d "%~dp0backend"
.venv\Scripts\python.exe -m pytest -v
if errorlevel 1 exit /b 1
.venv\Scripts\python.exe scripts\check_schema.py
