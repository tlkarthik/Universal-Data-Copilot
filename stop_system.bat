@echo off
cls
echo ================================================================================
echo    Universal Data Copilot - Stopping System
echo ================================================================================
echo.

echo [INFO] Stopping all Node.js processes...
taskkill /F /IM node.exe >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Node.js processes stopped
) else (
    echo [INFO] No Node.js processes found
)

echo [INFO] Stopping all Python processes...
taskkill /F /IM python.exe >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Python processes stopped
) else (
    echo [INFO] No Python processes found
)

echo.
echo [SUCCESS] All services stopped.
echo.
pause
