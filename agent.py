"""Максимально простой ИИ-агент с поддержкой вызова инструментов (tool calling)."""

import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

from openai import OpenAI

# Можно указать любой OpenAI-совместимый API через переменные окружения:
# OPENAI_API_KEY, OPENAI_BASE_URL (необязательно), OPENAI_MODEL (необязательно)
client = OpenAI(
    api_key=os.environ.get("OPENAI_API_KEY"),
    base_url=os.environ.get("OPENAI_BASE_URL"),
)
MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")


# --- Инструменты, которые может вызывать агент ---

def get_current_time() -> str:
    """Возвращает текущие дату и время."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def calculate(expression: str) -> str:
    """Вычисляет простое математическое выражение."""
    allowed = set("0123456789+-*/(). %")
    if not all(ch in allowed for ch in expression):
        return "Ошибка: недопустимые символы в выражении"
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as e:
        return f"Ошибка вычисления: {e}"


def list_files(directory: str = ".") -> str:
    """Возвращает список файлов и папок в указанной директории."""
    try:
        p = Path(directory)
        if not p.exists():
            return f"Ошибка: путь '{directory}' не найден"
        if not p.is_dir():
            return f"Ошибка: '{directory}' не является папкой"
        items = sorted(p.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
        lines = [f"{'[DIR] ' if x.is_dir() else '[FILE]'} {x.name}" for x in items[:100]]
        return "\n".join(lines) if lines else "Папка пуста"
    except Exception as e:
        return f"Ошибка чтения директории: {e}"


def read_file(path: str) -> str:
    """Читает текстовый файл (UTF-8) и возвращает его содержимое."""
    try:
        p = Path(path)
        if not p.is_file():
            return f"Ошибка: файл '{path}' не найден"
        content = p.read_text(encoding="utf-8")
        return content[:12000] if len(content) > 12000 else content
    except Exception as e:
        return f"Ошибка чтения файла: {e}"


def write_file(path: str, content: str) -> str:
    """Создаёт или перезаписывает текстовый файл (UTF-8)."""
    try:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return f"Файл '{path}' успешно сохранён ({len(content)} символов)."
    except Exception as e:
        return f"Ошибка записи файла: {e}"


def fetch_url(url: str) -> str:
    """Загружает веб-страницу по URL и возвращает её текст."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "simple-ai-agent/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        # Убираем скрипты, стили и HTML-теги
        text = re.sub(r"<(script|style).*?>.*?</\1>", " ", raw, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:10000] if len(text) > 10000 else text
    except Exception as e:
        return f"Ошибка загрузки URL: {e}"


def get_weather(city: str) -> str:
    """Возвращает текущую погоду для города через бесплатный Open-Meteo API."""
    try:
        q = urllib.parse.urlencode({"name": city, "count": 1, "language": "ru", "format": "json"})
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?{q}"
        with urllib.request.urlopen(geo_url, timeout=10) as resp:
            geo = json.loads(resp.read().decode("utf-8"))
        if not geo.get("results"):
            return f"Город '{city}' не найден"
        loc = geo["results"][0]
        lat, lon = loc["latitude"], loc["longitude"]
        name = loc.get("name", city)
        country = loc.get("country", "")

        weather_url = (
            f"https://api.open-meteo.com/v1/forecast"
            f"?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
        )
        with urllib.request.urlopen(weather_url, timeout=10) as resp:
            w = json.loads(resp.read().decode("utf-8"))
        cur = w.get("current", {})
        return (
            f"Погода в {name} ({country}): "
            f"{cur.get('temperature_2m')}°C, "
            f"влажность {cur.get('relative_humidity_2m')}%, "
            f"ветер {cur.get('wind_speed_10m')} км/ч"
        )
    except Exception as e:
        return f"Ошибка получения погоды: {e}"


TOOLS_MAP = {
    "get_current_time": get_current_time,
    "calculate": calculate,
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
    "fetch_url": fetch_url,
    "get_weather": get_weather,
}

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Возвращает текущие дату и время.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Вычисляет арифметическое выражение, например '2 + 2 * 10'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Математическое выражение",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "Показывает список файлов и папок в указанной директории.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "Путь к папке (по умолчанию текущая '.')",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Читает текстовый файл (UTF-8) и возвращает его содержимое.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Путь к файлу",
                    }
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Создаёт или перезаписывает текстовый файл (UTF-8).",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Путь к файлу",
                    },
                    "content": {
                        "type": "string",
                        "description": "Текст для записи в файл",
                    },
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "fetch_url",
            "description": "Загружает веб-страницу по URL и возвращает её очищенный текст.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "Полный URL страницы (http:// или https://)",
                    }
                },
                "required": ["url"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Возвращает текущую погоду для указанного города.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Название города, например 'Москва'",
                    }
                },
                "required": ["city"],
            },
        },
    },
]


# --- Основной цикл агента ---

def run_agent(user_message: str, messages: list) -> str:
    messages.append({"role": "user", "content": user_message})

    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS_SCHEMA,
        )
        msg = response.choices[0].message
        messages.append(msg)

        # Если модель не вызывает инструменты — возвращаем финальный ответ
        if not msg.tool_calls:
            return msg.content or ""

        # Выполняем каждый вызванный инструмент и возвращаем результат модели
        for tool_call in msg.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments or "{}")
            print(f"  [инструмент] {fn_name}({fn_args})")
            func = TOOLS_MAP.get(fn_name)
            result = func(**fn_args) if func else f"Неизвестный инструмент: {fn_name}"
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                }
            )


def main():
    if not os.environ.get("OPENAI_API_KEY"):
        print("Ошибка: задай переменную окружения OPENAI_API_KEY.")
        return

    print(f"Простой ИИ-агент запущен (модель: {MODEL}). Введи 'exit' для выхода.")
    print(f"Доступные инструменты: {', '.join(TOOLS_MAP.keys())}\n")
    messages = [
        {
            "role": "system",
            "content": "Ты полезный ИИ-агент. При необходимости используй доступные инструменты.",
        }
    ]

    while True:
        user_input = input("Ты: ").strip()
        if user_input.lower() in {"exit", "quit", "выход"}:
            break
        if not user_input:
            continue
        answer = run_agent(user_input, messages)
        print(f"Агент: {answer}\n")


if __name__ == "__main__":
    main()
