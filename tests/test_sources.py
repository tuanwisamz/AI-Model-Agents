"""The samples are real entries copied from each page."""
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from src.tools import anthropic_source, common, google_source, openai_source

SAMPLES = Path(__file__).parent / "samples"


def read(source):
    page = (SAMPLES / f"{source.COMPANY.lower()}.md").read_text(encoding="utf-8")
    return {model.model_id: model for model in source.parse(page)}


def test_anthropic_finds_only_releases():
    models = read(anthropic_source)
    # Not included: fast mode, a price change and a retirement
    assert {model_id: str(model.released) for model_id, model in models.items()} == {
        "claude-opus-5-6": "2026-12-21",
        "claude-sonnet-5-6": "2026-12-21",
        "claude-fable-5-2": "2026-11-09",
        "claude-mythos-5-2": "2026-11-09",
        "claude-opus-4-8": "2026-05-28",
        "claude-opus-4-7": "2026-04-16",
        "claude-opus-4": "2025-05-22",
        "claude-sonnet-4": "2025-05-22",
    }
    assert models["claude-opus-5-6"].name == "Claude Opus 5.6"
    assert models["claude-opus-5-6"].url == "https://platform.claude.com/docs/en/models/opus-5-6/overview"
    assert models["claude-fable-5-2"].url == anthropic_source.PAGE_URL


def test_openai_finds_only_releases():
    models = read(openai_source)
    assert {
        "gpt-6.2-cyber", "gpt-6.3-astra", "gpt-6.2-astra", "gpt-6.2-sol", "gpt-daybreak-blue-latest",
    } <= models.keys()
    assert "gpt-6-sol" not in models  # only in a "Fix" entry
    assert not [model_id for model_id in models if "healthcare" in model_id]
    assert models["gpt-6.3-astra"].name == "GPT-6.3 Astra"
    assert models["gpt-6.3-astra"].released == date(2026, 12, 11)
    assert models["gpt-daybreak-blue-latest"].name == "GPT-Daybreak Blue Latest"  # its link text is "here"


def test_openai_uses_the_earliest_date():
    page = """### January, 2027

#### Jan 5

Feature · Model: gpt-7 · API: v1/responses

GPT-7 now supports files.

### December, 2026

#### Dec 30

Feature · Model: gpt-7 · API: v1/responses

Released GPT-7.
"""
    [model] = openai_source.parse(page)
    assert model.released == date(2026, 12, 30)
    assert model.text == "Released GPT-7."


def test_google_finds_only_releases():
    models = read(google_source)
    # Not included: agent templates, the gemini-api tool, voice remixing, prices, retirements and tool support
    assert {model_id: str(model.released) for model_id, model in models.items()} == {
        "gemini-helium": "2026-12-18",
        "gemini-3.8-flash-tts": "2026-09-22",
        "gemini-3.8-flash-lite-tts": "2026-09-22",
        "gemini-robotics-er-2-preview": "2026-07-30",
        "gemini-robotics-er-2-streaming-preview": "2026-07-30",
        "gemini-3.1-flash-tts-preview": "2026-04-15",
        "gemma-4-26b-a4b-it": "2026-04-02",
        "gemma-4-31b-it": "2026-04-02",
    }
    assert models["gemini-helium"].name == "Gemini Helium"
    assert models["gemini-helium"].url == "https://aistudio.google.com/docs/models/gemini-helium"
    assert not models["gemini-helium"].preview
    assert models["gemini-robotics-er-2-preview"].preview


def fake_source(parse):
    return SimpleNamespace(COMPANY="Test", MARKDOWN_URL="https://example.com/page.md", parse=parse)


def fake_download(monkeypatch, status, text=""):
    response = httpx.Response(status, text=text, request=httpx.Request("GET", "https://example.com/page.md"))
    monkeypatch.setattr(common.httpx, "get", lambda *args, **kwargs: response)


def test_a_page_without_models_is_a_failure(monkeypatch):
    fake_download(monkeypatch, 200, "new page design")
    with pytest.raises(common.SourceError, match="no models found"):
        common.fetch_models(fake_source(lambda page: []))


def test_a_failed_download_is_a_failure(monkeypatch):
    fake_download(monkeypatch, 503)
    with pytest.raises(common.SourceError, match="download failed"):
        common.fetch_models(fake_source(lambda page: ["unused"]))


def test_a_page_that_cannot_be_read_is_a_failure(monkeypatch):
    fake_download(monkeypatch, 200, "#### Feb 30")
    with pytest.raises(common.SourceError, match="could not read"):
        common.fetch_models(fake_source(lambda page: common.parse_date("February 30, 2027")))
