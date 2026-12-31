"""Telegram: sends alerts and answers the owner's questions."""
import asyncio
import logging

from telegram import Bot, LinkPreviewOptions, Update
from telegram.error import TelegramError
from telegram.ext import Application, CommandHandler, Defaults, MessageHandler, filters

from src.agent.agent import ask, summarize
from src.agent.memory import DB_PATH, Memory
from src.agent.search import find_source
from src.models.llm_client import LLMError
from src.tools import SOURCES

log = logging.getLogger(__name__)

NO_PREVIEW = LinkPreviewOptions(is_disabled=True)
HELP = "Send a company and a model. Example: Anthropic Opus\nCompanies: " + ", ".join(source.COMPANY for source in SOURCES)


def describe(model, summary=""):
    preview = " (preview)" if model.preview else ""
    day = f"{model.released:%B} {model.released.day}, {model.released.year}"
    title = f"{model.company} released {model.name}{preview} on {day}"
    return "\n\n".join(part for part in (title, summary, model.url) if part)


async def send_waiting(bot, chat_id, path=DB_PATH):
    """Send every waiting alert and warning. One is only marked as sent after Telegram accepts it."""
    llm_works = True
    with Memory(path) as memory:
        for model in memory.waiting_alerts():
            summary = ""
            if llm_works:
                try:
                    summary = await asyncio.to_thread(summarize, model)
                except LLMError as error:
                    llm_works = False  # don't wait again for the next alerts
                    log.warning("Alerts are sent without a summary: %s", error)
            await bot.send_message(chat_id, describe(model, summary), link_preview_options=NO_PREVIEW)
            memory.mark_alerted(model)
            log.info("Alert sent: %s", model.model_id)
        for company in memory.waiting_warnings():
            await bot.send_message(chat_id, f"Warning: I could not read the {company} page several times in a row. See the log for details.")
            memory.mark_warned(company)
            log.info("Warning sent: %s", company)


async def send_once(config, path=DB_PATH):
    """Send what is waiting without starting the bot."""
    async with Bot(config.bot_token) as bot:
        await send_waiting(bot, config.owner_chat_id, path)


def build_app(config, path=DB_PATH):
    app = Application.builder().token(config.bot_token).defaults(Defaults(link_preview_options=NO_PREVIEW)).build()
    app.bot_data["path"] = path
    app.add_error_handler(on_error)
    if config.owner_chat_id is None:
        app.add_handler(CommandHandler("start", show_chat_id))
        log.info("OWNER_CHAT_ID is empty. Send /start to your bot to see your ID here")
    else:
        # Messages from anyone else are ignored
        owner = filters.Chat(config.owner_chat_id)
        app.add_handler(CommandHandler(["start", "help"], send_help, owner))
        app.add_handler(MessageHandler(owner & filters.TEXT & ~filters.COMMAND, answer))
    return app


def run_bot(config):
    """Answer messages until the program is stopped."""
    app = build_app(config)
    log.info("Starting the bot. Press Ctrl+C to stop")
    # -1 = keep trying if there is no internet yet
    app.run_polling(allowed_updates=[Update.MESSAGE], bootstrap_retries=-1)


async def show_chat_id(update, context):
    chat = update.effective_chat
    log.info("Chat ID of @%s: %s. If this is you, put it in .env as OWNER_CHAT_ID and restart", chat.username, chat.id)


async def send_help(update, context):
    await update.effective_message.reply_text(HELP)


async def answer(update, context):
    message = update.effective_message
    path = context.bot_data["path"]
    source = find_source(message.text)
    if source is None:
        await message.reply_text(HELP)
        return

    # In a thread, so the bot is not blocked during the download
    model, error = await asyncio.to_thread(ask, path, source, message.text)
    text = describe(model) if model else f"Not found: no {source.COMPANY} release matches your message"
    if error:
        text += f"\n\nI could not read the {source.COMPANY} page now, so this is from my saved list."
    await message.reply_text(text)

    if model:
        with Memory(path) as memory:
            memory.mark_alerted(model)  # already told, no alert needed
    # The page may have had other new models too
    await send_waiting(context.bot, update.effective_chat.id, path)


async def on_error(update, context):
    if isinstance(context.error, TelegramError):
        log.warning("Telegram problem: %s", context.error)
    else:
        log.error("Could not answer a message", exc_info=context.error)
