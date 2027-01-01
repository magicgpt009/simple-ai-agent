@echo off
echo [INFO] Starting AI Agent in Telegram mode...
call venv\Scripts\activate.bat
python agent.py --telegram
pause
