import os
import json
import time
from pathlib import Path
from openai import APIConnectionError, APIStatusError


from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    print("Base URL:", client.base_url)
    print("Model:", MODEL)
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

# ---------- Settings ----------
MODEL = "gemini-5-hydrogen"
SYSTEM_PROMPT = "You are a friendly Python tutor. Keep answers short and clear."
MAX_MESSAGES = 20          # keep only the most recent messages
MAX_RETRIES = 3            # attempts per request
HISTORY_FILE = Path("conversation.json")


# ---------- Saving and loading ----------
def load_messages():
    """Load saved messages, or start fresh if there is no valid file."""
    if HISTORY_FILE.exists():
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            print("Could not read the saved conversation. Starting fresh.")
    return [{"role": "system", "content": SYSTEM_PROMPT}]


def save_messages(messages):
    """Write the messages list to disk as JSON."""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(messages, f, indent=2, ensure_ascii=False)


# ---------- API call with retries ----------

from openai import APIConnectionError, APIStatusError

def get_reply(messages):
    """Send the conversation to the model. Retry only on temporary errors."""
    for attempt in range(MAX_RETRIES):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
            )
            return response.choices[0].message.content

        except APIStatusError as e:
            print(f"Error {e.status_code}: {e}")
            # 429 (rate limit) and 5xx (server problems) are temporary: retry.
            # Anything else (401, 403, 404...) will not fix itself: stop.
            if e.status_code != 429 and e.status_code < 500:
                return None

        except APIConnectionError as e:
            print(f"Connection problem: {e}")

        if attempt < MAX_RETRIES - 1:
            time.sleep(2 ** attempt)

    return None

# ---------- Chat loop ----------
def main():
    messages = load_messages()
    print("Chatbot ready. Type 'q' to quit, or 'clear' to start over.")

    while True:
        user_input = input("You: ").strip()

        if not user_input:
            continue

        if user_input.lower() in ("q", "quit", "exit"):
            break

        if user_input.lower() == "clear":
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            save_messages(messages)
            print("Conversation cleared.")
            continue

        messages.append({"role": "user", "content": user_input})

        reply = get_reply(messages)

        if reply is None:
            print("Could not get a reply. Please try again.")
            messages.pop()          # remove the failed user message
            continue

        print("Bot:", reply)
        messages.append({"role": "assistant", "content": reply})

        # keep the system prompt plus the last MAX_MESSAGES messages
        if len(messages) > MAX_MESSAGES + 1:
            messages = [messages[0]] + messages[-MAX_MESSAGES:]

        save_messages(messages)


if __name__ == "__main__":
    main()