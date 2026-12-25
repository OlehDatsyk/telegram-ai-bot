# Automation Workflows

This folder contains example workflows that integrate the Telegram AI Bot's
HTTP API (`/api/v1/chat`, `/api/v1/summarize`, `/api/v1/translate`) with
popular no-code automation platforms.

All three examples assume your bot's FastAPI server is reachable at a
public URL - set that URL as `TELEGRAM_AI_BOT_URL` in the platform's
environment/variable settings. If the server has `AUTOMATION_API_KEY` set,
also set it as `TELEGRAM_AI_BOT_API_KEY`; the workflows send it in the
`X-API-Key` header.

| Platform | File | Import method |
|----------|------|----------------|
| **n8n** | `n8n/telegram-ai-digest-workflow.json` | n8n -> *Workflows* -> *Import from File* |
| **Zapier** | `zapier/telegram-ai-digest-zap.md` | Manual - Zapier has no raw-JSON import; follow the step table in the file |
| **Make** | `make/telegram-ai-translate-scenario.json` | Make -> *Scenarios* -> *Import Blueprint* |

## n8n - Scheduled digest

Reads new rows from a Google Sheet every 6 hours, summarizes them with
`/api/v1/summarize`, then pushes the summary to a Telegram chat using
`/api/v1/chat` with `deliver_to_telegram: true`.

## Zapier - Email digest

Triggers on new Gmail messages, summarizes the body, and delivers the
summary to Telegram. See `zapier/telegram-ai-digest-zap.md` for the exact
field-by-field configuration (Zapier Zaps must be built manually or from a
shared template link - there's no JSON import).

## Make - Inbound translation

A webhook receives `{text, target_language, chat_id}` from any external
source (a form, CRM, helpdesk, etc.), translates the text via
`/api/v1/translate`, and sends the translation straight to the user on
Telegram via `/api/v1/chat`.

## Building your own workflow

Any platform that can make an HTTP POST request can integrate with this
bot. The three endpoints you'll typically use are:

```
POST /api/v1/chat        { "user_id": 123, "message": "...", "deliver_to_telegram": true }
POST /api/v1/summarize   { "text": "..." }
POST /api/v1/translate   { "text": "...", "target_language": "Spanish" }
```

See the interactive API docs at `http://localhost:8000/docs` (or your
deployed URL + `/docs`) once the server is running.
