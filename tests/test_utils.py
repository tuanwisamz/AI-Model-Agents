"""Checks the settings and that the bot token never reaches the logs."""
import logging

import pytest

from src.utils.config import ConfigError, load_config
from src.utils.logger import setup_logs


def load(tmp_path, text):
    path = tmp_path / ".env"
    path.write_text(text)
    return load_config(path)


def test_settings(tmp_path):
    config = load(tmp_path, "BOT_TOKEN=1:abc\nOWNER_CHAT_ID=42\nCHECK_HOURS=12")
    assert (config.bot_token, config.owner_chat_id, config.check_hours) == ("1:abc", 42, 12)
    assert "abc" not in repr(config)


def test_default_settings(tmp_path):
    config = load(tmp_path, "BOT_TOKEN=1:abc\nOWNER_CHAT_ID=")
    assert (config.owner_chat_id, config.check_hours) == (None, 6)


@pytest.mark.parametrize("text", ["", "BOT_TOKEN=", "BOT_TOKEN=1:a\nOWNER_CHAT_ID=@me", "BOT_TOKEN=1:a\nCHECK_HOURS=0", "BOT_TOKEN=1:a\nCHECK_HOURS=six"])
def test_wrong_settings(tmp_path, text):
    with pytest.raises(ConfigError):
        load(tmp_path, text)


def test_token_is_hidden(tmp_path, capsys):
    root = logging.getLogger()
    before = root.handlers[:], root.level
    root.handlers = []  # keep pytest's own handlers out of it
    path = tmp_path / "logs" / "agent.log"
    try:
        setup_logs("1:abc", path)
        logging.getLogger("httpx").info("POST https://api.telegram.org/bot1:abc/getMe")
        try:
            raise ValueError("The token 1:abc was rejected")
        except ValueError:
            logging.getLogger("test").exception("failed with 1:abc")
        text = path.read_text() + capsys.readouterr().out
    finally:
        for handler in root.handlers:
            handler.close()
        root.handlers, root.level = before
    assert "1:abc" not in text
    assert "getMe" not in text
    assert "[hidden] was rejected" in text
