@echo off
echo ==================================================
echo   Установка ИИ-агента...
echo ==================================================

:: Проверка наличия Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ОШИБКА] Python не найден! Установите его с сайта python.org
    pause
    exit /b
)

:: Создание виртуального окружения
if not exist venv (
    echo [INFO] Создание виртуального окружения...
    python -m venv venv
)

:: Активация и установка библиотек
echo [INFO] Установка зависимостей...
call venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ==================================================
echo   Установка завершена успешно!
echo ==================================================
echo.
echo Теперь создайте файл .env с вашими ключами:
echo OPENAI_API_KEY=ваш_ключ
echo TELEGRAM_TOKEN=токен_бота (если нужно)
echo.
echo Для запуска бота используйте start_bot.bat
pause
