@echo off
setlocal
cd /d "%~dp0"

set "PORT=%~1"
if "%PORT%"=="" set "PORT=8765"

set "PY_CMD="
where python >nul 2>nul
if %errorlevel%==0 set "PY_CMD=python"

if "%PY_CMD%"=="" (
    where py >nul 2>nul
    if %errorlevel%==0 set "PY_CMD=py -3"
)

if "%PY_CMD%"=="" (
    where python3 >nul 2>nul
    if %errorlevel%==0 set "PY_CMD=python3"
)

if "%PY_CMD%"=="" (
    echo [LOI] Khong tim thay Python 3. Hay cai Python 3 tai https://www.python.org/downloads/ va chon "Add Python to PATH".
    pause
    exit /b 1
)

echo ===================================================
echo   TTUD Sprint 29/11 - Local C++ Learning Platform
echo   Mo trinh duyet tai: http://127.0.0.1:%PORT%
echo   Nhan Ctrl+C trong cua so nay de tat server.
echo ===================================================
start "" http://127.0.0.1:%PORT%
%PY_CMD% server.py %PORT%
pause
