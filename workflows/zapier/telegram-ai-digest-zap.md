# Zapier Workflow - Telegram AI Bot Digest

> **Note on format:** Unlike n8n or Make, Zapier does not support importing a
> raw JSON file to recreate a Zap - Zaps are built in the Zapier web editor
> or shared via a "Zap template" link. The JSON below is a **structured
> reference** of exactly what to configure at each step, so you can
> reproduce the Zap in a couple of minutes.

## What this Zap does

Every morning, it fetches unread items from Gmail, sends them to the
Telegram AI Bot's `/api/v1/summarize` endpoint, and posts the summary back
to a Telegram chat via `/api/v1/chat` (with `deliver_to_telegram: true`).

## Steps to build it in Zapier

| # | App | Event | Configuration |
|---|-----|-------|----------------|
| 1 | **Schedule by Zapier** | Every Day | Time: 08:00 |
| 2 | **Gmail** | New Email Matching Search | Search: `is:unread label:inbox` |
| 3 | **Webhooks by Zapier** | POST | URL: `{{TELEGRAM_AI_BOT_URL}}/api/v1/summarize` |
| 4 | **Webhooks by Zapier** | POST | URL: `{{TELEGRAM_AI_BOT_URL}}/api/v1/chat` |

### Step 3 - Summarize the email body

- **URL:** `https://your-bot-domain.com/api/v1/summarize`
- **Payload Type:** `json`
- **Data:**

```json
{
  "text": "{{2. Body Plain}}"
}
```

- **Headers:** `Content-Type: application/json`, plus `X-API-Key: <your AUTOMATION_API_KEY>` if the server sets one

### Step 4 - Send the summary to Telegram

- **URL:** `https://your-bot-domain.com/api/v1/chat`
- **Payload Type:** `json`
- **Data:**

```json
{
  "user_id": "YOUR_TELEGRAM_CHAT_ID",
  "message": "📬 New email summary:\n{{3. Tldr}}",
  "deliver_to_telegram": true
}
```

- **Headers:** `Content-Type: application/json`, plus `X-API-Key: <your AUTOMATION_API_KEY>` if the server sets one

## Reference blueprint (for documentation/versioning purposes)

```json
{
  "zap_name": "Telegram AI Bot - Email Digest",
  "trigger": {
    "app": "Schedule by Zapier",
    "event": "Every Day",
    "time": "08:00"
  },
  "steps": [
    {
      "app": "Gmail",
      "event": "New Email Matching Search",
      "search_string": "is:unread label:inbox"
    },
    {
      "app": "Webhooks by Zapier",
      "event": "POST",
      "url": "{{TELEGRAM_AI_BOT_URL}}/api/v1/summarize",
      "headers": { "X-API-Key": "{{TELEGRAM_AI_BOT_API_KEY}}" },
      "payload_type": "json",
      "data": { "text": "{{gmail.body_plain}}" }
    },
    {
      "app": "Webhooks by Zapier",
      "event": "POST",
      "url": "{{TELEGRAM_AI_BOT_URL}}/api/v1/chat",
      "headers": { "X-API-Key": "{{TELEGRAM_AI_BOT_API_KEY}}" },
      "payload_type": "json",
      "data": {
        "user_id": "{{env.TELEGRAM_ADMIN_CHAT_ID}}",
        "message": "New email summary:\n{{webhook_2.tldr}}",
        "deliver_to_telegram": true
      }
    }
  ]
}
```

Replace `{{TELEGRAM_AI_BOT_URL}}` with your deployed API base URL (see the
main [README.md](../../README.md) for deployment options) and
`YOUR_TELEGRAM_CHAT_ID` with the numeric chat ID that should receive the
digest.
