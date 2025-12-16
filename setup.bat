@echo off
echo ===============================================
echo   Choose Your Own Adventure AI - First Setup
echo ===============================================
echo.

echo [Step 1/5] Creating frontend .env file...
if not exist "frontend\.env" (
    copy "frontend\.env.example" "frontend\.env"
    echo ✓ Created frontend\.env
) else (
    echo ℹ frontend\.env already exists
)

echo.
echo [Step 2/5] Generating security keys...
cd backend
python scripts\generate_secrets.py > secrets.txt
echo ✓ Security keys generated in backend\secrets.txt

echo.
echo [Step 3/5] Please update backend\.env file with the keys from secrets.txt
echo.
echo Opening backend\.env for editing...
notepad backend\.env
echo.
echo Did you update JWT_SECRET and FERNET_KEY? (Y/N)
set /p updated=
if /i not "%updated%"=="Y" (
    echo Please update backend\.env with the generated keys before continuing.
    pause
    exit /b 1
)

cd ..

echo.
echo [Step 4/5] Installing backend dependencies...
cd backend
pip install -r requirements.txt
cd ..

echo.
echo [Step 5/5] Installing frontend dependencies...
cd frontend
call npm install
cd ..

echo.
echo ===============================================
echo   Setup Complete!
echo ===============================================
echo.
echo Next step: Run start.bat to launch the application
echo.
pause
