"""Checks which summaries are used. Ollama is not needed."""
from datetime import date

import httpx
import pytest

from src.agent import agent
from src.models import llm_client
from src.prompts.summary_prompt import build_text
from src.tools.common import Model

NOTE = "Launched **[Opus 2](https://example.com/2)** (`opus-2`) for coding. It costs $4 USD per MTok. It has a 1M context window."
MODEL = Model("Anthropic", "opus-2", "Opus 2", date(2026, 12, 21), "https://example.com", False, NOTE)


def test_release_note_is_cleaned():
    text = build_text(MODEL)
    assert "Launched Opus 2 (opus-2) for coding. It costs $4 USD per million tokens." in text
    assert "https" not in text


@pytest.mark.parametrize("reply, used", [
    ("Opus 2 is for coding.\nIt costs $4 per million tokens.", True),
    ("Opus 2 is for coding. It costs $5 per million tokens.", False),  # wrong number
    ("Opus 2 is for coding. It costs $1 per million tokens.", False),  # 1 is on the page, but not as a price
    ("Opus 2 is for coding. It costs $4 per input token.", False),
    ("Opus 2 is for coding. It costs", False),  # cut off
    ("", False),
])
def test_wrong_summaries_are_not_used(monkeypatch, reply, used):
    monkeypatch.setattr(agent, "ask_llm", lambda instructions, text: reply)
    assert agent.summarize(MODEL) == (reply.replace("\n", " ") if used else "")


@pytest.mark.parametrize("result", [httpx.ConnectError("off"), httpx.ReadTimeout("slow"), httpx.Response(404), httpx.Response(200, json={})])
def test_ollama_problems(monkeypatch, result):
    def post(url, **options):
        if isinstance(result, Exception):
            raise result
        result.request = httpx.Request("POST", url)
        return result

    monkeypatch.setattr(httpx, "post", post)
    with pytest.raises(llm_client.LLMError):
        llm_client.ask_llm("instructions", "text")
