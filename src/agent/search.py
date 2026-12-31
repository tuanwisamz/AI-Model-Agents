"""Finds the model a question is about. Example: "Anthropic Opus" -> Claude Opus 5.6"""
import re

from src.tools import SOURCES


def split_words(text):
    """'claude-opus-5-6' and 'Claude Opus 5.6' -> ['claude', 'opus', '5.6']"""
    text = re.sub(r"(?<![\w.])(\d{1,2})-(\d{1,2})(?![\w.])", r"\1.\2", text.lower())
    return re.findall(r"\w+(?:\.\w+)*", text)


def find_source(text, sources=SOURCES):
    """Company named in the text, by its own name or its brand (Claude, GPT, Gemini)."""
    words = split_words(text)
    for source in sources:
        if source.COMPANY.lower() in words or source.BRAND.lower() in words:
            return source
    return None


def find_model(source, text, models):
    """Newest model that has every word of the text, or None."""
    wanted = [word for word in split_words(text) if word != source.COMPANY.lower()]
    found = [model for model in models if all(_has(model, word) for word in wanted)]
    # "Opus 5" means Opus 5 if it exists, not Opus 5.6
    brand = source.BRAND.lower()
    exact = [model for model in found if set(split_words(model.name)) - {brand} == set(wanted) - {brand}]
    # Same day: the shortest name is the main model
    return max(exact or found, key=lambda model: (model.released, -len(model.name)), default=None)


def _has(model, word):
    words = split_words(model.name) + split_words(model.model_id)
    # "5" also finds "5.6"
    return any(part == word or part.startswith(word + ".") for part in words)
