@echo off
set USAGE_FILE=%APPDATA%\SampleBetter\usage.json

if exist "%USAGE_FILE%" (
    del "%USAGE_FILE%"
    echo.
    echo  Reset complete! Cooldown cleared and session count restored to 15.
    echo.
) else (
    echo.
    echo  Nothing to reset — already fresh.
    echo.
)
pause
