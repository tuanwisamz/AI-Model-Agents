"""Gemini API release notes. Example: Released [Gemini Neon](/docs/models/gemini-4-neon) (`gemini-4-neon`)"""
import re

from src.tools.common import Model, first_releases, is_preview, one_line, parse_date

COMPANY = "Google"
BRAND = "Gemini"
SITE = "https://aistudio.google.com"
PAGE_URL = SITE + "/docs/changelog"
MARKDOWN_URL = PAGE_URL + ".md.txt"

DAY = re.compile(r"^## (\w+ \d+, \d{4})[^\n]*$", re.MULTILINE)
ENTRY = re.compile(r"^[*-]\s+", re.MULTILINE)
SUB_ENTRY = re.compile(r"^\s+[*-]\s+", re.MULTILINE)
TITLE = re.compile(r"^\*\*(.+?)\*\*:?\s*")
RELEASE = re.compile(r"^(?:We(?:'ve| have) )?(?:released|launched|introduced|introducing)\b", re.IGNORECASE)

FAMILIES = ("gemini-", "gemma-", "imagen-", "veo-", "lyria-", "genie-")
# Tools and agents, not models
NOT_MODELS = ("gemini-api", "antigravity-", "deep-research-")

ID = r"`([a-z][a-z0-9.]*(?:-[a-z0-9.]+)+)`"
# Gemini Neon (`gemini-4-neon`), with or without a link and bold
NAME_AND_ID = re.compile(r"([A-Z][^\[\]*()`:]+?)[\]*]*(?:\([^)]+\))?\** \(" + ID + r"\)")
# A sub entry that starts with an ID
STARTS_WITH_ID = re.compile(r"^[\[*]*" + ID)
ANY_ID = re.compile(ID)
MODEL_LINK = re.compile(r"\[([A-Z][^\]]+)\]\(/docs/models/([a-z0-9.-]+)\)")
SENTENCE_END = re.compile(r"[.:] (?=[A-Z])")
# "Launched support for ... in `gemini-3-flash`" is a feature, not a release
FEATURE = re.compile(r"\b(?:support|for|in|with|to|using)\b")
OLDER_MODEL = re.compile(r"\b(?:replac\w+|upgrade|than|from|over|compared|alongside)\b")


def parse(page):
    models = []
    parts = DAY.split(page)
    for day, body in zip(parts[1::2], parts[2::2]):
        for entry in ENTRY.split(body)[1:]:
            text = one_line(entry)
            title = TITLE.match(text)
            title_text = title.group(1) if title else ""
            if not RELEASE.match(text[title.end():] if title else text):
                continue
            for model_id, name in find_models(entry, title_text).items():
                link = f"/docs/models/{model_id}"
                has_page = f"({link})" in text
                if model_id.startswith(NOT_MODELS) or not (has_page or model_id.startswith(FAMILIES)):
                    continue
                url = SITE + link if has_page else PAGE_URL
                preview = is_preview(f"{model_id} {name} {title_text}")
                models.append(Model(COMPANY, model_id, name, parse_date(day), url, preview, text))
    return first_releases(models)


def find_models(entry, title):
    """Return {model ID: name} for the models that an entry releases."""
    found = {}
    pieces = [one_line(piece) for piece in SUB_ENTRY.split(entry)]
    pieces[0] = TITLE.sub("", pieces[0])
    for piece in [title, *pieces]:
        for name, model_id in NAME_AND_ID.findall(piece):
            found.setdefault(model_id, name.strip())
    for piece in pieces[1:]:
        starts = STARTS_WITH_ID.match(piece)
        if starts:
            found.setdefault(starts.group(1), name_from_id(starts.group(1)))

    # Released `gemma-4-26b-a4b-it` and `gemma-4-31b-it`, available on ...
    sentence = OLDER_MODEL.split(SENTENCE_END.split(pieces[0])[0])[0]
    first_id = ANY_ID.search(sentence)
    if first_id and not FEATURE.search(sentence[:first_id.start()]):
        for model_id in ANY_ID.findall(sentence):
            found.setdefault(model_id, name_from_id(model_id))

    # Launched [Gemini 3.1 Pro Preview](/docs/models/gemini-3.1-pro-preview), our latest ...
    if not found:
        link = MODEL_LINK.search(sentence)
        if link and not FEATURE.search(sentence[:link.start()]):
            found[link.group(2)] = link.group(1)
    return found


def name_from_id(model_id):
    """gemini-robotics-er-2 -> Gemini Robotics ER 2"""
    words = model_id.split("-")
    return " ".join(word.upper() if len(word) < 3 or word == "tts" or word[-2:-1].isdigit() else word.capitalize() for word in words)
