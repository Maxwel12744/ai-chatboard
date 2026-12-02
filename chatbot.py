import os 
from dotenv import load_dotenv
from openai import OpenAI
import json
from pathlib import Path

HISTORY_FILE = Path("conversation.json")

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

SYSTEM_PROMPT = "You are a friendly Python tutor. Keep answers short and clear."
MAX_MESSAGES = 20   # keep only the most recent messages

messages = [{"role": "system", "content": SYSTEM_PROMPT}]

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
        messages.pop()          # remove the failed user message
        continue

    reply = response.choices[0].message.content
    print("Bot:", reply)
    messages.append({"role": "assistant", "content": reply})

    # keep the system prompt plus the last MAX_MESSAGES messages
    if len(messages) > MAX_MESSAGES + 1:
        messages = [messages[0]] + messages[-MAX_MESSAGES:]

