# simple-ai-agent

Максимально простой ИИ-агент на Python с циклом вызова инструментов (tool calling).

## Встроенные инструменты
- `get_current_time` — текущие дату и время
- `calculate` — вычисление арифметических выражений
- `list_files` — список файлов и папок в директории
- `read_file` — чтение текстового файла (UTF-8)
- `write_file` — создание/перезапись текстового файла (UTF-8)
- `fetch_url` — загрузка веб-страницы и извлечение текста
- `get_weather` — текущая погода по городу (через бесплатный Open-Meteo API, ключ не нужен)

Поддерживается любой OpenAI-совместимый API (OpenAI, DeepSeek и др.).

## Установка и запуск

```bash
pip install -r requirements.txt
```

Задай API-ключ (пример для PowerShell):

```powershell
$env:OPENAI_API_KEY="твой_ключ"
# Необязательно (например, для DeepSeek):
# $env:OPENAI_BASE_URL="https://api.deepseek.com"
# $env:OPENAI_MODEL="deepseek-chat"
python agent.py
```

Для выхода введи `exit`.
