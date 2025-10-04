@echo off
echo ================================================
echo   Haroon Communication Patterns - Feature 1
echo   Customer Account Management (Request-Response)
echo ================================================
echo.

echo [1/4] Checking Docker services...
docker-compose ps

echo.
echo [2/4] Starting Backend API...
echo Backend will run at: http://localhost:8000
echo API Docs available at: http://localhost:8000/docs
echo.

cd backend
start "Backend API" cmd /k "python main.py"
cd ..

echo.
echo [3/4] Starting Frontend Server...
echo Frontend will run at: http://localhost:8080
echo.

start "Frontend Server" cmd /k "python serve_frontend.py"

echo.
echo [4/4] Opening Frontend in browser...
timeout /t 3 /nobreak >nul
start "" "http://localhost:8080"

echo.
echo ================================================
echo   Application Started Successfully!
echo ================================================
echo.
echo Services:
echo - Frontend:   http://localhost:8080
echo - Backend API: http://localhost:8000
echo - API Docs:   http://localhost:8000/docs
echo - RabbitMQ:   http://localhost:15672
echo.
echo Two terminal windows have opened:
echo   1. Backend API Server
echo   2. Frontend HTTP Server
echo.
echo Close those windows to stop the servers.
echo.
echo Press any key to exit this window...
pause >nul
