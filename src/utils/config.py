"""Settings from the .env file."""
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values

ENV_PATH = Path(__file__).resolve().parents[2] / ".env"


class ConfigError(Exception):
    """A setting is missing or wrong."""


@dataclass(frozen=True)
class Config:
    bot_token: str = field(repr=False)  # never show it when printed
    owner_chat_id: int | None  # None = not set yet
    check_hours: float


def load_config(path=ENV_PATH):
    values = {key: (value or "").strip() for key, value in dotenv_values(path).items()}
    if not values.get("BOT_TOKEN"):
        raise ConfigError("BOT_TOKEN is empty. Copy .env.example to .env and fill it in")

    chat_id = values.get("OWNER_CHAT_ID", "")
    if chat_id and not chat_id.isdecimal():
        raise ConfigError("OWNER_CHAT_ID must be a number, not a username. Leave it empty, run main.py and send /start to your bot to get it")

    try:
        hours = float(values.get("CHECK_HOURS") or 6)
    except ValueError:
        hours = 0
    if not 1 <= hours <= 168:
        raise ConfigError("CHECK_HOURS must be a number from 1 to 168, for example 6")
    return Config(values["BOT_TOKEN"], int(chat_id) if chat_id else None, hours)
