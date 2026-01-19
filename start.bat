@echo off
REM Windows batch script for Finance GraphRAG startup
REM This is a simple alternative to the Python start.py script

echo.
echo ============================================================
echo Finance GraphRAG - Windows Startup
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)

echo Checking for required packages...
python -c "import fastapi, streamlit" >nul 2>&1
if errorlevel 1 (
    echo Error: Required packages not installed
    echo Please run: pip install -r requirements.txt
    pause
    exit /b 1
)

echo.
echo Starting Finance GraphRAG...
echo Use: python start.py
echo.
echo This will:
echo   1. Start FastAPI backend on http://localhost:8000
echo   2. Start Streamlit frontend on http://localhost:8501
echo.

python start.py

pause
