import argparse
import sys
from concurrent.futures import ThreadPoolExecutor

from src.tools import SOURCES
from src.tools.common import SourceError, fetch_models


def list_models(count):
    """Print the newest models of each company. Return False if a source failed."""
    ok = True
    with ThreadPoolExecutor() as pool:
        jobs = [(source, pool.submit(fetch_models, source)) for source in SOURCES]
    for source, job in jobs:
        print(f"\n{source.COMPANY}")
        try:
            models = job.result()
        except SourceError as error:
            print(f"  FAILED: {error}")
            ok = False
            continue
        for model in models[:count]:
            preview = " [preview]" if model.preview else ""
            print(f"  {model.released}  {model.name}{preview}  ({model.model_id})")
    return ok


def main():
    parser = argparse.ArgumentParser(description="Track new AI model releases")
    parser.add_argument("--list", type=int, nargs="?", const=5, metavar="COUNT", help="show the newest models of each company (default: 5)")
    args = parser.parse_args()
    if args.list is None:
        parser.print_help()
        return
    sys.stdout.reconfigure(errors="replace")
    sys.exit(0 if list_models(args.list) else 1)


if __name__ == "__main__":
    main()
