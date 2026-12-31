import argparse
import asyncio
import logging
import sys

from telegram.error import TelegramError

from src.agent.agent import check, fetch_all
from src.agent.memory import DB_PATH, Memory
from src.tools.telegram_bot import run_bot, send_once
from src.utils.config import ConfigError, load_config
from src.utils.logger import setup_logs

log = logging.getLogger("main")


def list_models(count):
    """Print the newest models of each company. Return False if a source failed."""
    ok = True
    for source, models, error in fetch_all():
        print(f"\n{source.COMPANY}")
        if error:
            print(f"  FAILED: {error}")
            ok = False
        for model in models[:count]:
            preview = " [preview]" if model.preview else ""
            print(f"  {model.released}  {model.name}{preview}  ({model.model_id})")
    return ok


def check_models(config, path=DB_PATH):
    """Look for new models, save them and send the alerts. Return False if something failed."""
    with Memory(path) as memory:
        ok = not any(result.error for result in check(memory))
    if config.owner_chat_id is None:
        log.warning("No alerts sent: OWNER_CHAT_ID is empty")
        return False
    try:
        asyncio.run(send_once(config, path))
    except TelegramError as error:
        log.error("Could not send alerts, will try again at the next check: %s", error)
        return False
    return ok


def main():
    parser = argparse.ArgumentParser(description="Track new AI model releases. Without options, it starts the Telegram bot")
    parser.add_argument("--list", type=int, nargs="?", const=5, metavar="COUNT", help="show the newest models of each company (default: 5)")
    parser.add_argument("--check", action="store_true", help="look for new models once and send alerts")
    args = parser.parse_args()
    sys.stdout.reconfigure(errors="replace")
    if args.list is not None:
        sys.exit(0 if list_models(args.list) else 1)

    try:
        config = load_config()
    except ConfigError as error:
        sys.exit(f"Problem in .env: {error}")
    setup_logs(config.bot_token)
    if args.check:
        sys.exit(0 if check_models(config) else 1)
    try:
        run_bot(config)
    except TelegramError as error:
        log.error("The bot stopped: %s", error)
        sys.exit(1)


if __name__ == "__main__":
    main()
