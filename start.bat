@echo off
echo ============================================
echo  Starting Choose Your Own Adventure AI
echo ============================================
echo.

REM Check if backend .env exists
if not exist "backend\.env" (
    echo ERROR: backend\.env file not found!
    echo Please create backend\.env with required variables.
    echo See backend\.env.example for template.
    pause
    exit /b 1
)

REM Start backend
echo [1/2] Starting Backend Server...
cd backend
start "Backend Server" cmd /k "python main.py"
cd ..

REM Wait a bit for backend to start
timeout /t 3 /nobreak > nul

REM Start frontend
echo [2/2] Starting Frontend Server...
cd frontend
start "Frontend Server" cmd /k "npm run dev"
cd ..

echo.
echo ============================================
echo  Both servers are starting...
echo  Backend: http://localhost:8000
echo  Frontend: http://localhost:5173
echo  API Docs: http://localhost:8000/docs
echo ============================================
echo.
echo Press any key to close this window...
pause > nul
