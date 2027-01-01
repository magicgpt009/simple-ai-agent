"""Максимально простой ИИ-агент с поддержкой вызова инструментов (tool calling)."""

import json
import os
from datetime import datetime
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


TOOLS_MAP = {
    "get_current_time": get_current_time,
    "calculate": calculate,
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

    print(f"Простой ИИ-агент запущен (модель: {MODEL}). Введи 'exit' для выхода.\n")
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
