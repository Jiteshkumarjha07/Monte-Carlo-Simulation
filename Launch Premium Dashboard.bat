@echo off
setlocal enabledelayedexpansion
title JARVIS QUANTS TERMINAL - PREMIUM DEPLOYMENT
cd /d "%~dp0"

:: --- CONFIGURATION ---
set BACKEND_PORT=8008
set FRONTEND_PORT=3000
:: Stability patch for Windows scikit-learn deadlocks
set LOKY_MAX_CPU_COUNT=1
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1

echo.
echo  ==============================================================
echo      INITIALIZING JARVIS QUANTS TERMINAL [MK-XLIV]
echo  ==============================================================
echo.

:: 1. Backend Startup
echo [1/3] Deploying Neural Calibration Engine (Backend)...
if exist .venv\Scripts\activate (
    echo [INFO] Activating virtual environment...
    set PYTHON_EXE=.venv\Scripts\python.exe
) else (
    echo [WARN] No .venv found. Using system python.
    set PYTHON_EXE=python
)

cd api
start "JARVIS_BACKEND" /min cmd /c "set LOKY_MAX_CPU_COUNT=1 && !PYTHON_EXE! main.py"
cd ..

:: 2. Frontend Startup
echo [2/3] Initializing Holographic Interface (Frontend)...
cd frontend
if not exist node_modules (
    echo [INFO] Dependencies missing. Performing first-run sync...
    call npm install
)
start "JARVIS_FRONTEND" /min cmd /c "npm run dev -- --port %FRONTEND_PORT%"
cd ..

:: 3. Launch UI
echo [3/3] Syncing Datalinks...
timeout /t 5 /nobreak > nul
echo [INFO] Opening JARVIS HUD at http://localhost:%FRONTEND_PORT%
start http://localhost:%FRONTEND_PORT%

echo.
echo  --------------------------------------------------------------
echo    SUCCESS: JARVIS IS NOW LIVE.
echo    - API: http://localhost:%BACKEND_PORT%
echo    - HUD: http://localhost:%FRONTEND_PORT%
echo  --------------------------------------------------------------
echo.
echo  Press any key to DEACTIVATE JARVIS and close all services.
echo.
pause > nul

echo [SHUTDOWN] Terminating services...
taskkill /f /fi "windowtitle eq JARVIS_BACKEND*" /t > nul 2>&1
taskkill /f /fi "windowtitle eq JARVIS_FRONTEND*" /t > nul 2>&1
taskkill /f /im node.exe > nul 2>&1
taskkill /f /im python.exe > nul 2>&1

echo [STATUS] Offline.
timeout /t 2 > nul
exit
