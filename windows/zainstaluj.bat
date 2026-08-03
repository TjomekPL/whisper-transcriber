@echo off
setlocal enabledelayedexpansion
cd /d "%~dp0"

set /p CURRENT_VERSION=<VERSION
if "%CURRENT_VERSION%"=="" set "CURRENT_VERSION=0.0"

echo Instalator Transkrypcja Whisper v%CURRENT_VERSION%
echo.

set "VENV_DIR=%~dp0venv"
set "VERSION_MARKER=%VENV_DIR%\installed_version.txt"

REM --- sprzatanie starej instalacji, jesli wersja sie nie zgadza ---
if exist "%VENV_DIR%" (
    set "OLD_VERSION="
    if exist "%VERSION_MARKER%" (
        for /f "usebackq delims=" %%v in ("%VERSION_MARKER%") do set "OLD_VERSION=%%v"
    )
    if not "!OLD_VERSION!"=="!CURRENT_VERSION!" (
        echo Wykryto starsze/inne srodowisko ^(wersja: !OLD_VERSION!^).
        echo Usuwam stare srodowisko i instaluje od nowa...
        rmdir /s /q "%VENV_DIR%"
    )
)

REM --- instalacja zaleznosci ---
if not exist "%VENV_DIR%" (
    echo Tworze srodowisko wirtualne...
    python -m venv "%VENV_DIR%"
    if errorlevel 1 (
        echo BLAD: nie znaleziono komendy python. Zainstaluj Pythona z python.org
        echo i zaznacz "Add python.exe to PATH" podczas instalacji.
        pause
        exit /b 1
    )
)

call "%VENV_DIR%\Scripts\activate.bat"
echo Instaluje zaleznosci ^(PyQt6, faster-whisper^)...
pip install --upgrade pip -q
pip install -r requirements.txt
echo !CURRENT_VERSION!>"%VERSION_MARKER%"
call "%VENV_DIR%\Scripts\deactivate.bat"

echo.
echo Zaleznosci zainstalowane.
echo.

echo Tworze skrot na pulpicie...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0utworz_skrot.ps1"

echo.
echo Instalacja zakonczona.
pause
