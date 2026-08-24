"""Telegram command and message handlers.

Each handler is intentionally thin: it parses the Telegram update, calls
into an application service, and formats the reply. All real logic lives
in ``app.services``.
"""

from __future__ import annotations

from telegram import Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import ContextTypes

from app.container import get_container
from app.core.config import get_settings
from app.core.exceptions import AIServiceError, AppError
from app.core.logging import get_logger
from app.domain.entities import ResponseStyle

logger = get_logger(__name__)

WELCOME_MESSAGE = (
    "👋 *Welcome to Telegram AI Bot!*\n\n"
    "I'm an AI assistant powered by OpenAI. Here's what I can do:\n\n"
    "💬 /chat _<message>_ - chat with the AI (also works with plain messages)\n"
    "📝 /summarize _<text>_ - summarize long text\n"
    "🌐 /translate _<lang>_ _<text>_ - translate text\n"
    "⚙️ /settings - view or change your preferences\n"
    "🕘 /history - view your recent conversation\n"
    "🧹 /clear - clear your conversation history\n"
    "❓ /help - show this message again"
)

HELP_MESSAGE = WELCOME_MESSAGE


def _is_admin(user_id: int) -> bool:
    return user_id in get_settings().admin_ids


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(WELCOME_MESSAGE, parse_mode=ParseMode.MARKDOWN)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(HELP_MESSAGE, parse_mode=ParseMode.MARKDOWN)


async def _run_chat_turn(update: Update, context: ContextTypes.DEFAULT_TYPE, text: str) -> None:
    user_id = update.effective_user.id
    container = get_container()
    settings = await container.settings_service.get_settings(user_id)

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)

    try:
        if settings.streaming_enabled:
            sent = await update.message.reply_text("...")
            buffer = ""
            last_edit_len = 0
            async for chunk in container.chat_service.stream_reply(user_id, text):
                buffer += chunk
                if len(buffer) - last_edit_len >= 40:
                    last_edit_len = len(buffer)
                    try:
                        await sent.edit_text(buffer)
                    except Exception:  # noqa: BLE001 - Telegram "message not modified" etc.
                        pass
            await sent.edit_text(buffer or "(empty response)", parse_mode=ParseMode.MARKDOWN)
        else:
            reply = await container.chat_service.get_reply(user_id, text)
            await update.message.reply_text(reply, parse_mode=ParseMode.MARKDOWN)
    except AIServiceError as exc:
        logger.error("AI error for user_id=%s: %s", user_id, exc)
        await update.message.reply_text(
            "⚠️ Sorry, I couldn't reach the AI service right now. Please try again shortly."
        )


async def chat_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = " ".join(context.args) if context.args else ""
    if not text:
        await update.message.reply_text("Usage: /chat <your message>")
        return
    await _run_chat_turn(update, context, text)


