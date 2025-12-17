@echo off
REM Run API server for ProtonX Text Correction
REM Activates venv and runs the Flask API

echo ========================================
echo Starting ProtonX Text Correction API
echo ========================================
echo.

REM Check if venv exists
if not exist venv (
    echo ERROR: Virtual environment not found!
    echo Please run setup_venv.bat first
    pause
    exit /b 1
)

REM Activate venv
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

REM Run the API server
echo Starting Flask API server...
echo API will be available at: http://localhost:5001
echo.
echo Endpoints:
echo   GET  /health          - Health check
echo   POST /correct         - Chỉnh sửa một text
echo   POST /correct/batch    - Chỉnh sửa nhiều text
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py

pause

