@echo off
echo ==================================================
echo   Installing AI Agent...
echo ==================================================

:: Try 'py' launcher first, then 'python'
where py >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_CMD=py
) else (
    where python >nul 2>&1
    if %errorlevel% equ 0 (
        set PYTHON_CMD=python
    ) else (
        echo [ERROR] Python not found! Please install it from python.org
        pause
        exit /b
    )
)

echo [INFO] Using %PYTHON_CMD%...

:: Create venv
if not exist venv (
    echo [INFO] Creating virtual environment...
    %PYTHON_CMD% -m venv venv
)

:: Install deps
echo [INFO] Installing dependencies...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo ==================================================
echo   Installation complete!
echo ==================================================
echo.
echo 1. Create a file named .env with your keys
echo 2. Run start_bot.bat to start the agent
pause
