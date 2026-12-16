@echo off
REM ---- Smart Agriculture & Drought Risk Monitoring Dashboard (Windows launcher) ----
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python 3.9 or newer from https://www.python.org and tick "Add Python to PATH".
    pause
    exit /b 1
)

if not exist "venv\Scripts\activate.bat" (
    echo Creating virtual environment ...
    python -m venv venv
)
call venv\Scripts\activate.bat

echo Installing / checking requirements ...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo Installation failed. Check your internet connection and try again.
    pause
    exit /b 1
)

echo Starting dashboard - your browser will open at http://localhost:8501
python -m streamlit run dashboard\app.py
pause
