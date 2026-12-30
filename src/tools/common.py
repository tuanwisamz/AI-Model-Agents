"""Shared by all sources: the Model record, download and small helpers."""
import re
from dataclasses import dataclass
from datetime import date, datetime

import httpx


class SourceError(Exception):
    """The page could not be read, or no models were found on it."""


@dataclass(frozen=True)
class Model:
    company: str
    model_id: str
    name: str
    released: date
    url: str
    preview: bool
    text: str  # the release note, used later for the summary


def fetch_models(source):
    """Download a source's page and return its models, newest first."""
    try:
        response = httpx.get(source.MARKDOWN_URL, follow_redirects=True, timeout=30)
        response.raise_for_status()
    except httpx.HTTPError as error:
        raise SourceError(f"{source.COMPANY}: download failed ({error})") from error

    try:
        models = source.parse(response.content.decode("utf-8", "replace"))
    except Exception as error:  # a surprise on one page must not stop the other companies
        raise SourceError(f"{source.COMPANY}: could not read the page ({error!r})") from error
    if not models:
        raise SourceError(f"{source.COMPANY}: no models found, the page format may have changed")
    return models


def first_releases(models):
    """Keep the earliest entry of each model ID. Return newest first."""
    first = {}
    for model in models:
        saved = first.get(model.model_id)
        if saved is None or model.released < saved.released:
            first[model.model_id] = model
    return sorted(first.values(), key=lambda model: model.released, reverse=True)


def parse_date(text):
    """'December 21, 2026' -> date"""
    return datetime.strptime(text, "%B %d, %Y").date()


def one_line(text):
    return re.sub(r"\s+", " ", text).strip()


def is_preview(text):
    return re.search(r"\b(preview|exp|experimental)\b", text, re.IGNORECASE) is not None
