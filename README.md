# ReplyGen Bot 🤖  
AI-Powered Reply Suggestion Telegram Bot

ReplyGen Bot is a Telegram bot that helps you draft replies to messages quickly.

You paste or describe the message you received (plus optional context), and the bot generates **2–3 reply suggestions** in a chosen tone:

- **polite**
- **casual**
- **assertive**

You copy, tweak, and send them in Telegram, WhatsApp, email, LinkedIn, whatever.

---

## 🔍 Why this exists

Typing thoughtful replies all day is slow and mentally expensive:

- Recruiters, hiring managers, professors, clients, friends
- You want to sound **clear, polite, and intentional** without overthinking every sentence

This bot:

- Reduces “what do I even write?” friction
- Keeps tone consistent across conversations
- Works directly inside Telegram, which you already use

No complicated UI. Just chat with the bot.

---

## ✨ Features

- **Telegram-native UI**
  - Interact with the bot like any other contact
- **AI-generated reply suggestions**
  - 2–3 short options per incoming message
- **Tone control per chat**
  - `/tone polite` – professional, respectful  
  - `/tone casual` – friendly, relaxed  
  - `/tone assertive` – direct, confident (non-rude)
- **Stateless & simple**
  - No database
  - No user accounts
- **Minimal dependencies**
  - Raw Telegram HTTP API via `requests`
  - OpenAI Chat Completions API via `openai`
  - Config via `.env`

---

## 🧱 Tech Stack

- **Language:** Python 3.10+
- **Telegram API:** HTTP `getUpdates` + `sendMessage` (long polling)
- **LLM:** OpenAI `chat.completions` (e.g. `gpt-4.1-mini`)
- **Config:** `python-dotenv` with `.env`

No `python-telegram-bot`, no framework magic, no background services. You can understand the entire bot by reading one file: `bot.py`.

---

## 📁 Project Structure

```text
replygen-telegram-bot/
├── bot.py            # Main bot: Telegram polling + OpenAI integration
├── requirements.txt  # Python dependencies
├── .env              # environment variables 
└── README.md         # This file
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/replygen-telegram-bot.git
cd replygen-telegram-bot
```

Replace `<your-username>` with your actual GitHub username.

---

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```bash
python -m venv .venv
.\.venv\Scripts\Activate
```

**macOS / Linux:**

```bash
python -m venv .venv
source .venv/bin/activate
```

---

### 3. Install dependencies

`requirements.txt` is intentionally minimal:

```text
requests
python-dotenv
openai
```

Install:

```bash
pip install -r requirements.txt
```

---

### 4. Create a Telegram Bot (BotFather)

1. Open Telegram.
2. Search for **@BotFather**.
3. Send `/start`.
4. Send `/newbot`.
5. Follow prompts:
   - Choose a name: e.g. `ReplyGen Bot`
   - Choose a username: must end with `bot`, e.g. `replygen_sahil_bot`
6. BotFather will give you a **bot token**, like:

   ```text
   123456789:ABCDEF_your_token_here
   ```

This is your `TELEGRAM_BOT_TOKEN`.

---

### 5. Configure environment variables

There is a `.env.example` file in the repo. Copy it:

```bash
cp .env.example .env
```

Edit `.env` and fill in your real keys:

```text
TELEGRAM_BOT_TOKEN=123456789:ABCDEF_your_bot_token_here
OPENAI_API_KEY=sk-xxxxxx_your_real_openai_key_here
```

- Keep `.env` **out of git** – it should already be ignored by `.gitignore`.
- The bot will crash on startup if either variable is missing (by design).

---

## ▶️ Running the Bot

From the project root, with your virtualenv active:

```bash
python bot.py
```

You should see:

```text
ReplyGen Bot is running with long polling...
```

Now:

1. Open Telegram.
2. Search for your bot by its `@username`.
3. Press **Start** or send `/start`.

The bot should respond with a welcome message.

---

## 💬 Usage

### Commands

- `/start`  
  Intro message + quick explanation.

- `/help`  
  More detailed instructions.

- `/tone`  
  Show the current tone for your chat  
  (default: `polite`).

- `/tone polite`  
  Set tone to polite, respectful, professional.

- `/tone casual`  
  Set tone to relaxed, friendly.

- `/tone assertive`  
  Set tone to clear and confident without being rude.

Tone is stored **per chat** in memory (no DB).

---

### Generating reply suggestions

After `/start`:

1. Set tone (optional):

   ```text
   /tone casual
   ```

2. Paste or describe the message you received. Examples:

   ```text
   Recruiter: "Can you share your availability for early next week for a short intro call?"
   ```

   or

   ```text
   Client said: "This timeline feels too aggressive. Can we push it by two weeks?"
   I want to push back but stay professional.
   ```

3. The bot replies with something like:

   ```text
   1) Thanks for reaching out! I’d be happy to connect early next week. I’m available on Tuesday and Thursday between 2–5 PM EST—let me know what works best for you.

   2) Appreciate you getting in touch. Next week I’m flexible most afternoons; if you share a couple time slots, I can confirm quickly.

   3) Thanks for the message! I’d love to discuss the role. My schedule is open next week in the afternoons—happy to adjust around your availability.
   ```

You copy, tweak details (name, time, etc.), and send.

---

## 🧠 How it works (high level)

### 1. Long polling

`bot.py` runs a simple loop:

- Calls `getUpdates` on the Telegram Bot API with an `offset`.
- For each update:
  - Extracts `chat_id` + `text`.
  - Routes commands (`/start`, `/help`, `/tone`) vs. normal messages.
  - For normal messages, calls OpenAI to generate replies.

It then advances the `offset` so old messages aren’t processed twice.

### 2. Tone handling

- In-memory dict:

  ```python
  user_tones: Dict[int, Tone] = {}
  ```

- Keyed by `chat_id`.
- Defaults to `"polite"` if user never set anything.
- `/tone` command updates this.

### 3. OpenAI integration

For every non-command text:

1. Bot builds a prompt with:
   - User message
   - Current tone + description
   - Instructions: “return 2–3 options, numbered 1), 2), 3)”
2. Calls:

   ```python
   client.chat.completions.create(
       model="gpt-4o-mini",
       messages=[...],
       temperature=0.4,
   )
   ```

3. Sends the model’s response back as a Telegram message.

No advanced parsing needed, because the format is plain text.

---

## ⚠️ Limitations / Security

This is a **personal productivity bot**, not a production SaaS:

- No database:
  - Tone and state are in memory; restarting the bot resets tones.
- No authentication:
  - Anyone who knows the bot username can DM it.
- API keys:
  - `OPENAI_API_KEY` and `TELEGRAM_BOT_TOKEN` live in `.env`.
  - Do **not** commit `.env` or share logs containing these.
- Message privacy:
  - Whatever you send to the bot goes to OpenAI’s API as part of the prompt.
  - Don’t pipe strictly confidential content through this without understanding that.

If you’re paranoid about secrets, run it locally and don’t expose the bot publicly.

---

## 🚀 Deployment ideas

If you want this running 24/7:

- Cheap VPS (Hetzner, DigitalOcean, etc.):
  - `tmux` / `screen` + `python bot.py`
- Docker + any container host
- Systemd service on a small Linux box

For serious production use, you should:

- Move from long polling to webhooks.
- Add some form of auth / access control.
- Add logging and rate limiting.

---

## 📄 License

```text
MIT License

Copyright (c) 2025 <Your Name>

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights  
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell  
copies of the Software, and to permit persons to whom the Software is  
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in  
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR  
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,  
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE  
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER  
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,  
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN  
THE SOFTWARE.
```

