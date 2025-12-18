import os
import time
from typing import Dict, Literal

import requests
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not TELEGRAM_BOT_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN is not set in .env")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is not set in .env")

client = OpenAI(api_key=OPENAI_API_KEY)

BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

Tone = Literal["polite", "casual", "assertive"]

# In-memory tone per chat
user_tones: Dict[int, Tone] = {}


def build_prompt(message: str, tone: Tone = "polite") -> str:
    tone_desc = {
        "polite": "polite, respectful, and professional but not overly formal",
        "casual": "friendly, relaxed, and natural, like chatting with a colleague",
        "assertive": "clear, confident, and direct without being rude",
    }

    return f"""
You help people reply to text messages and emails.

User will provide an incoming message and sometimes extra context.
Your job:
- Generate 2–3 short reply options.
- Adapt to the specified tone: {tone} → {tone_desc[tone]}.
- Keep replies realistic and concise (1–3 sentences).
- Do not invent fake details, meetings, or promises.

Format your response as:
1) ...
2) ...
3) ...

Incoming message + context:

\"\"\"{message.strip()}\"\"\"
""".strip()


def send_message(chat_id: int, text: str, parse_mode: str | None = None) -> None:
    data = {"chat_id": chat_id, "text": text}
    if parse_mode:
        data["parse_mode"] = parse_mode
    try:
        requests.post(f"{BASE_URL}/sendMessage", data=data, timeout=10)
    except Exception as e:
        print(f"Error sending message: {e}")


def handle_start(chat_id: int) -> None:
    text = (
        "👋 Hey! I'm ReplyGen Bot.\n\n"
        "Send me a message you'd like to reply to, plus any context, and I'll generate "
        "2–3 reply suggestions.\n\n"
        "You can set the tone with:\n"
        "`/tone polite`, `/tone casual`, or `/tone assertive`\n\n"
        "Use /help for more details."
    )
    send_message(chat_id, text, parse_mode="Markdown")


def handle_help(chat_id: int) -> None:
    text = (
        "ℹ️ How to use ReplyGen Bot:\n\n"
        "1. Optionally set a tone:\n"
        "   `/tone polite`, `/tone casual`, or `/tone assertive`\n\n"
        "2. Paste the message you want to reply to (and any context).\n\n"
        "3. I'll send back 2–3 reply suggestions you can tweak and send."
    )
    send_message(chat_id, text, parse_mode="Markdown")


def handle_tone(chat_id: int, args: str | None) -> None:
    if not args:
        current = user_tones.get(chat_id, "polite")
        text = (
            f"Current tone: *{current}*\n\n"
            "Use `/tone polite`, `/tone casual`, or `/tone assertive` to change it."
        )
        send_message(chat_id, text, parse_mode="Markdown")
        return

    arg = args.strip().lower()
    if arg not in ("polite", "casual", "assertive"):
        send_message(
            chat_id,
            "Invalid tone. Use one of: polite, casual, assertive.\nExample: `/tone casual`",
            parse_mode="Markdown",
        )
        return

    user_tones[chat_id] = arg  # type: ignore[assignment]
    send_message(chat_id, f"✅ Tone updated to *{arg}*.", parse_mode="Markdown")


def generate_replies(chat_id: int, text: str) -> None:
    tone: Tone = user_tones.get(chat_id, "polite")  # default polite
    send_message(
        chat_id,
        f"✏️ Generating *{tone}* reply suggestions...",
        parse_mode="Markdown",
    )

    prompt = build_prompt(text, tone=tone)

    try:
        resp = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": "You write message replies."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )
        content = resp.choices[0].message.content
        if not content:
            raise RuntimeError("Empty response from model.")
        send_message(chat_id, content.strip())
    except Exception as e:
        print(f"Error generating replies: {e}")
        send_message(
            chat_id,
            "⚠️ Something went wrong while generating replies. Try again later.",
        )


def get_updates(offset: int | None = None) -> list[dict]:
    params: dict = {"timeout": 30, "allowed_updates": ["message"]}
    if offset is not None:
        params["offset"] = offset
    try:
        r = requests.get(f"{BASE_URL}/getUpdates", params=params, timeout=35)
        data = r.json()
        return data.get("result", [])
    except Exception as e:
        print(f"Error getting updates: {e}")
        return []


def process_update(update: dict) -> int | None:
    update_id = update.get("update_id")
    message = update.get("message")
    if not message:
        return update_id

    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    if chat_id is None:
        return update_id

    text = message.get("text") or ""
    text = text.strip()
    if not text:
        return update_id

    # Commands
    if text.startswith("/start"):
        handle_start(chat_id)
    elif text.startswith("/help"):
        handle_help(chat_id)
    elif text.startswith("/tone"):
        parts = text.split(maxsplit=1)
        args = parts[1] if len(parts) > 1 else None
        handle_tone(chat_id, args)
    else:
        # Any other text -> generate replies
        generate_replies(chat_id, text)

    return update_id


def main() -> None:
    print("ReplyGen Bot is running with long polling...")
    offset: int | None = None

    while True:
        updates = get_updates(offset)
        for upd in updates:
            last_id = process_update(upd)
            if last_id is not None:
                offset = last_id + 1

        # Be nice to Telegram's servers
        time.sleep(1)


if __name__ == "__main__":
    main()
