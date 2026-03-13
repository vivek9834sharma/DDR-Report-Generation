@echo off
TITLE DDR Report Generator
COLOR 0A

echo ========================================
echo    🚀 DDR REPORT GENERATOR
echo ========================================
echo.

cd /d D:\ddr_report_generator

echo [1/4] Checking virtual environment...
if exist venv\Scripts\activate (
    echo ✅ Virtual environment found
) else (
    echo ⚠️  Virtual environment not found
    echo Creating virtual environment...
    python -m venv venv
)

echo [2/4] Activating virtual environment...
call venv\Scripts\activate

echo [3/4] Checking dependencies...
pip show openai >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
) else (
    echo ✅ Dependencies installed
)

echo [4/4] Running DDR Report Generator...
echo.
echo ========================================
python main_windows.py

echo.
echo ========================================
echo ✅ Process completed!
echo ========================================

pause