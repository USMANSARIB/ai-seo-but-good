@echo off
echo Starting scan wrapper...
echo Args: %*
python scripts/run_scan.py %*
if %ERRORLEVEL% NEQ 0 (
    echo Scan failed with error code %ERRORLEVEL%
    pause
) else (
    echo Scan completed successfully
    timeout /t 5
)
