@echo off
rem ghd launcher: run the GitHub Release downloader from any directory.
rem Keep this file ASCII-only (see Run.bat for why). It finds the project's
rem Python, then hands every argument straight to ghd.py.
setlocal
set "SCRIPT_DIR=%~dp0"

if exist "%SCRIPT_DIR%.venv\Scripts\python.exe" (
    "%SCRIPT_DIR%.venv\Scripts\python.exe" "%SCRIPT_DIR%ghd.py" %*
    exit /b %ERRORLEVEL%
)

where py >nul 2>nul
if not errorlevel 1 (
    py -3 "%SCRIPT_DIR%ghd.py" %*
    exit /b %ERRORLEVEL%
)

where python >nul 2>nul
if not errorlevel 1 (
    python "%SCRIPT_DIR%ghd.py" %*
    exit /b %ERRORLEVEL%
)

echo [ERROR] No Python interpreter found. Install Python 3.10+ first.
exit /b 1
