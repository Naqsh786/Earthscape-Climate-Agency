@echo off
setlocal EnableExtensions
chcp 65001 >nul
set PYTHONUTF8=1
for %%I in ("%~dp0..") do set "ROOT_DIR=%%~fI"
cd /d "%ROOT_DIR%"
if not exist ".venv\Scripts\python.exe" goto novenv
".venv\Scripts\python.exe" scripts\run_pipeline.py
goto done
:novenv
echo [FAIL] Python virtual environment not found. Create it with: python -m venv .venv
:done
if /i not "%~1"=="nopause" pause
endlocal