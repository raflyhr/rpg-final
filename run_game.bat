@echo off
REM RPG Game GUI Launcher
REM This script installs PyQt5 and launches the game

echo ====================================
echo  RPG Game - PyQt5 Desktop Edition
echo ====================================
echo.

REM Check if PyQt5 is installed
python -c "import PyQt5" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing PyQt5...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo Error installing dependencies!
        pause
        exit /b 1
    )
)

echo Launching game...
python game_gui.py

pause
