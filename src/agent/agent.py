"""Runs the flow: fetch each page, compare with the saved models, save the new ones."""
import logging
import re
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from src.agent.memory import Memory
from src.agent.search import find_model
from src.models.llm_client import ask_llm
from src.prompts.summary_prompt import INSTRUCTIONS, build_text
from src.tools import SOURCES
from src.tools.common import SourceError, fetch_models, one_line

log = logging.getLogger(__name__)


@dataclass
class Result:
    company: str
    new: list = field(default_factory=list)
    first_check: bool = False
    error: str = ""
    failures: int = 0  # failures in a row


def fetch_all(sources=SOURCES):
    """Download all pages at the same time. Return (source, models, error) for each."""
    with ThreadPoolExecutor() as pool:
        return list(pool.map(_fetch, sources))


def _fetch(source):
    try:
        return source, fetch_models(source), ""
    except SourceError as error:
        return source, [], str(error)


def check(memory, sources=SOURCES):
    """Check every company once. One failing does not stop the others."""
    results = []
    for source, models, error in fetch_all(sources):
        company = source.COMPANY
        if error:
            result = Result(company, error=error, failures=memory.save_failure(company))
            log.warning("%s. Failures in a row: %s", error, result.failures)
            results.append(result)
            continue
        first_check = memory.is_first_check(company)
        result = Result(company, memory.save(company, models), first_check)
        if first_check:
            log.info("%s: first check, saved %s models", company, len(result.new))
        else:
            log.info("%s: %s", company, ", ".join(model.model_id for model in result.new) or "nothing new")
        results.append(result)
    return results


def check_all(path):
    with Memory(path) as memory:
        return check(memory)


def ask(path, source, text):
    """Check one page again and find the model in the text. Return (model or None, error)."""
    _, models, error = _fetch(source)
    with Memory(path) as memory:
        if error:
            log.warning("%s. Using saved models", error)
        else:
            memory.save(source.COMPANY, models)
        return find_model(source, text, memory.models(source.COMPANY)), error


def summarize(model):
    """Short summary of the release note, or "" if it can't be trusted. Raises LLMError if Ollama fails."""
    text = build_text(model)
    summary = one_line(ask_llm(INSTRUCTIONS, text))
    invented = _numbers(summary) - _numbers(text)
    wrong_price = re.search(r"per (input |output )?token", summary)  # prices are per million tokens
    cut_off = not summary.endswith((".", "!"))
    if invented or wrong_price or cut_off:
        log.warning("Summary of %s not used: %s", model.model_id, summary)
        return ""
    return summary


def _numbers(text):
    return set(re.findall(r"\$?\d+(?:[.,]\d+)*", text))
