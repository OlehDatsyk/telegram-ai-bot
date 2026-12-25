# 🤖 Telegram AI Bot

A production-ready, AI-powered Telegram bot built with **FastAPI**,
**python-telegram-bot**, and the **OpenAI Responses API** - designed as a
reference implementation of Clean Architecture in a real, runnable Python
project, complete with example automation workflows for **n8n**, **Zapier**,
and **Make**.

> 🆕 **New to Python, VS Code, or APIs?** Skip straight to
> [`INSTRUCTION.md`](INSTRUCTION.md) - a complete, zero-assumptions,
> step-by-step setup guide.

---

## ✨ Features

- **AI Chat** - natural conversation powered by the OpenAI Responses API
- **Conversation Memory** - per-user history stored in SQLite, replayed as context
- **Streaming Replies** - messages are edited live as tokens arrive
- **Prompt Templates** - centralized, tunable prompts (`app/services/prompt_templates.py`)
- **Structured Output** - `/summarize` returns a schema-constrained JSON object
- **Planning** - `/plan` breaks a goal into a numbered action plan
- **Markdown Formatting** - Telegram-flavoured Markdown in every AI reply
- **User Settings** - per-user language, reply style, and streaming toggle
- **Admin Commands** - `/stats`, `/broadcast`, gated by `ADMIN_USER_IDS`
- **Conversation History** - `/history` and `/clear`
- **Structured Logging** - console + rotating file logs
- **Automation-ready HTTP API** - `/api/v1/chat`, `/summarize`, `/translate`, `/history`
- **Example workflows** for n8n, Zapier, and Make

---

## 🏗️ Architecture

The project follows **Clean Architecture**: dependencies always point
*inward*, toward framework-agnostic business logic.

```
telegram-ai-bot/
├── app/
│   ├── domain/ # Entities + abstract interfaces (the core - no framework imports)
│   │   ├── entities.py # Conversation, ChatMessage, UserSettings, ...
│   │   └── interfaces.py # AIClient, ConversationRepository, UserSettingsRepository
│   │
│   ├── services/ # Application/business logic - depends only on domain interfaces
│   │   ├── chat_service.py
│   │   ├── summarize_service.py
│   │   ├── translate_service.py
│   │   ├── settings_service.py
│   │   ├── history_service.py
│   │   ├── planning_service.py
│   │   └── prompt_templates.py
│   │
│   ├── infrastructure/ # Concrete implementations (the "outer" layer)
│   │   ├── database/ # SQLite repositories (aiosqlite)
│   │   ├── openai/ # OpenAI Responses API client
│   │   └── telegram/ # Bot handlers + Application builder
│   │
│   ├── api/ # FastAPI routes and Pydantic schemas
│   │   └── routes/ # health.py, automation.py, webhook.py
│   │
│   ├── core/ # Cross-cutting concerns
│   │   ├── config.py # Settings (pydantic-settings)
│   │   ├── logging.py # Logging setup
│   │   └── exceptions.py # Custom exception types
│   │
│   ├── container.py # Composition root - wires infrastructure into services
│   └── main.py # FastAPI app + lifespan (webhook mode entrypoint)
│
├── run_polling.py # Standalone long-polling entrypoint (simplest for local dev)
├── workflows/ # n8n / Zapier / Make example workflows
├── tests/ # Unit tests using in-memory fakes (no network calls)
├── .vscode/ # VS Code workspace settings, launch configs
├── requirements.txt
├── .env.example
├── Start App.bat # Windows one-click launcher
└── Start App (Mac).command # macOS one-click launcher
```

**Why this matters:** `ChatService`, `SummarizeService`, etc. depend only on
the abstract `AIClient` / `ConversationRepository` interfaces defined in
`app/domain/interfaces.py`. Swapping SQLite for Postgres, or OpenAI for
another provider, means writing a new class in `app/infrastructure/` - the
services and tests never change. See `tests/conftest.py` for fake
implementations used in the test suite.

---

## 🔀 Webhook vs. Polling

The bot can receive Telegram updates in two ways:

| | **Polling** (`run_polling.py`) | **Webhook** (`app/main.py`, `USE_WEBHOOK=true`) |
|---|---|---|
| How it works | The bot repeatedly asks Telegram "any new messages?" | Telegram pushes updates directly to your HTTPS endpoint |
| Public URL required? | ❌ No | ✅ Yes (HTTPS, valid certificate) |
| Best for | Local development, learning, simple deployments | Production, high message volume, low latency |
| Setup complexity | Trivial - just run the script | Requires a reverse proxy / hosting platform with TLS |
| Command | `python run_polling.py` | `uvicorn app.main:app --host 0.0.0.0 --port 8000` |

For local development and learning, **use polling** - it's what
`INSTRUCTION.md` and the startup scripts default to. For production,
switch to webhook mode by setting `USE_WEBHOOK=true` and
`TELEGRAM_WEBHOOK_URL` in `.env`, then run the FastAPI server; the app
registers the webhook with Telegram automatically on startup and removes
it cleanly on shutdown.

