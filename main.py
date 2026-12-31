import argparse
import asyncio
import logging
import sys

from src.agent.agent import fetch_all
from src.tools.telegram_bot import check_once, run_bot
from src.utils.config import ConfigError, load_config
from src.utils.lock import take_lock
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


def start(check_only):
    """Start the bot, or check once. Return False if something failed."""
    try:
        config = load_config()
    except ConfigError as error:
        setup_logs()
        log.error("Problem in .env: %s", error)
        return False
    setup_logs(config.bot_token)

    lock = take_lock()  # kept until the program ends
    if lock is None:
        log.error("The bot is already running, maybe in the background")
        return False
    try:
        if check_only:
            return asyncio.run(check_once(config))
        run_bot(config)
        return True
    except Exception:  # without a window, the log is the only place to see this
        log.exception("The program stopped because of an error")
        return False


def main():
    parser = argparse.ArgumentParser(description="Track new AI model releases. Without options, it starts the Telegram bot")
    parser.add_argument("--list", type=int, nargs="?", const=5, metavar="COUNT", help="show the newest models of each company (default: 5)")
    parser.add_argument("--check", action="store_true", help="look for new models once and send alerts")
    args = parser.parse_args()
    if sys.stdout:  # there is none when it runs without a window
        sys.stdout.reconfigure(errors="replace")
    ok = list_models(args.list) if args.list is not None else start(args.check)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
