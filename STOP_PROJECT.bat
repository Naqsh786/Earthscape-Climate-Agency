@echo off
setlocal EnableExtensions
chcp 65001 >nul
title EarthScape Climate Agency - Stop

cd /d "%~dp0"

echo Stopping EarthScape services...
echo.
call "%~dp0scripts\stop_all.bat"
echo.
pause
endlocal
exit /b 0
