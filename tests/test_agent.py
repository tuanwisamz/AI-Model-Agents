"""Checks what is saved, what counts as new and what happens when a page fails."""
from datetime import date
from types import SimpleNamespace

import pytest

from src.agent import agent
from src.agent.memory import Memory
from src.tools.common import Model, SourceError


def make(model_id, company="Anthropic"):
    return Model(company, model_id, model_id.title(), date(2026, 12, 21), "https://example.com", False, "Released.")


@pytest.fixture
def memory(tmp_path):
    with Memory(tmp_path / "data" / "models.db") as memory:
        yield memory


@pytest.fixture
def pages(monkeypatch):
    """Fake pages: company -> list of models, or an error."""
    pages = {}

    def fetch(source):
        if isinstance(pages[source.COMPANY], Exception):
            raise pages[source.COMPANY]
        return pages[source.COMPANY]

    monkeypatch.setattr(agent, "fetch_models", fetch)
    return pages


def check(memory, pages):
    sources = [SimpleNamespace(COMPANY=company) for company in pages]
    return {result.company: result for result in agent.check(memory, sources)}


def test_first_check_sends_no_alerts(memory, pages):
    pages["Anthropic"] = [make("opus-1"), make("opus-2")]
    result = check(memory, pages)["Anthropic"]
    assert result.first_check and len(result.new) == 2
    assert memory.waiting_alerts() == []


def test_only_a_new_model_is_reported_once(memory, pages):
    pages["Anthropic"] = [make("opus-1")]
    check(memory, pages)
    assert check(memory, pages)["Anthropic"].new == []

    pages["Anthropic"] = [make("opus-2"), make("opus-1")]
    assert check(memory, pages)["Anthropic"].new == [make("opus-2")]
    assert check(memory, pages)["Anthropic"].new == []


def test_an_alert_waits_until_it_is_sent(memory, pages):
    pages["Anthropic"] = [make("opus-1")]
    check(memory, pages)
    pages["Anthropic"] = [make("opus-2"), make("opus-1")]
    check(memory, pages)
    check(memory, pages)
    assert memory.waiting_alerts() == [make("opus-2")]

    memory.mark_alerted(make("opus-2"))
    assert memory.waiting_alerts() == []


def test_models_are_remembered_after_a_restart(tmp_path):
    path = tmp_path / "models.db"
    with Memory(path) as memory:
        assert memory.save("Anthropic", [make("opus-1")]) == [make("opus-1")]
    with Memory(path) as memory:
        assert memory.save("Anthropic", [make("opus-1")]) == []


def test_a_company_added_later_sends_no_alerts(memory, pages):
    pages["Anthropic"] = [make("opus-1")]
    check(memory, pages)
    pages["xAI"] = [make("grok-1", "xAI")]
    assert check(memory, pages)["xAI"].first_check
    assert memory.waiting_alerts() == []


def test_one_failure_does_not_stop_the_others(memory, pages):
    pages["Anthropic"] = SourceError("page is down")
    pages["OpenAI"] = [make("gpt-1", "OpenAI")]
    assert check(memory, pages)["Anthropic"].failures == 1
    results = check(memory, pages)
    assert results["Anthropic"].failures == 2
    assert results["OpenAI"].error == ""

    # The first success after failures is still a first check, and resets the count
    pages["Anthropic"] = [make("opus-1")]
    assert check(memory, pages)["Anthropic"].first_check
    pages["Anthropic"] = SourceError("page is down")
    assert check(memory, pages)["Anthropic"].failures == 1
