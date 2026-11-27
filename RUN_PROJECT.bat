@echo off
setlocal EnableExtensions
chcp 65001 >nul
title EarthScape Climate Agency - Start

cd /d "%~dp0"

echo ==============================================================================
echo   EarthScape Climate Agency - One-Click Start
echo ==============================================================================
echo.
echo   The first run installs Python and Node dependencies automatically.
echo   Please keep this window open until the app is running.
echo.

call "%~dp0scripts\start_all.bat" %*
if errorlevel 1 (
  echo.
  echo Something went wrong. Read the messages above, then try again.
  pause
  exit /b 1
)

endlocal
exit /b 0
