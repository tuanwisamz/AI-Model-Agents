"""Checks that a question finds the right model."""
from datetime import date

import pytest

from src.agent.search import find_model, find_source
from src.tools.common import Model

MODELS = [
    ("Anthropic", "claude-opus-5-6", "Claude Opus 5.6", date(2026, 12, 21)),
    ("Anthropic", "claude-sonnet-5-6", "Claude Sonnet 5.6", date(2026, 12, 21)),
    ("Anthropic", "claude-opus-5", "Claude Opus 5", date(2026, 7, 24)),
    ("OpenAI", "gpt-6.3-astra-healthcare", "GPT-6.3 Astra Healthcare", date(2026, 12, 11)),
    ("OpenAI", "gpt-6.3-astra", "GPT-6.3 Astra", date(2026, 12, 11)),
    ("OpenAI", "gpt-6.1-terra-healthcare", "GPT-6.1 Terra Healthcare", date(2026, 12, 11)),
    ("OpenAI", "gpt-6.1-terra", "GPT-6.1 Terra", date(2026, 10, 26)),
    ("Google", "lyria-4", "Lyria 4", date(2026, 12, 15)),
    ("Google", "gemini-4-live", "Gemini 4 Live", date(2026, 12, 2)),
]


def ask(text):
    source = find_source(text)
    models = [Model(company, id, name, day, "", False, "") for company, id, name, day in MODELS if company == source.COMPANY]
    model = find_model(source, text, models)
    return model.model_id if model else None


@pytest.mark.parametrize("text, expected", [
    ("Anthropic Opus", "claude-opus-5-6"),
    ("anthropic + opus", "claude-opus-5-6"),
    ("Claude Opus 5", "claude-opus-5"),
    ("claude-opus-5-6", "claude-opus-5-6"),
    ("Anthropic Opus 6", None),
    ("Anthropic banana", None),
    ("OpenAI Astra", "gpt-6.3-astra"),
    ("GPT 6.1 Terra", "gpt-6.1-terra"),
    ("Gemini 4", "gemini-4-live"),
    ("Google Lyria", "lyria-4"),
    ("Google", "lyria-4"),
])
def test_question(text, expected):
    assert ask(text) == expected


def test_unknown_company():
    assert find_source("hello there") is None
