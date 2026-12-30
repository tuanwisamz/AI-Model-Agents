"""Runs the flow: fetch each page, compare with the saved models, save the new ones."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from src.tools import SOURCES
from src.tools.common import SourceError, fetch_models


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
            results.append(Result(company, error=error, failures=memory.save_failure(company)))
            continue
        first_check = memory.is_first_check(company)
        results.append(Result(company, memory.save(company, models), first_check))
    return results
