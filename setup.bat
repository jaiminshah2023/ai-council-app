@echo off
echo ============================================
echo  AI Innovation Council — Setup
echo ============================================
echo.

:: Step 1: Create virtual environment
echo [1/4] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Python not found. Install Python 3.11+ from python.org
    pause
    exit /b 1
)

:: Step 2: Activate venv and install dependencies
echo [2/4] Installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

:: Step 3: Seed the database
echo [3/4] Seeding database with mock data...
python -m scripts.seed
if errorlevel 1 (
    echo ERROR: Failed to seed database.
    pause
    exit /b 1
)

echo.
echo [4/4] Setup complete!
echo.
echo ============================================
echo  Run the app:   run.bat
echo  Then open:     http://localhost:8000
echo ============================================
echo.
pause
