@echo off
REM ─────────────────────────────────────────────────────────────────────────
REM  SampleBetter — Full Windows build pipeline
REM  Run from the installer\ folder: build_installer.bat
REM
REM  Prerequisites:
REM    pip install PySide6 pyaudiowpatch librosa numpy scipy soundfile sounddevice pyinstaller
REM    Inno Setup 6 installed at default path (or update ISCC path below)
REM ─────────────────────────────────────────────────────────────────────────

setlocal enabledelayedexpansion

echo.
echo ╔══════════════════════════════════════════╗
echo ║   SampleBetter  —  Windows Build         ║
echo ╚══════════════════════════════════════════╝
echo.

REM ── Step 1: Install dependencies ─────────────────────────────────────────
echo [1/4] Installing Python dependencies...
cd ..\src
pip install -r requirements_qt.txt --quiet
if errorlevel 1 (
    echo ERROR: pip install failed.
    pause
    exit /b 1
)
echo [1/4] Dependencies installed.
echo.

REM ── Step 2: PyInstaller build via spec file ───────────────────────────────
echo [2/4] Building app with PyInstaller (SampleBetter.spec)...
pyinstaller --noconfirm SampleBetter.spec

if errorlevel 1 (
    echo.
    echo ERROR: PyInstaller failed. Check output above.
    pause
    exit /b 1
)
echo [2/4] PyInstaller done.
echo.

REM ── Step 3: Inno Setup compile ───────────────────────────────────────────
echo [3/4] Compiling installer with Inno Setup...
cd ..\installer

REM Default Inno Setup 6 install path — update if installed elsewhere
set ISCC="C:\Program Files (x86)\Inno Setup 6\ISCC.exe"

if not exist %ISCC% (
    echo.
    echo ERROR: Inno Setup not found at %ISCC%
    echo Download from: https://jrsoftware.org/isinfo.php
    pause
    exit /b 1
)

%ISCC% SampleBetter.iss

if errorlevel 1 (
    echo.
    echo ERROR: Inno Setup compile failed.
    pause
    exit /b 1
)
echo [3/4] Installer compiled.
echo.

REM ── Step 4: Summary ──────────────────────────────────────────────────────
echo [4/4] Build complete!
echo.
echo   App folder : src\dist\SampleBetter\
echo   Installer  : installer\Output\SampleBetter_Setup_2.0.0.exe
echo.
echo Post-build checklist:
echo   [ ] Test installer on a clean Windows 10/11 machine
echo   [ ] Verify Free tier: 15-detection daily limit enforced
echo   [ ] Verify Pro tier: activate with a test Gumroad key
echo   [ ] Verify update banner: rename latest_version.txt to 2.0.1 temporarily
echo   [ ] Code-sign the installer EXE (signtool) to remove SmartScreen warning
echo   [ ] Upload SampleBetter_Setup_2.0.0.exe to Gumroad as the product file
echo   [ ] Upload latest_version.txt to getsamplebetter.com/latest_version.txt
echo.
pause
