@echo off
setlocal EnableExtensions EnableDelayedExpansion
chcp 65001 >nul
title EarthScape Climate Agency - Stop All

echo ==============================================================================
echo   EarthScape Climate Agency - Stopping all services
echo ==============================================================================
echo.

call :kill_port 5000 "Flask API"
call :kill_port 5173 "React frontend"
call :kill_port 27017 "Local MongoDB"

rem Live feed: python process running scripts\live_feed.py
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -like '*scripts\\live_feed.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }" 2>nul
echo   [OK] Live feed check done

echo.
echo [OK] All EarthScape services are stopped.
echo.
endlocal
exit /b 0

:kill_port
set "PORT=%~1"
set "LABEL=%~2"
set "FOUND="
for /f "tokens=5" %%P in ('netstat -ano ^| findstr /r /c:":%PORT% .*LISTENING"') do (
    set "FOUND=1"
    taskkill /PID %%P /F >nul 2>&1
    echo   [x] !LABEL! stopped on port %PORT% ^(PID %%P^)
)
if not defined FOUND echo   [OK] !LABEL! was not running on port %PORT%
goto :eof
