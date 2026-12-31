"""Anthropic release notes. Example: launched **Claude Opus 5.6** (`claude-opus-5-6`)"""
import re

from src.tools.common import Model, first_releases, is_preview, one_line, parse_date

COMPANY = "Anthropic"
BRAND = "Claude"
PAGE_URL = "https://platform.claude.com/docs/en/release-notes/overview"
MARKDOWN_URL = PAGE_URL + ".md"

DAY = re.compile(r"^### (\w+ \d+, \d{4})[^\n]*$", re.MULTILINE)
ENTRY = re.compile(r"^[*-] ", re.MULTILINE)
LAUNCH = re.compile(r"\b(?:launched|released|introduced) [\[*]*Claude [A-Z]")

# Claude Opus 5.6 (`claude-opus-5-6`), with or without a link and bold
WITH_ID = re.compile(r"(Claude [^\[\]*()`]+?)[\]*]*(?:\((https?://[^)]+)\))?\** \(`?(claude-[a-z0-9.-]+)`?\)")
# Older entries have no ID: [launched Claude Opus 4.7](https://...)
WITHOUT_ID = re.compile(r"\b(?:launched|released|introduced|and|alongside) [\[*]*(Claude [A-Z][a-z]+ \d+(?:\.\d+)?)")


def parse(page):
    models = []
    parts = DAY.split(page)
    for day, body in zip(parts[1::2], parts[2::2]):
        for entry in ENTRY.split(body)[1:]:
            text = one_line(entry)
            if not LAUNCH.search(text):
                continue
            found = {model_id: (name, url) for name, url, model_id in WITH_ID.findall(text)}
            for name in WITHOUT_ID.findall(text):
                model_id = name.lower().replace(" ", "-").replace(".", "-")
                found.setdefault(model_id, (name, ""))
            for model_id, (name, url) in found.items():
                models.append(Model(COMPANY, model_id, name, parse_date(day), url or PAGE_URL, is_preview(model_id), text))
    return first_releases(models)
