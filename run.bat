@echo off
echo Starting Full Stack FastAPI Project...
echo.

REM Start Backend in new window
echo Starting Backend Server...
start "Backend Server" cmd /k "cd /d %~dp0backend && .venv\Scripts\python.exe -m fastapi run --reload app/main.py"

REM Wait a moment for backend to initialize
timeout /t 3 /nobreak >nul

REM Start Frontend in new window
echo Starting Frontend Development Server...
start "Frontend Server" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ========================================
echo Full Stack Started Successfully!
echo ========================================
echo.
echo Available URLs:
echo   Frontend:  http://localhost:5173
echo   Backend:   http://localhost:8000
echo   API Docs:  http://localhost:8000/docs
echo.
echo Login Credentials:
echo   Email:     admin@example.com
echo   Password:  changethis
echo.
echo Database: SQLite (local file: backend/sql_app.db)
echo.
echo Two new windows have been opened for backend and frontend.
echo You can close this window.
pause