async def plain_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle any non-command text message as a chat turn."""
    if not update.message or not update.message.text:
        return
    await _run_chat_turn(update, context, update.message.text)


async def summarize_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = " ".join(context.args) if context.args else ""
    if not text:
        await update.message.reply_text(
            "Usage: /summarize <text to summarize>\n"
            "Tip: you can also reply to a long message with /summarize."
        )
        return

    container = get_container()
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    try:
        summary = await container.summarize_service.summarize(text)
        formatted = container.summarize_service.format_for_telegram(summary)
        await update.message.reply_text(formatted, parse_mode=ParseMode.MARKDOWN)
    except (ValueError, AppError) as exc:
        await update.message.reply_text(f"⚠️ {exc}")


async def translate_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args or len(context.args) < 2:
        await update.message.reply_text("Usage: /translate <language> <text>")
        return

    target_language = context.args[0]
    text = " ".join(context.args[1:])

    container = get_container()
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    try:
        translated = await container.translate_service.translate(text, target_language)
        await update.message.reply_text(translated)
    except (ValueError, AppError) as exc:
        await update.message.reply_text(f"⚠️ {exc}")


async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    container = get_container()

    if not context.args:
        settings = await container.settings_service.get_settings(user_id)
        await update.message.reply_text(
            "⚙️ *Your settings*\n\n"
            f"Language: `{settings.language}`\n"
            f"Reply style: `{settings.response_style.value}`\n"
            f"Streaming: `{'on' if settings.streaming_enabled else 'off'}`\n\n"
            "Change with:\n"
            "`/settings language <code>` (e.g. en, es, fr)\n"
            "`/settings style <concise|balanced|detailed>`\n"
            "`/settings streaming`  (toggle on/off)",
            parse_mode=ParseMode.MARKDOWN,
        )
        return

    action = context.args[0].lower()
    if action == "language" and len(context.args) >= 2:
        settings = await container.settings_service.set_language(user_id, context.args[1])
        await update.message.reply_text(
            f"✅ Language set to `{settings.language}`", parse_mode=ParseMode.MARKDOWN
        )
    elif action == "style" and len(context.args) >= 2:
        try:
            style = ResponseStyle(context.args[1].lower())
        except ValueError:
            await update.message.reply_text("Style must be one of: concise, balanced, detailed")
            return
        settings = await container.settings_service.set_style(user_id, style)
        await update.message.reply_text(
            f"✅ Style set to `{settings.response_style.value}`", parse_mode=ParseMode.MARKDOWN
        )
    elif action == "streaming":
        settings = await container.settings_service.toggle_streaming(user_id)
        await update.message.reply_text(
            f"✅ Streaming turned {'on' if settings.streaming_enabled else 'off'}"
        )
    else:
        await update.message.reply_text("Unknown settings option. Use /settings for help.")


async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    container = get_container()
    messages = await container.history_service.get_recent(user_id, limit=10)
    formatted = container.history_service.format_for_telegram(messages)
    await update.message.reply_text(formatted, parse_mode=ParseMode.MARKDOWN)


async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    container = get_container()
    await container.history_service.clear(user_id)
    await update.message.reply_text("🧹 Your conversation history has been cleared.")


async def plan_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    goal = " ".join(context.args) if context.args else ""
    if not goal:
        await update.message.reply_text("Usage: /plan <goal you want to achieve>")
        return

    container = get_container()
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    try:
        plan = await container.planning_service.create_plan(goal)
        await update.message.reply_text(plan)
    except (ValueError, AppError) as exc:
        await update.message.reply_text(f"⚠️ {exc}")


# --- Admin-only commands -------------------------------------------------


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Admin command: show simple runtime stats."""
    user_id = update.effective_user.id
    if not _is_admin(user_id):
        await update.message.reply_text("⛔ This command is restricted to bot administrators.")
        return

    settings = get_settings()
    await update.message.reply_text(
        "📊 *Bot status*\n\n"
        f"Environment: `{settings.app_env}`\n"
        f"Model: `{settings.openai_model}`\n"
        f"Mode: `{'webhook' if settings.use_webhook else 'polling'}`\n"
        f"Admins configured: `{len(settings.admin_ids)}`",
        parse_mode=ParseMode.MARKDOWN,
    )


async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Admin command: placeholder-free demonstration of a bulk-send pattern.

    Broadcasts to the chat the command was issued from (extending this to
    all known users requires tracking chat IDs in a dedicated table).
    """
    user_id = update.effective_user.id
    if not _is_admin(user_id):
        await update.message.reply_text("⛔ This command is restricted to bot administrators.")
        return

    message = " ".join(context.args) if context.args else ""
    if not message:
        await update.message.reply_text("Usage: /broadcast <message>")
        return

    await update.message.reply_text(f"📢 *Broadcast:*\n{message}", parse_mode=ParseMode.MARKDOWN)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Global error handler registered on the Application."""
    logger.exception("Unhandled exception while processing update: %s", context.error)
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text(
            "⚠️ Something went wrong on my end. The team has been notified via logs."
        )
