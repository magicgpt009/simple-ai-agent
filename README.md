# simple-ai-agent

Максимально простой ИИ-агент на Python с циклом вызова инструментов (tool calling).

## Возможности
- Диалог с моделью в консоли
- Вызов инструментов (`get_current_time`, `calculate`)
- Поддержка любого OpenAI-совместимого API (OpenAI, DeepSeek и др.)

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
