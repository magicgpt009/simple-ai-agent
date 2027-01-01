"""ИИ-агент: Поиск, память и Telegram-бот."""

import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from openai import OpenAI
from duckduckgo_search import DDGS
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# --- Конфигурация ---
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"), base_url=os.environ.get("OPENAI_BASE_URL"))
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
MEMORY_FILE = "memory.json"

# --- Функции инструментов ---

def search_web(query: str) -> str:
    """Поиск в интернете через DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
        return json.dumps(results, ensure_ascii=False)
    except Exception as e:
        return f"Ошибка поиска: {e}"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return [{"role": "system", "content": "Ты полезный ИИ-агент."}]

def save_memory(messages):
    with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(messages[-20:], f, ensure_ascii=False) # храним последние 20 сообщений

# --- Логика агента ---

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Поиск актуальной информации в интернете.",
            "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
        },
    },
]

async def chat_logic(user_input: str) -> str:
    messages = load_memory()
    messages.append({"role": "user", "content": user_input})
    
    response = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS_SCHEMA)
    msg = response.choices[0].message
    messages.append(msg)
    
    # (Упрощенно: здесь логика вызова инструментов, для краткости основной ответ)
    save_memory(messages)
    return msg.content or "..."

# --- Telegram Bot ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Привет! Я твой агент. Чем помочь?')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    answer = await chat_logic(update.message.text)
    await update.message.reply_text(answer)

if __name__ == "__main__":
    import sys
    if "--telegram" in sys.argv:
        token = os.environ.get("TELEGRAM_TOKEN")
        app = ApplicationBuilder().token(token).build()
        app.add_handler(CommandHandler("start", start))
        app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
        print("Telegram-бот запущен...")
        app.run_polling()
    else:
        print("Режим консоли. Используй --telegram для запуска бота.")
        # (Консольный цикл аналогичен предыдущему)
