@echo off
cd /d "%~dp0src"
echo Starting SampleBetter preview...
python lofi_detector_qt.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo  Something went wrong. See error above.
    pause
)
