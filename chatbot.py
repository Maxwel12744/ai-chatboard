import os
import json
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import time

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

SYSTEM_PROMPT = "You are a friendly Python tutor. Keep answers short and clear."
MAX_MESSAGES = 20
MAX_RETRIES = 3
HISTORY_FILE = Path("conversation.json")


def load_messages():
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            print("Could not read the saved conversation. Starting fresh.")
    return [{"role": "system", "content": SYSTEM_PROMPT}]


def save_messages(messages):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, indent=2, ensure_ascii=False)


messages = load_messages()

while True:
    user_input = input("You: ")
    if user_input.lower() in ("q", "quit", "exit"):
        break

    messages.append({"role": "user", "content": user_input})

    try:
        response = client.chat.completions.create(
            model="gemini-4-hydrogen",
            messages=messages,
        )
    except Exception as e:
        print("Error:", e)
        messages.pop()
        continue

    reply = response.choices[0].message.content
    print("Bot:", reply)
    messages.append({"role": "assistant", "content": reply})

    if len(messages) > MAX_MESSAGES + 1:
        messages = [messages[0]] + messages[-MAX_MESSAGES:]

    save_messages(messages)