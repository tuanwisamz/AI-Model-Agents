"""Checks when the bot looks for new models. Time is fake, so nothing waits."""
import asyncio
import subprocess
import sys
from types import SimpleNamespace

import pytest
from telegram.error import NetworkError

from src.agent.agent import Result
from src.tools import telegram_bot
from src.utils.config import Config
from src.utils.lock import take_lock

HOUR = 3600


@pytest.fixture
def bot(monkeypatch):
    """A bot whose clock, page results and Telegram can be changed."""
    bot = SimpleNamespace(now=1_000_000, checks=0, results=[Result("Anthropic")], telegram_error=None)

    def check_all(path):
        bot.checks += 1
        return bot.results

    async def send_waiting(*args):
        if bot.telegram_error:
            raise bot.telegram_error

    monkeypatch.setattr(telegram_bot, "check_all", check_all)
    monkeypatch.setattr(telegram_bot, "send_waiting", send_waiting)
    monkeypatch.setattr(telegram_bot, "time", SimpleNamespace(time=lambda: bot.now))
    data = {"config": Config("1:abc", 42, 6), "path": "", "next_check": 0}

    def tick(seconds=0):
        bot.now += seconds
        asyncio.run(telegram_bot.scheduled_check(SimpleNamespace(bot=None, bot_data=data)))
        return bot.checks

    bot.tick = tick
    return bot


def test_checks_at_start_and_then_every_6_hours(bot):
    assert bot.tick() == 1
    assert bot.tick(60) == 1
    assert bot.tick(6 * HOUR - 120) == 1
    assert bot.tick(60) == 2


def test_one_check_after_a_long_sleep(bot):
    bot.tick()
    assert bot.tick(30 * HOUR) == 2
    assert bot.tick(60) == 2


def test_tries_again_soon_without_internet(bot):
    bot.results = [Result("Anthropic", error="offline"), Result("OpenAI", error="offline")]
    assert bot.tick() == 1
    assert bot.tick(5 * 60) == 1
    bot.results = [Result("Anthropic"), Result("OpenAI")]
    assert bot.tick(5 * 60) == 2
    assert bot.tick(HOUR) == 2


def test_one_broken_page_waits_for_the_next_check(bot):
    bot.results = [Result("Anthropic", error="page is down"), Result("OpenAI")]
    bot.tick()
    assert bot.tick(HOUR) == 1


def test_tries_again_soon_if_telegram_fails(bot):
    bot.telegram_error = NetworkError("offline")
    bot.tick()
    assert bot.tick(10 * 60) == 2


def test_first_check_is_not_skipped_by_a_slow_start(bot):
    async def slow_start():
        app = telegram_bot.build_app(Config("1:abc", 42, 6), "")
        await asyncio.sleep(1.5)  # connecting to Telegram
        await app.job_queue.start()
        await asyncio.sleep(0.5)
        await app.job_queue.stop()

    asyncio.run(slow_start())
    assert bot.checks == 1


def test_only_one_copy_can_run(tmp_path):
    path = tmp_path / "running.lock"
    code = f"from src.utils.lock import take_lock; print(take_lock({str(path)!r}) is not None)"

    def other_copy_can_start():
        return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip() == "True"

    lock = take_lock(path)
    assert not other_copy_can_start()
    lock.close()
    assert other_copy_can_start()
