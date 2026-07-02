@echo off
echo ========================================
echo Stopping Universal Data Copilot
echo ========================================
echo.

REM Kill Backend (port 8000)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000 ^| findstr LISTENING') do (
    echo Stopping Backend API (PID: %%a)
    taskkill /F /PID %%a >nul 2>&1
)

REM Kill Frontend (port 3000)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3000 ^| findstr LISTENING') do (
    echo Stopping Frontend UI (PID: %%a)
    taskkill /F /PID %%a >nul 2>&1
)

REM Kill Frontend alternate (port 3001)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3001 ^| findstr LISTENING') do (
    echo Stopping Frontend UI (PID: %%a)
    taskkill /F /PID %%a >nul 2>&1
)

echo.
echo All services stopped.
echo.
pause
