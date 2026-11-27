# EarthScape Climate Agency - Unified PowerShell Launcher
# Launches Flask API, React Frontend, and optional live feed in separate windows.
# No secrets or passwords are printed or logged.

param(
    [switch]$Check
)

# Ensure UTF-8 output encoding for console
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONUTF8 = "1"

if ($Check) {
    Write-Host "  EarthScape Climate Agency - Pre-flight Check (PowerShell)" -ForegroundColor Cyan
    Write-Host ""

    $RootDir = $PSScriptRoot + "\.."
    Set-Location $RootDir

    Write-Host "[1/4] Checking Python virtual environment..." -ForegroundColor Yellow
    $PythonExe = Join-Path $RootDir ".venv\Scripts\python.exe"
    if (-not (Test-Path $PythonExe)) {
        Write-Host "[FAIL] Python virtual environment not found at $PythonExe" -ForegroundColor Red
        Write-Host "       Please initialize the venv first: python -m venv .venv"
        exit 1
    } else {
        Write-Host "[OK]   Virtual environment found at $RootDir\.venv" -ForegroundColor Green
        & $PythonExe -c "import sys; print('      Python version:', sys.version.split()[0])"
    }

    Write-Host "[2/4] Checking Node.js and npm..." -ForegroundColor Yellow
    try {
        $npmVersion = npm --version
        Write-Host "[OK]   npm version: $npmVersion" -ForegroundColor Green
    } catch {
        Write-Host "[FAIL] npm not found in PATH" -ForegroundColor Red
        exit 1
    }
    try {
        $nodeVersion = node --version
        Write-Host "[OK]   node version: $nodeVersion" -ForegroundColor Green
    } catch {
        Write-Host "[FAIL] node not found in PATH" -ForegroundColor Red
        exit 1
    }

    Write-Host "[3/4] Checking frontend dependencies..." -ForegroundColor Yellow
    $nodeModulesPath = Join-Path $RootDir "frontend\node_modules"
    if (-not (Test-Path $nodeModulesPath)) {
        Write-Host "[NOTE] frontend\node_modules not found (npm install will run on first launch)" -ForegroundColor Yellow
    } else {
        Write-Host "[OK]   frontend\node_modules found" -ForegroundColor Green
    }

    Write-Host "[4/4] Checking port availability..." -ForegroundColor Yellow
    $port5000 = (netstat -an | Select-String ":5000")
    if (-not $port5000) {
        Write-Host "[OK]   Port 5000 (Flask API) is free" -ForegroundColor Green
    } else {
        Write-Host "[WARN] Port 5000 (Flask API) is in use" -ForegroundColor Yellow
    }
    $port5173 = (netstat -an | Select-String ":5173")
    if (-not $port5173) {
        Write-Host "[OK]   Port 5173 (Vite Frontend) is free" -ForegroundColor Green
    } else {
        Write-Host "[WARN] Port 5173 (Vite Frontend) is in use" -ForegroundColor Yellow
    }

    Write-Host ""
    Write-Host "[OK] Pre-flight check complete. Ready to launch." -ForegroundColor Green
    exit 0
}

# Ensure UTF-8 output encoding for console
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONUTF8 = "1"

Write-Host "  EarthScape Climate Agency - Unified Process Launcher (PowerShell)" -ForegroundColor Cyan
Write-Host ""

$RootDir = $PSScriptRoot + "\.."
Set-Location $RootDir

$PythonExe = Join-Path $RootDir ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    Write-Host "[!] ERROR: Python virtual environment not found at $PythonExe" -ForegroundColor Red
    return
}

# 1. Start Flask API in a new PowerShell window
Write-Host "[*] Launching Flask REST API on http://127.0.0.1:5000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$RootDir'; & '$PythonExe' backend\app.py"

# 2. Start Vite Frontend in a new PowerShell window
Write-Host "[*] Launching React + Vite Frontend on http://localhost:5173..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$RootDir\frontend'; npm run dev"

Write-Host ""
Write-Host "Services initialized:" -ForegroundColor Yellow
Write-Host "  - API Backend:       http://127.0.0.1:5000/api/health"
Write-Host "  - Frontend Portal:   http://localhost:5173"
Write-Host ""

Write-Host "[*] Starting live sensor telemetry simulator..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$RootDir'; & '$PythonExe' scripts\live_feed.py"

Write-Host "`n[OK] All services running in their respective windows." -ForegroundColor Cyan