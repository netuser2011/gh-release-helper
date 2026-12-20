@echo off
chcp 65001 >nul
cd /d "%~dp0"
title GitHub Release Download Helper - GUI

rem ---------------------------------------------------------------------
rem  Double-click this file to open the modern GUI window.
rem  Keep this batch file ASCII-only on purpose: cmd.exe re-reads the file
rem  by byte offset after chcp switches the code page, so multi-byte text
rem  can split a line and run its tail as a command. All Chinese messages
rem  are produced by the Python program, not here.
rem ---------------------------------------------------------------------

set "PYCMD="
if exist "%~dp0.venv\Scripts\python.exe" (
    set "PYCMD=%~dp0.venv\Scripts\python.exe"
    goto python_found
)

where py >nul 2>nul
if errorlevel 1 goto find_python
py -3 --version >nul 2>nul
if errorlevel 1 goto find_python
set "PYCMD=py -3"
goto python_found

:find_python
where python >nul 2>nul
if errorlevel 1 goto python_found
set "PYCMD=python"

:python_found

if not defined PYCMD (
    echo [ERROR] No Python interpreter found on PATH.
    echo         Install Python 3.10+ from https://www.python.org/downloads/
    echo         and tick "Add Python to PATH" during setup.
    echo.
    pause
    exit /b 1
)

%PYCMD% -c "import PySide6, requests, httpx, truststore" >nul 2>nul
if errorlevel 1 (
    echo [ERROR] GUI dependencies are missing.
    echo         Please run: python -m pip install -r requirements.txt
    echo         using the Python interpreter inside this project's .venv.
    echo.
    pause
    exit /b 1
)

%PYCMD% main.py --gui

echo.
echo GUI closed. Any traceback is also saved in crash.log next to this file.
pause
