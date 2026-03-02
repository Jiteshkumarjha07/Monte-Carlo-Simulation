@echo off
title Premium Quants Simulator
cd /d "%~dp0"
echo Launching Quants Dashboard...
python main.py
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] The application crashed or Python is not installed.
    pause
)
pause
