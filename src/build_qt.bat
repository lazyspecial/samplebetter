@echo off
REM ─────────────────────────────────────────────────────────────
REM  SampleBetter v2.0 — PySide6 build (LGPL-compliant --onedir)
REM  Run from this folder: build_qt.bat
REM ─────────────────────────────────────────────────────────────

pip install -r requirements_qt.txt

echo.
echo [1/1] Building app with PyInstaller spec...
echo.

pyinstaller --noconfirm SampleBetter.spec

if errorlevel 1 (
    echo.
    echo ERROR: PyInstaller failed. Check output above.
    pause
    exit /b 1
)

echo.
echo Build complete.
echo Output: dist\SampleBetter\SampleBetter.exe
echo.
echo NOTE: --onedir mode keeps PySide6 DLLs replaceable (LGPL compliant).
echo Ship the entire dist\SampleBetter\ folder via your installer.
pause
