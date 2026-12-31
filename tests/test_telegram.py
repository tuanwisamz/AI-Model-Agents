"""Checks alerts, answers and that strangers are ignored. Nothing is sent to Telegram."""
import asyncio
import sqlite3
from datetime import date, datetime
from types import SimpleNamespace

import pytest
from telegram import Chat, Message, MessageEntity, Update
from telegram.error import NetworkError

from src.agent import agent
from src.agent.memory import Memory
from src.models.llm_client import LLMError
from src.tools import telegram_bot
from src.tools.common import Model, SourceError
from src.utils.config import Config


def make(name, day=1, preview=False):
    return Model("Anthropic", name.lower().replace(" ", "-"), name, date(2026, 12, day), "https://example.com", preview, "")


class FakeBot:
    def __init__(self, fail_after=None):
        self.sent = []
        self.fail_after = fail_after

    async def send_message(self, chat_id, text, **options):
        if self.fail_after is not None and len(self.sent) >= self.fail_after:
            raise NetworkError("offline")
        self.sent.append(text)


@pytest.fixture
def path(tmp_path):
    """A database that already knows Claude Opus 1."""
    path = tmp_path / "models.db"
    with Memory(path) as memory:
        memory.save("Anthropic", [make("Claude Opus 1")])
    return path


@pytest.fixture(autouse=True)
def no_summary(monkeypatch):
    """Tests do not need Ollama."""
    monkeypatch.setattr(telegram_bot, "summarize", lambda model: "")


def send(bot, path):
    asyncio.run(telegram_bot.send_waiting(bot, 42, path))


def test_alert_is_sent_once(path):
    with Memory(path) as memory:
        memory.save("Anthropic", [make("Claude Opus 2", 21, preview=True)])
    bot = FakeBot()
    send(bot, path)
    send(bot, path)
    assert bot.sent == ["Anthropic released Claude Opus 2 (preview) on December 21, 2026\n\nhttps://example.com"]


def test_alert_with_summary(path, monkeypatch):
    monkeypatch.setattr(telegram_bot, "summarize", lambda model: "Good at coding.")
    with Memory(path) as memory:
        memory.save("Anthropic", [make("Claude Opus 2", 21)])
    bot = FakeBot()
    send(bot, path)
    assert bot.sent == ["Anthropic released Claude Opus 2 on December 21, 2026\n\nGood at coding.\n\nhttps://example.com"]


def test_alerts_are_sent_if_ollama_is_off(path, monkeypatch):
    asked = []

    def fail(model):
        asked.append(model)
        raise LLMError("off")

    monkeypatch.setattr(telegram_bot, "summarize", fail)
    with Memory(path) as memory:
        memory.save("Anthropic", [make("Claude Opus 2", 2), make("Claude Opus 3", 3)])
    bot = FakeBot()
    send(bot, path)
    assert len(bot.sent) == 2
    assert len(asked) == 1  # does not wait again for the second alert


def test_two_checks_together_send_one_alert(path):
    with Memory(path) as memory:
        memory.save("Anthropic", [make("Claude Opus 2", 21)])
    bot = FakeBot()

    async def both():
        await asyncio.gather(telegram_bot.send_waiting(bot, 42, path), telegram_bot.send_waiting(bot, 42, path))

    asyncio.run(both())
    assert len(bot.sent) == 1


def test_failed_alert_is_sent_later(path):
    with Memory(path) as memory:
        memory.save("Anthropic", [make("Claude Opus 2", 2), make("Claude Opus 3", 3)])
    with pytest.raises(NetworkError):
        send(FakeBot(fail_after=1), path)
    bot = FakeBot()
    send(bot, path)
    assert len(bot.sent) == 1 and "Opus 3" in bot.sent[0]


def test_one_warning_per_outage(path):
    bot = FakeBot()
    for warnings in (0, 0, 1, 1):
        with Memory(path) as memory:
            memory.save_failure("Anthropic")
        send(bot, path)
        assert len(bot.sent) == warnings

    with Memory(path) as memory:
        memory.save("Anthropic", [make("Claude Opus 1")])  # works again
        for _ in range(3):
            memory.save_failure("Anthropic")
    send(bot, path)
    assert len(bot.sent) == 2


def test_older_database_still_works(tmp_path):
    path = tmp_path / "old.db"
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE sources (company TEXT PRIMARY KEY, failures INTEGER NOT NULL DEFAULT 0, last_success TEXT)")
    db.execute("INSERT INTO sources VALUES ('Anthropic', 3, NULL)")
    db.commit()
    db.close()
    for _ in range(2):
        with Memory(path) as memory:
            assert memory.waiting_warnings() == ["Anthropic"]


def question(text, path):
    """Send a question. Return the replies and the alerts sent after them."""
    replies = []

    async def reply_text(text):
        replies.append(text)

    bot = FakeBot()
    update = SimpleNamespace(effective_message=SimpleNamespace(text=text, reply_text=reply_text), effective_chat=SimpleNamespace(id=42))
    asyncio.run(telegram_bot.answer(update, SimpleNamespace(bot=bot, bot_data={"path": path})))
    return replies, bot.sent


def test_answer_checks_the_page_first(path, monkeypatch):
    page = [make("Claude Opus 2", 2), make("Claude Haiku 2", 2), make("Claude Opus 1")]
    monkeypatch.setattr(agent, "fetch_models", lambda source: page)
    replies, alerts = question("Anthropic Opus", path)
    assert len(replies) == 1 and "Claude Opus 2" in replies[0]
    # Opus 2 was just answered, so only Haiku 2 needs an alert
    assert len(alerts) == 1 and "Claude Haiku 2" in alerts[0]


def test_answer_uses_saved_models_if_the_page_is_down(path, monkeypatch):
    def fail(source):
        raise SourceError("page is down")

    monkeypatch.setattr(agent, "fetch_models", fail)
    replies, _ = question("Anthropic Opus", path)
    assert "Claude Opus 1" in replies[0] and "saved list" in replies[0]


def test_not_found_and_help(path, monkeypatch):
    monkeypatch.setattr(agent, "fetch_models", lambda source: [make("Claude Opus 1")])
    assert question("Anthropic banana", path)[0][0].startswith("Not found")
    assert question("hello", path)[0] == [telegram_bot.HELP]


@pytest.mark.parametrize("owner, sender, text, expected", [
    (42, 42, "Anthropic Opus", telegram_bot.answer),
    (42, 42, "/start", telegram_bot.send_help),
    (42, 99, "Anthropic Opus", None),
    (42, 99, "/start", None),
    (None, 99, "/start", telegram_bot.show_chat_id),
    (None, 99, "Anthropic Opus", None),
])
def test_only_the_owner_gets_replies(path, owner, sender, text, expected):
    app = telegram_bot.build_app(Config("1:abc", owner, 6), path)
    entities = [MessageEntity("bot_command", 0, len(text))] if text.startswith("/") else []
    message = Message(1, datetime.now(), Chat(sender, "private"), text=text, entities=entities)
    message.set_bot(SimpleNamespace(username="test_bot"))
    update = Update(1, message=message)
    used = [handler.callback for handler in app.handlers[0] if handler.check_update(update) not in (None, False)]
    assert used == ([expected] if expected else [])
