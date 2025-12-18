@echo off
echo ========================================
echo   DATABASE CLEANUP FOR SCHEMA UPDATE
echo ========================================
echo.
echo WARNING: This will delete your existing database!
echo All users and stories will be removed.
echo.
pause

echo.
echo Deleting old database files...

cd backend

if exist "sql_app.db" (
    del /F "sql_app.db"
    echo [OK] Deleted sql_app.db
)

if exist "databse.db" (
    del /F "databse.db"
    echo [OK] Deleted databse.db
)

if exist "backend.db" (
    del /F "backend.db"
    echo [OK] Deleted backend.db
)

if exist "*.db-shm" (
    del /F "*.db-shm"
    echo [OK] Deleted lock files
)

if exist "*.db-wal" (
    del /F "*.db-wal"
    echo [OK] Deleted WAL files
)

echo.
echo [DONE] Database cleaned. New schema will be created on next startup.
echo.
echo Next steps:
echo 1. Run: python main.py
echo 2. The database will auto-create with new columns
echo 3. Register a new user and test!
echo.
pause
