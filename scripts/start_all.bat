@echo off
setlocal EnableExtensions
chcp 65001 >nul
set PYTHONUTF8=1
title EarthScape Climate Agency - Launcher

rem Project root = parent of the scripts folder (works with spaces in the path)
for %%I in ("%~dp0..") do set "ROOT_DIR=%%~fI"
set "MODE=%~1"
set "PY=%ROOT_DIR%\.venv\Scripts\python.exe"

echo ==============================================================================
echo   EarthScape Climate Agency - System Launcher
echo ==============================================================================
echo   Project folder: %ROOT_DIR%
echo.

rem ---- 1. Python virtual environment (created automatically on first run)
where python >nul 2>&1
if errorlevel 1 goto no_python

if exist "%PY%" goto venv_exists
echo [*]    First run: creating Python virtual environment...
python -m venv "%ROOT_DIR%\.venv"
if not exist "%PY%" goto venv_fail
echo [*]    Installing Python dependencies (this can take a few minutes)...
"%PY%" -m pip install --disable-pip-version-check -q -r "%ROOT_DIR%\requirements.txt"
goto venv_ready

:venv_exists
"%PY%" -c "import flask, flask_jwt_extended, flask_cors, pymongo, pandas, numpy, sklearn, dotenv" >nul 2>&1
if not errorlevel 1 goto venv_ok
echo [*]    Installing missing Python dependencies...
"%PY%" -m pip install --disable-pip-version-check -q -r "%ROOT_DIR%\requirements.txt"
goto venv_ready

:venv_ready
"%PY%" -c "import flask, flask_jwt_extended, flask_cors, pymongo, pandas, numpy, sklearn, dotenv" >nul 2>&1
if errorlevel 1 goto deps_fail

:venv_ok
echo [OK]   Python environment ready

rem ---- 2. Node.js and npm
where node >nul 2>&1
if errorlevel 1 goto node_fail
where npm >nul 2>&1
if errorlevel 1 goto node_fail
echo [OK]   Node.js and npm found

rem ---- 3. Frontend dependencies
if exist "%ROOT_DIR%\frontend\node_modules" goto nm_ok
echo [!]    frontend\node_modules not found, running npm install (first run only)...
if /i "%MODE%"=="check" goto nm_done
pushd "%ROOT_DIR%\frontend"
call npm install --no-audit --no-fund
popd
goto nm_done
:nm_ok
echo [OK]   frontend\node_modules found
:nm_done

rem ---- 4. Local MongoDB (offline mode, only if installed)
if not exist "%ROOT_DIR%\.local-mongo\mongodb\bin\mongod.exe" goto local_db_done
netstat -ano | findstr /r /c:":27017 .*LISTENING" >nul
if not errorlevel 1 goto local_db_up
echo [*]    Starting local MongoDB on 127.0.0.1:27017
start "EarthScape Local MongoDB" /D "%ROOT_DIR%" cmd /k ".local-mongo\mongodb\bin\mongod.exe --dbpath .local-mongo\data --bind_ip 127.0.0.1 --port 27017 --logpath .local-mongo\mongod.log --logappend"
timeout /t 4 >nul
goto local_db_done
:local_db_up
echo [OK]   Local MongoDB already running on port 27017
:local_db_done

rem ---- 5. Ports 5000 and 5173
set "PORT_BUSY="
netstat -ano | findstr /r /c:":5000 .*LISTENING" >nul && set "PORT_BUSY=1" && echo [WARN] Port 5000 is already in use
netstat -ano | findstr /r /c:":5173 .*LISTENING" >nul && set "PORT_BUSY=1" && echo [WARN] Port 5173 is already in use
if defined PORT_BUSY goto fail_ports
echo [OK]   Ports 5000 and 5173 are free

if /i "%MODE%"=="check" goto check_done

rem ---- 6. Start the services
echo.
echo [*] Starting Flask API on http://127.0.0.1:5000 ...
start "EarthScape API Port 5000" /D "%ROOT_DIR%" cmd /k ".venv\Scripts\python.exe backend\app.py"

echo [*] Starting React frontend on http://localhost:5173 ...
start "EarthScape Frontend Port 5173" /D "%ROOT_DIR%\frontend" cmd /k "npm run dev"

set "START_FEED=y"
if /i "%MODE%"=="nofeed" set "START_FEED=n"
rem The live sensor feed starts with everything else; "start_all.bat nofeed" skips it
if /i "%START_FEED%"=="y" start "EarthScape Live Feed" /D "%ROOT_DIR%" cmd /k ".venv\Scripts\python.exe scripts\live_feed.py"

echo.
echo [OK] Started.
echo      App:  http://localhost:5173
echo      API:  http://127.0.0.1:5000/api/health
echo      Login: admin / Admin@123   or   analyst / Analyst@123
echo.
echo      Stop everything with STOP_PROJECT.bat (or scripts\stop_all.bat)
timeout /t 6 >nul
goto end

:check_done
echo.
echo [OK] Pre-flight check finished. Nothing was started.
goto end

:no_python
echo [FAIL] Python was not found.
echo        Install Python 3.10-3.13 from python.org and tick "Add Python to PATH".
goto fail

:venv_fail
echo [FAIL] Could not create .venv. Check that Python is installed correctly.
goto fail

:deps_fail
echo [FAIL] Python dependencies could not be installed.
echo        Check your internet connection, then run this file again.
goto fail

:node_fail
echo [FAIL] Node.js or npm not found. Install Node.js LTS from nodejs.org.
goto fail

:fail_ports
echo        Close the old API or frontend window, then try again.
:fail
echo.
echo [FAIL] Startup could not continue. See the message above.
if /i not "%MODE%"=="check" pause
endlocal
exit /b 1

:end
endlocal
exit /b 0
