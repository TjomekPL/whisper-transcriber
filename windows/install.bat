@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

set /p VERSION=<VERSION
if "%VERSION%"=="" set "VERSION=0.0"

echo Whisper Transcriber installer v%VERSION%
echo.

REM --- check Python is installed ---
where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found on this computer.
    echo.
    echo Opening the Python download page in your browser...
    start https://www.python.org/downloads/
    echo.
    echo IMPORTANT: during installation, check the box that says
    echo "Add python.exe to PATH" at the bottom of the first screen.
    echo.
    echo After installing Python, run this install.bat again.
    pause
    exit /b 1
)

set "VENV_DIR=%~dp0venv"
set "HASH_MARKER=%VENV_DIR%\requirements_hash.txt"

REM --- compute a hash of requirements.txt (to know if deps changed) ---
set "CURRENT_HASH="
for /f "usebackq delims=" %%h in (`powershell -NoProfile -Command "(Get-FileHash -Algorithm SHA256 -Path 'requirements.txt').Hash"`) do set "CURRENT_HASH=%%h"

set "NEEDS_INSTALL=1"

if exist "%VENV_DIR%\Scripts\python.exe" if exist "%HASH_MARKER%" (
    set "OLD_HASH="
    for /f "usebackq delims=" %%v in ("%HASH_MARKER%") do set "OLD_HASH=%%v"
    if "!OLD_HASH!"=="!CURRENT_HASH!" (
        "%VENV_DIR%\Scripts\python.exe" -c "from PyQt6.QtWidgets import QApplication; from faster_whisper import WhisperModel; import huggingface_hub, requests" >nul 2>nul
        if not errorlevel 1 (
            set "NEEDS_INSTALL=0"
        )
    )
)

if "%NEEDS_INSTALL%"=="0" (
    echo Dependencies are already up to date - skipping reinstall.
) else (
    if exist "%VENV_DIR%" (
        echo Existing environment is outdated or incomplete - reinstalling...
        rmdir /s /q "%VENV_DIR%"
    )

    echo Creating virtual environment, this can take a minute...
    python -m venv "%VENV_DIR%"

    call "%VENV_DIR%\Scripts\activate.bat"
    echo Installing dependencies ^(PyQt6, faster-whisper^)...
    echo This can take a few minutes, please wait...
    pip install -q -r requirements.txt
    call "%VENV_DIR%\Scripts\deactivate.bat"

    echo !CURRENT_HASH!>"%HASH_MARKER%"
    echo Dependencies installed.
)

echo.
echo Creating a desktop shortcut...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0create_shortcut.ps1"

echo.
echo ================================================
echo   Installation complete!
echo   Look for "Whisper Transcriber" on your desktop.
echo ================================================
pause
