@echo off
REM Run script for ProtonX Text Correction
REM Activates venv and runs the correction script

echo ========================================
echo Running ProtonX Text Correction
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

REM Run the script
echo Running text correction script...
echo.
python protonx_text_correction.py

echo.
echo Script completed.
pause

