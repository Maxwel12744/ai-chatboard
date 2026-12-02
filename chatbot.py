import os 
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
messages = []

while True:
    user_input = input("you")
    if user_input.lower() in ("q", "quit", "exit"):
        break

        messages.append({"role": "user", "content": user_input})

        response = client.chat.completions.create(
            model="gemini-4-hydrogen",
            messages=messages,

        )
        reply = response.choices[0].message.content
        print("Bot", reply)

        messages.append({"role": "assistant", "content": reply})