---

## 🧠 OpenAI Integration

This project uses the **Responses API** (`client.responses.create` /
`client.responses.stream`) - OpenAI's current recommended interface for new
integrations, implemented in `app/infrastructure/openai/client.py`:

- **`generate_reply()`** - one-shot completion, used by non-streaming chat
- **`stream_reply()`** - async generator of text deltas, used for live-edited Telegram replies
- **`generate_structured()`** - constrains output to a JSON Schema (`text.format.type = "json_schema"`), used by `/summarize`

All prompts live in `app/services/prompt_templates.py` so they can be
reviewed and tuned independently of business logic. The system prompt is
dynamically composed from the user's saved `response_style` and `language`
settings (see `build_system_prompt`).

Model, temperature, and max token count are all configurable via
environment variables (`OPENAI_MODEL`, `OPENAI_TEMPERATURE`,
`OPENAI_MAX_OUTPUT_TOKENS`) - no code changes needed to try a different
model.

---

## 🤖 Bot Commands

| Command | Description |
|---|---|
| `/start` | Welcome message and command overview |
| `/help` | Same as `/start` |
| `/chat <message>` | Chat with the AI (plain messages work too, no command needed) |
| `/summarize <text>` | Structured summary: TL;DR + key points |
| `/translate <language> <text>` | Translate text into any language |
| `/settings` | View or change language / reply style / streaming |
| `/history` | Show your last 10 messages |
| `/clear` | Delete your conversation history |
| `/plan <goal>` | Get a numbered, actionable plan for a goal |
| `/stats` | *(admin only)* Runtime status |
| `/broadcast <message>` | *(admin only)* Send an announcement |

---

## 🔌 Automation Workflows

The FastAPI server exposes an automation-friendly HTTP API so tools like
**n8n**, **Zapier**, and **Make** can trigger AI actions or push Telegram
messages without touching the bot's internals:

```
POST /api/v1/chat        { "user_id": 123, "message": "...", "deliver_to_telegram": true }
POST /api/v1/summarize   { "text": "..." }
POST /api/v1/translate   { "text": "...", "target_language": "Spanish" }
GET  /api/v1/history/{user_id}
GET  /health
```

These endpoints spend OpenAI credits, return any user's history and can
message any Telegram user through the bot. Set `AUTOMATION_API_KEY` and
send it as an `X-API-Key` header from your automations; when it is set,
requests without the right key get `401`. (`/health` stays open.)

Ready-to-import example workflows live in [`workflows/`](workflows/):

- **`workflows/n8n/telegram-ai-digest-workflow.json`** - scheduled Google Sheets -> summarize -> Telegram digest
- **`workflows/zapier/telegram-ai-digest-zap.md`** - Gmail -> summarize -> Telegram digest (step-by-step, since Zapier has no JSON import)
- **`workflows/make/telegram-ai-translate-scenario.json`** - webhook -> translate -> Telegram delivery

See [`workflows/README.md`](workflows/README.md) for import instructions.

---

## 🚀 Quick Start

```bash
git clone https://github.com/your-username/telegram-ai-bot.git
cd telegram-ai-bot
python -m venv .venv
source .venv/bin/activate # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env # then fill in TELEGRAM_BOT_TOKEN and OPENAI_API_KEY
python run_polling.py
```

Prefer a guided, beginner-friendly walkthrough (including how to get your
Telegram and OpenAI credentials)? See **[`INSTRUCTION.md`](INSTRUCTION.md)**.

Windows and macOS users can also just double-click **`Start App.bat`** or
**`Start App (Mac).command`** after the first-time `.env` setup.

---

## 🧪 Running Tests

```bash
pip install -r requirements-dev.txt
pytest
ruff check .
```

Tests use in-memory fake implementations of `AIClient`,
`ConversationRepository`, and `UserSettingsRepository` (see
`tests/conftest.py`) - no network calls, no API keys required.
GitHub Actions runs `ruff check .` and the tests on every push to `main`
and every pull request.

---

## 📦 Deployment Notes

- Set `USE_WEBHOOK=true` and `TELEGRAM_WEBHOOK_URL` in `.env`.
- Run with `uvicorn app.main:app --host 0.0.0.0 --port $PORT` behind an
  HTTPS-terminating reverse proxy or PaaS (Render, Railway, Fly.io, etc.).
- Set `TELEGRAM_WEBHOOK_SECRET` to a random string; the webhook route
  validates the `X-Telegram-Bot-Api-Secret-Token` header against it.
- Set `AUTOMATION_API_KEY` to a random string so only your automations can
  call `/api/v1/*` (they send it as `X-API-Key`).
- SQLite is fine for small-to-medium deployments. For heavier workloads,
  implement `ConversationRepository`/`UserSettingsRepository` against
  Postgres and swap them in via `app/container.py` - no service code
  changes required.

---

## 📄 License

MIT - see [`LICENSE`](LICENSE).
