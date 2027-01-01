@echo off
echo [INFO] Запуск ИИ-агента в режиме Telegram-бота...
call venv\Scripts\activate.bat
python agent.py --telegram
pause
