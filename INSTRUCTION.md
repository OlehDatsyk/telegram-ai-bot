# 📘 INSTRUCTION.md - Complete Beginner's Setup Guide

This guide assumes you have **never** used Python, Visual Studio Code, Git,
FastAPI, the OpenAI API, or automation tools like n8n/Zapier/Make before.
Follow every step in order. Each step tells you exactly what to click, type,
and expect to see.

> 💡 **Tip:** Keep this file open in one window and your terminal/VS Code in
> another so you can follow along side-by-side.

---

## Table of Contents

1. [Installing Python](#1-installing-python)
2. [Installing Visual Studio Code](#2-installing-visual-studio-code)
3. [Installing Git](#3-installing-git)
4. [Installing Required VS Code Extensions](#4-installing-required-vs-code-extensions)
5. [Opening the Project](#5-opening-the-project)
6. [Creating a Virtual Environment](#6-creating-a-virtual-environment)
7. [Activating the Virtual Environment](#7-activating-the-virtual-environment)
8. [Installing Dependencies](#8-installing-dependencies)
9. [Creating the .env File](#9-creating-the-env-file)
10. [Obtaining OpenAI API Keys](#10-obtaining-openai-api-keys)
11. [Setting Up Google Cloud (Optional)](#11-setting-up-google-cloud-optional)
12. [Setting Up Your Telegram Bot](#12-setting-up-your-telegram-bot)
13. [Setting Up a Discord Bot (Optional)](#13-setting-up-a-discord-bot-optional)
14. [Configuring OAuth Credentials (Optional)](#14-configuring-oauth-credentials-optional)
15. [Running the Application](#15-running-the-application)
16. [Running the Automation Workflows](#16-running-the-automation-workflows)
17. [Importing the n8n Workflow](#17-importing-the-n8n-workflow)
18. [Importing the Zapier Workflow](#18-importing-the-zapier-workflow)
19. [Importing the Make Scenario](#19-importing-the-make-scenario)
20. [Testing Every Feature](#20-testing-every-feature)
21. [Common Errors](#21-common-errors)
22. [Troubleshooting](#22-troubleshooting)
23. [Project Architecture](#23-project-architecture)
24. [Folder Structure](#24-folder-structure)
25. [FAQ](#25-faq)
26. [Security Best Practices](#26-security-best-practices)
27. [Next Learning Steps](#27-next-learning-steps)

---

## 1. Installing Python

The bot is written in Python 3.12 or newer.

1. Go to **https://www.python.org/downloads/**
2. Click the yellow **Download Python 3.x.x** button.
3. Run the installer.
   - **Windows:** ✅ Check **"Add python.exe to PATH"** at the bottom of the first screen - this is the single most-missed step for beginners. Then click **Install Now**.
   - **macOS:** Run the downloaded `.pkg` file and follow the prompts (Next -> Next -> Install).
4. Verify the install. Open a terminal (see box below) and run:

   ```bash
   python --version
   ```

   Expected output:

   ```
   Python 3.12.x
   ```

   > On macOS, if `python --version` shows Python 2.x or "command not found", use `python3 --version` instead - macOS ships an old system Python under the name `python`.

**How to open a terminal:**

| OS | How |
|---|---|
| Windows | Press `Win`, type `Command Prompt` or `PowerShell`, press Enter |
| macOS | Press `Cmd+Space`, type `Terminal`, press Enter |

---

## 2. Installing Visual Studio Code

1. Go to **https://code.visualstudio.com/**
2. Click **Download** for your operating system.
3. Run the installer and accept the defaults (Next -> Next -> Install -> Finish).
4. Open VS Code once to confirm it launches.

`[Screenshot placeholder: VS Code welcome screen]`

---

## 3. Installing Git

Git lets you download (`clone`) and version-control this project.

1. Go to **https://git-scm.com/downloads**
2. Download the installer for your OS and run it.
3. **Windows:** accept all default options during installation (the defaults are fine for beginners).
4. Verify installation:

   ```bash
   git --version
   ```

   Expected output (version number may differ):

   ```
   git version 2.45.0
   ```

---

## 4. Installing Required VS Code Extensions

Open VS Code, click the **Extensions** icon in the left sidebar (four squares icon), and install these:

| Extension | Publisher | Purpose |
|---|---|---|
| Python | Microsoft | Python language support, debugging |
| Pylance | Microsoft | Fast autocomplete and type checking |
| Ruff | Charlie Marsh | Linting and code formatting |
| REST Client | Huachao Mao | Test HTTP API endpoints from VS Code |

> If you open this project's folder in VS Code, a popup will suggest
> installing these automatically (they're listed in `.vscode/extensions.json`)
> - just click **Install All**.

`[Screenshot placeholder: Extensions panel with search box]`

---

## 5. Opening the Project

**Option A - Clone with Git (recommended):**

```bash
git clone https://github.com/your-username/telegram-ai-bot.git
cd telegram-ai-bot
code .
```

`code .` opens the current folder in VS Code.

**Option B - Downloaded ZIP:**

1. Unzip the downloaded file anywhere (e.g. your Desktop).
2. Open VS Code -> **File -> Open Folder...** -> select the unzipped `telegram-ai-bot` folder.

You should now see the file tree on the left with folders like `app/`,
`workflows/`, and `tests/`.

---

## 6. Creating a Virtual Environment

A virtual environment ("venv") keeps this project's Python packages
separate from everything else on your computer.

Open a terminal **inside VS Code**: menu **Terminal -> New Terminal** (or `` Ctrl+` ``).

```bash
python -m venv .venv
```

Expected result: a new `.venv` folder appears in the file tree (it won't be
committed to Git - that's intentional, see `.gitignore`).

> **This step is automatic** if you use `Start App.bat` (Windows) or
> `Start App (Mac).command` (macOS) - see [Section 15](#15-running-the-application).

---

## 7. Activating the Virtual Environment

Activating tells your terminal to use the project's isolated Python.

| OS / Shell | Command |
|---|---|
| Windows (Command Prompt) | `.venv\Scripts\activate.bat` |
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| macOS / Linux (bash/zsh) | `source .venv/bin/activate` |

Expected result: your terminal prompt now starts with `(.venv)`, e.g.:

```
(.venv) C:\Users\you\telegram-ai-bot>
```

> **PowerShell execution policy error?** Run this once, then retry:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
> ```

---

## 8. Installing Dependencies

With the virtual environment activated:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Expected output (abridged):

```
Successfully installed fastapi-0.115.6 openai-1.59.7 python-telegram-bot-21.10 ...
```

For running tests too, install the dev requirements instead:

```bash
pip install -r requirements-dev.txt
```

---

## 9. Creating the .env File

All secrets and settings live in a `.env` file, which is never committed to
Git (see `.gitignore`).

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` in VS Code and fill in the blanks as you complete Sections
10-14 below. At minimum you need:

```dotenv
TELEGRAM_BOT_TOKEN=your-token-here
OPENAI_API_KEY=your-key-here
```

---

## 10. Obtaining OpenAI API Keys

1. Go to **https://platform.openai.com/signup** and create an account (or log in).
2. Add a payment method under **Settings -> Billing** - the Responses API is pay-as-you-go; a few dollars is plenty to experiment.
3. Go to **https://platform.openai.com/api-keys**.
4. Click **Create new secret key**, name it (e.g. `telegram-ai-bot`), and click **Create**.
5. **Copy the key immediately** - OpenAI only shows it once.
6. Paste it into `.env`:

   ```dotenv
   OPENAI_API_KEY=sk-...
   ```

`[Screenshot placeholder: OpenAI API keys page with "Create new secret key" button]`

> 🔒 Treat this key like a password. Never paste it into chat, commit it to
> Git, or share screenshots that contain it.

---

## 11. Setting Up Google Cloud (Optional)

Only needed if you plan to extend the **n8n workflow** to read from Google
Sheets (as in `workflows/n8n/telegram-ai-digest-workflow.json`).

1. Go to **https://console.cloud.google.com/** and create a project.
2. Enable the **Google Sheets API** (search for it in the top search bar -> **Enable**).
3. Go to **APIs & Services -> Credentials -> Create Credentials -> OAuth client ID**.
4. Application type: **Desktop app** (for local n8n) or **Web application** (for hosted n8n, with the correct redirect URI).
5. Download the client credentials JSON and follow n8n's Google Sheets node setup, which will prompt you to sign in and authorize access.

This is entirely optional - the bot itself does not require Google Cloud.

---

## 12. Setting Up Your Telegram Bot

1. Open Telegram (app or web at **https://web.telegram.org**).
2. Search for **@BotFather** (the official bot-creation bot - verified with a blue checkmark).
3. Send `/start`, then `/newbot`.
4. Choose a **display name** (e.g. `My AI Assistant`) - can contain spaces.
5. Choose a **username** - must be unique and end in `bot` (e.g. `my_ai_assistant_bot`).
6. BotFather replies with a message containing your token:

   ```
   Use this token to access the HTTP API:
   123456789:AAExampleTokenDoNotUseThisOneXXXXXXXXXX
   ```

7. Copy the token into `.env`:

   ```dotenv
   TELEGRAM_BOT_TOKEN=123456789:AAExampleTokenDoNotUseThisOneXXXXXXXXXX
   ```

8. **Find your own numeric user ID** (needed for `ADMIN_USER_IDS`): message **@userinfobot** on Telegram and it will reply with your ID, e.g. `Id: 987654321`.

   ```dotenv
   ADMIN_USER_IDS=987654321
   ```

`[Screenshot placeholder: BotFather conversation showing /newbot and the returned token]`

---

## 13. Setting Up a Discord Bot (Optional)

This project targets **Telegram** and does not include Discord integration
out of the box. If you want to extend it to Discord:

1. Go to **https://discord.com/developers/applications** -> **New Application**.
2. Under **Bot**, click **Add Bot**, then **Reset Token** to reveal your bot token.
3. Under **OAuth2 -> URL Generator**, select scope `bot`, choose permissions, and use the generated URL to invite the bot to your server.
4. You would add a `discord.py`-based module under `app/infrastructure/discord/` following the same Clean Architecture pattern used for Telegram.

---

## 14. Configuring OAuth Credentials (Optional)

Only relevant if you connect third-party OAuth-based services (e.g. Google
Sheets in Section 11, or a Gmail trigger in Zapier/Make):

1. Each platform (Google, Zapier, Make) has its own OAuth consent screen - follow the on-screen prompts when adding the relevant node/action.
2. Store any client secrets in that platform's own credential manager - **never** paste OAuth secrets into this project's `.env` file, since this bot does not use OAuth itself.

---

## 15. Running the Application

You have three ways to start the bot. **Start with Option A.**

### Option A - One-click launcher (easiest)

| OS | File | How to run |
|---|---|---|
| Windows | `Start App.bat` | Double-click it in File Explorer |
| macOS | `Start App (Mac).command` | Double-click it in Finder (first time: right-click -> Open, to bypass Gatekeeper) |

The script automatically creates the virtual environment, installs
dependencies, checks your `.env` file, and starts the bot in polling mode.

### Option B - Manual, via terminal

```bash
source .venv/bin/activate # Windows: .venv\Scripts\activate
python run_polling.py
```

Expected output:

```
2026-07-18 10:00:00 | INFO | run_polling | Starting bot in POLLING mode. Press Ctrl+C to stop.
```

Now message your bot on Telegram - search for the username you created in
Section 12 and send `/start`.

### Option C - FastAPI server (webhook mode / automation API)

```bash
uvicorn app.main:app --reload --port 8000
```

Open **http://localhost:8000/docs** in your browser to see the interactive
API documentation (Swagger UI) for `/api/v1/chat`, `/summarize`, `/translate`.

> In webhook mode, Telegram needs a **public HTTPS URL** to reach your
> server. For local testing, use a tunnel tool like **ngrok**
> (`ngrok http 8000`), then set `TELEGRAM_WEBHOOK_URL` in `.env` to the
> `https://...ngrok-free.app` URL it gives you, and set `USE_WEBHOOK=true`.

---

## 16. Running the Automation Workflows

The example workflows in `workflows/` call your bot's HTTP API, so the
FastAPI server (Option C above) must be running and reachable from the
automation platform:

- **Running locally** -> expose it with `ngrok http 8000` and use the ngrok URL.
- **Deployed** (Render, Railway, Fly.io, etc.) -> use your deployed URL directly.

Set that URL as `TELEGRAM_AI_BOT_URL` inside the automation platform (as an
environment variable in n8n, or pasted directly into the URL field in
Zapier/Make).

---

## 17. Importing the n8n Workflow

1. Install/open n8n (self-hosted: `npx n8n`, or use n8n.cloud).
2. In the n8n editor, click the **... menu -> Import from File**.
3. Select `workflows/n8n/telegram-ai-digest-workflow.json` from this repo.
4. The workflow appears with 4 nodes: **Every 6 Hours -> Read New Notes -> Summarize via Telegram AI Bot -> Send Digest to Telegram**.
5. Set the `TELEGRAM_AI_BOT_URL` and `TELEGRAM_ADMIN_CHAT_ID` environment variables in n8n's **Settings -> Variables** (or edit the HTTP Request nodes directly).
6. Configure the Google Sheets node with your own sheet credentials (see Section 11).
7. Click **Save**, then **Activate** the workflow.

---

## 18. Importing the Zapier Workflow

Zapier does not support importing a raw JSON file. Open
`workflows/zapier/telegram-ai-digest-zap.md` in this repo and follow the
step-by-step table - it tells you exactly which Zapier app, event, and
field values to enter for each of the 4 steps (Schedule -> Gmail ->
Webhooks -> Webhooks).

---

## 19. Importing the Make Scenario

1. Log into **https://www.make.com/** and open **Scenarios**.
2. Click **Create a new scenario**, then the **... menu -> Import Blueprint**.
3. Select `workflows/make/telegram-ai-translate-scenario.json` from this repo.
4. Make will render 3 modules: **Webhook -> Translate (HTTP) -> Send to Telegram (HTTP)**.
5. Click the Webhook module to get its unique URL - this is what you'll POST `{text, target_language, chat_id}` to.
6. Edit the two HTTP modules to replace `{{env.TELEGRAM_AI_BOT_URL}}` with your actual server URL (Make's community plan doesn't support environment variables - Business/Enterprise plans do, via **Custom Variables**).
7. Click **Save**, then toggle the scenario **ON**.

---

## 20. Testing Every Feature

With the bot running (Section 15, Option A or B), test each command in
your Telegram chat with the bot:

| Test | Command | Expected result |
|---|---|---|
| Welcome | `/start` | Welcome message with command list |
| Chat | `/chat What is the capital of France?` | AI reply, streamed live |
| Plain message | (just type) `Tell me a fun fact` | Same as `/chat`, no command needed |
| Summarize | `/summarize <paste a long paragraph>` | Bolded topic, TL;DR, bullet points |
| Translate | `/translate Spanish Good morning, how are you?` | Spanish translation |
| Settings view | `/settings` | Shows current language/style/streaming |
| Settings change | `/settings style detailed` | Confirms style updated |
| History | `/history` | Shows your last messages |
| Clear | `/clear` | Confirms history cleared, then `/history` shows empty |
| Plan | `/plan Launch a small online store` | Numbered action plan |
| Admin stats | `/stats` (only works if your ID is in `ADMIN_USER_IDS`) | Bot status info |

For the HTTP API (Section 15, Option C), open **http://localhost:8000/docs**
and use the **Try it out** button on each endpoint, or use the REST Client
extension with a `.http` file like:

```http
POST http://localhost:8000/api/v1/chat
Content-Type: application/json

{
  "user_id": 123456789,
  "message": "Hello from REST Client!"
}
```

Run the automated test suite:

```bash
pip install -r requirements-dev.txt
pytest -v
```

Expected: `13 passed` (or however many tests currently exist).

---

## 21. Common Errors

| Error message | Cause | Fix |
|---|---|---|
| `'python' is not recognized...` | Python not on PATH | Reinstall Python, check "Add to PATH" (Section 1) |
| `ModuleNotFoundError: No module named 'fastapi'` | Dependencies not installed, or venv not activated | Run Section 7 then Section 8 |
| `TELEGRAM_BOT_TOKEN is not set` | Empty `.env` | Complete Section 12 |
| `401 Unauthorized` from OpenAI | Invalid/missing API key or no billing set up | Recheck Section 10 |
| Bot doesn't reply on Telegram | Bot not running, or wrong token | Confirm terminal shows "Starting bot in POLLING mode" |
| `Address already in use` (port 8000) | Another process is using the port | `uvicorn app.main:app --port 8001`, or stop the other process |
| PowerShell: `cannot be loaded because running scripts is disabled` | Execution policy | See the tip at the end of Section 7 |
| Webhook returns `401 Invalid secret token` | `TELEGRAM_WEBHOOK_SECRET` mismatch | Ensure the value in `.env` matches what Telegram is configured with |

---

## 22. Troubleshooting

1. **Check the logs first:** `logs/app.log` contains detailed error traces for every request.
2. **Confirm your `.env` is loaded:** print `Settings` at startup - the app logs `Starting up telegram-ai-bot (env=...)` if configuration loaded successfully.
3. **Isolate the problem:**
   - Bot not responding at all -> check `run_polling.py` terminal output for a fatal error.
   - Bot responds but AI replies fail -> check `OPENAI_API_KEY` and your OpenAI account billing status.
   - `/summarize` or `/translate` return odd JSON errors -> the model occasionally returns malformed output; try again, or lower `OPENAI_TEMPERATURE` in `.env`.
4. **Reset the database:** delete `data/bot.db` (it will be recreated automatically) if conversation history looks corrupted.
5. **Reset the virtual environment:** delete the `.venv` folder and redo Sections 6-8 if package installation seems broken.
6. **Still stuck?** Re-read the exact error message - Python errors name the file and line number where the problem occurred, which is usually the fastest way to pinpoint the cause.

---

## 23. Project Architecture

This project uses **Clean Architecture**: business logic (`app/services/`)
depends only on abstract interfaces (`app/domain/interfaces.py`), never on
concrete frameworks. Concrete implementations (SQLite, OpenAI,
python-telegram-bot) live in `app/infrastructure/` and are wired together
in `app/container.py`.

```
Telegram / HTTP API
        │
        ▼
 handlers / routes   (app/infrastructure/telegram, app/api)
        │  calls
        ▼
   services           (app/services)  ──depends on──▶  interfaces (app/domain)
        │  implemented by
        ▼
 infrastructure        (app/infrastructure: SQLite, OpenAI)
```

This means you can replace SQLite with PostgreSQL, or OpenAI with another
provider, by writing one new infrastructure class - no service code
changes, and existing tests (which use in-memory fakes) keep passing. See
`README.md` for a deeper walkthrough and the webhook-vs-polling comparison.

---

## 24. Folder Structure

```
telegram-ai-bot/
├── app/
│   ├── core/ # config, logging, exceptions
│   ├── domain/ # entities, interfaces
│   ├── services/ # business logic (chat, summarize, translate, settings, history, planning)
│   ├── infrastructure/
│   │   ├── database/ # SQLite repositories
│   │   ├── openai/ # OpenAI Responses API client
│   │   └── telegram/ # bot handlers + builder
│   ├── api/
│   │   └── routes/ # health, automation, webhook
│   ├── container.py # dependency injection wiring
│   └── main.py # FastAPI app
├── workflows/ # n8n / Zapier / Make examples
├── tests/ # pytest suite with in-memory fakes
├── data/ # SQLite database file (gitignored)
├── logs/ # rotating log files (gitignored)
├── .vscode/ # editor settings, extensions, debug configs
├── run_polling.py # simplest way to run locally
├── requirements.txt
├── requirements-dev.txt
├── .env.example
├── Start App.bat
├── Start App (Mac).command
├── README.md
└── INSTRUCTION.md # this file
```

---

## 25. FAQ

**Q: Do I need to pay for anything?**
A: OpenAI API usage is pay-as-you-go (typically a few cents per conversation
with `gpt-4.1-mini`). Telegram bots are free. n8n/Zapier/Make all have free
tiers sufficient for testing.

**Q: Can I run this without a public server?**
A: Yes - use polling mode (`python run_polling.py`); no public URL needed.

**Q: Where is conversation history stored?**
A: In a local SQLite file at `data/bot.db`, created automatically on first run.

**Q: Can multiple people use the same bot?**
A: Yes - each Telegram user's conversation and settings are stored separately, keyed by their numeric Telegram user ID.

**Q: How do I change the AI model?**
A: Edit `OPENAI_MODEL` in `.env` (e.g. to `gpt-4.1` for higher quality, or a smaller model for lower cost).

**Q: Can I deploy this for free?**
A: Platforms like Render and Fly.io have free/low-cost tiers suitable for a personal bot. See the "Deployment Notes" section of `README.md`.

**Q: My bot username ends in "bot" - is that required?**
A: Yes, Telegram requires all bot usernames to end in `bot` or `Bot`.

---

## 26. Security Best Practices

- **Never commit `.env`** - it's already in `.gitignore`; double check before pushing to GitHub.
- **Rotate keys if leaked.** If you accidentally expose `OPENAI_API_KEY` or `TELEGRAM_BOT_TOKEN`, regenerate them immediately (OpenAI dashboard / @BotFather `/revoke`).
- **Use `TELEGRAM_WEBHOOK_SECRET`** in production webhook mode so random internet traffic can't inject fake Telegram updates.
- **Restrict admin commands** - only add trusted Telegram user IDs to `ADMIN_USER_IDS`.
- **Limit CORS in production** - `app/main.py` only allows all origins when `APP_ENV=development`.
- **Keep dependencies updated** - periodically run `pip list --outdated` and review `requirements.txt`.
- **Don't log secrets** - the logging setup in `app/core/logging.py` never logs request bodies or API keys; keep it that way if you extend logging.

---

## 27. Next Learning Steps

1. **Python basics:** [Python's official tutorial](https://docs.python.org/3/tutorial/) if any syntax felt unfamiliar.
2. **FastAPI:** [fastapi.tiangolo.com](https://fastapi.tiangolo.com/) - the official tutorial covers everything used in `app/api/`.
3. **python-telegram-bot:** [docs.python-telegram-bot.org](https://docs.python-telegram-bot.org/) for more handler types (buttons, images, polls).
4. **OpenAI Responses API:** [platform.openai.com/docs](https://platform.openai.com/docs) for advanced features like function calling and file/image inputs.
5. **Clean Architecture:** Robert C. Martin's *Clean Architecture* book, or search "Clean Architecture Python" for more examples like this project's `app/domain` / `app/services` / `app/infrastructure` split.
6. **Try extending the bot:** add a new command in `app/infrastructure/telegram/handlers.py`, register it in `bot.py`, and add a new service in `app/services/` - this is the same pattern used by every existing feature.

Happy building! 🎉
