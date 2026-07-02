@echo off
echo ========================================
echo Universal Data Copilot - Starting
echo ========================================
echo.

echo Checking for existing processes...
echo.

REM Kill any process using port 8000 (Backend)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :8000 ^| findstr LISTENING') do (
    echo Killing process on port 8000 (PID: %%a)
    taskkill /F /PID %%a >nul 2>&1
)

REM Kill any process using port 3000 (Frontend)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3000 ^| findstr LISTENING') do (
    echo Killing process on port 3000 (PID: %%a)
    taskkill /F /PID %%a >nul 2>&1
)

REM Kill any process using port 3001 (Frontend alternate)
for /f "tokens=5" %%a in ('netstat -aon ^| findstr :3001 ^| findstr LISTENING') do (
    echo Killing process on port 3001 (PID: %%a)
    taskkill /F /PID %%a >nul 2>&1
)

echo.
echo Starting fresh services...
echo.

REM Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"

REM Start Backend
echo Starting Backend API on port 8000...
start "Backend API - Port 8000" cmd /k "cd /d "%SCRIPT_DIR%backend" && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

timeout /t 3 /nobreak >nul

REM Start Frontend
echo Starting Frontend UI on port 3000...
start "Frontend UI - Port 3000" cmd /k "cd /d "%SCRIPT_DIR%frontend" && npm run dev"

timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo Services Started!
echo ========================================
echo.
echo Backend API: http://localhost:8000
echo Frontend UI: http://localhost:3000
echo API Docs: http://localhost:8000/docs
echo.
echo Two terminal windows have opened.
echo Close them to stop the services.
echo.
echo Press any key to close this window...
pause >nul
