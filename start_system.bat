@echo off
cls
echo ================================================================================
echo    Universal Data Copilot - Starting System
echo ================================================================================
echo.

REM Check directories
if not exist "backend" (
    echo [ERROR] Backend directory not found!
    pause
    exit /b 1
)

if not exist "frontend" (
    echo [ERROR] Frontend directory not found!
    pause
    exit /b 1
)

REM Kill ALL Node.js and Python processes (to ensure clean start)
echo [INFO] Stopping all existing services...
taskkill /F /IM node.exe >nul 2>&1
taskkill /F /IM python.exe >nul 2>&1
timeout /t 2 /nobreak > nul
echo [INFO] All services stopped.
echo.

REM Delete old log files
if exist backend.log del backend.log
if exist frontend.log del frontend.log

REM Start backend in background
echo [INFO] Starting backend server on port 8000...
start /B cmd /c "cd /d %~dp0backend && uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload > ../backend.log 2>&1"

echo [INFO] Waiting for backend to initialize...
timeout /t 5 /nobreak > nul

REM Start frontend in background
echo [INFO] Starting frontend server on port 3000...
start /B cmd /c "cd /d %~dp0frontend && npm run dev -- -p 3000 > ../frontend.log 2>&1"

echo [INFO] Waiting for frontend to initialize...
timeout /t 8 /nobreak > nul

echo.
echo ================================================================================
echo [SUCCESS] System is running!
echo ================================================================================
echo.

REM Check actual ports and display
echo Checking services...
netstat -ano | findstr "LISTENING" | findstr ":8000" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Backend:  http://localhost:8000
) else (
    echo [ERROR] Backend not running! Check backend.log
)

netstat -ano | findstr "LISTENING" | findstr ":3000" >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Frontend: http://localhost:3000
    set FRONTEND_PORT=3000
) else (
    netstat -ano | findstr "LISTENING" | findstr ":3001" >nul 2>&1
    if %errorlevel% equ 0 (
        echo [WARN] Frontend running on port 3001 instead of 3000
        set FRONTEND_PORT=3001
    ) else (
        echo [ERROR] Frontend not running! Check frontend.log
        set FRONTEND_PORT=3000
    )
)

echo.
echo Logs:
echo   - Backend:  backend.log
echo   - Frontend: frontend.log
echo.
echo Opening browser...
timeout /t 2 /nobreak > nul
start http://localhost:%FRONTEND_PORT%
echo.
echo [INFO] System is running. Press any key to stop all services...
pause > nul

REM Stop services when user presses a key
echo.
echo [INFO] Stopping services...
taskkill /F /IM node.exe >nul 2>&1
taskkill /F /IM python.exe >nul 2>&1
echo [SUCCESS] All services stopped.
timeout /t 2 /nobreak > nul
