@echo off
REM  EarthScape Climate Agency - Local MongoDB launcher
REM  Use this when your network blocks outbound port 27017 (campus / mobile
REM  hotspot / restricted ISP). It runs a real MongoDB server on 127.0.0.1,
REM  which needs no internet and no administrator rights.
REM
REM  One-time setup:
REM    1. Download mongodb-windows-x86_64-7.0.14.zip from
REM       https://www.mongodb.com/try/download/community  (Windows / zip)
REM    2. Extract it into:  .local-mongo\mongodb\
REM       so that this file exists:  .local-mongo\mongodb\bin\mongod.exe
REM    3. In .env set:  MONGO_URI=mongodb://127.0.0.1:27017/earthscape
REM    4. Seed/restore once:  scripts\restore_mongodb.bat
REM
REM  Then double-click this file and leave the window open.
setlocal

cd /d "%~dp0.."

set "MONGOD=.local-mongo\mongodb\bin\mongod.exe"
set "DBPATH=.local-mongo\data"
set "LOGPATH=.local-mongo\mongod.log"

if not exist "%MONGOD%" (
    echo [X] MongoDB server not found at %MONGOD%
    echo     Follow the one-time setup steps at the top of this script.
    pause
    exit /b 1
)

if not exist "%DBPATH%" mkdir "%DBPATH%"

echo ================================================================
echo   Starting local MongoDB on mongodb://127.0.0.1:27017
echo   Data folder: %DBPATH%
echo   Press Ctrl+C to stop the server.
echo ================================================================

"%MONGOD%" --dbpath "%DBPATH%" --bind_ip 127.0.0.1 --port 27017 --logpath "%LOGPATH%" --logappend

endlocal
