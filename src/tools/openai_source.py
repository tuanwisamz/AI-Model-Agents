"""OpenAI API changelog. Example: Feature · Model: gpt-6.3-astra · API: v1/responses"""
import re

from src.tools.common import Model, first_releases, is_preview, one_line, parse_date

COMPANY = "OpenAI"
BRAND = "GPT"
PAGE_URL = "https://developers.openai.com/api/docs/changelog"
MARKDOWN_URL = PAGE_URL + ".md"

MONTH = re.compile(r"^### (\w+), (\d{4})\s*$", re.MULTILINE)
DAY = re.compile(r"^#### \w+ (\d+)\s*$", re.MULTILINE)
MODEL_TAG = re.compile(r"Model: ([\w.-]+)")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")

# Special setups of models that already exist
SKIP = "-healthcare"


def parse(page):
    models = []
    months = MONTH.split(page)
    for month, year, month_body in zip(months[1::3], months[2::3], months[3::3]):
        days = DAY.split(month_body)
        for day, body in zip(days[1::2], days[2::2]):
            tags, _, text = body.strip().partition("\n")
            # "Update" and "Fix" entries are about models that already exist
            if not tags.startswith(("Feature", "New")):
                continue
            text = one_line(text)
            released = parse_date(f"{month} {day}, {year}")
            for model_id in MODEL_TAG.findall(tags):
                if model_id.endswith(SKIP):
                    continue
                name, url = find_name(model_id, text)
                models.append(Model(COMPANY, model_id, name, released, url, is_preview(model_id), text))
    return first_releases(models)


def find_name(model_id, text):
    """Use the name and link from the text. If there are none, make a name from the ID."""
    for name, url in LINK.findall(text):
        name = name.strip("`")
        slug = name.lower().replace(" ", "-")
        # Skip links such as [here](...)
        if url.endswith(f"/models/{model_id}") and slug.split("-")[0] == model_id.split("-")[0]:
            return name, url
        if slug == model_id:
            return name, PAGE_URL
    words = model_id.split("-")
    if words[0] == "gpt" and len(words) > 1:
        words[:2] = [f"GPT-{words[1].capitalize()}"]
        return " ".join([words[0], *(word.capitalize() for word in words[1:])]), PAGE_URL
    return model_id, PAGE_URL
