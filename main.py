import argparse
import sys

from src.agent.agent import check, fetch_all
from src.agent.memory import DB_PATH, Memory


def describe(model):
    preview = " [preview]" if model.preview else ""
    return f"{model.released}  {model.name}{preview}  ({model.model_id})"


def list_models(count):
    """Print the newest models of each company. Return False if a source failed."""
    ok = True
    for source, models, error in fetch_all():
        print(f"\n{source.COMPANY}")
        if error:
            print(f"  FAILED: {error}")
            ok = False
        for model in models[:count]:
            print(f"  {describe(model)}")
    return ok


def check_models(path=DB_PATH):
    """Look for new models and save them. Return False if a source failed."""
    ok = True
    with Memory(path) as memory:
        for result in check(memory):
            if result.error:
                print(f"{result.company}: FAILED {result.failures} in a row. {result.error}")
                ok = False
            elif result.first_check:
                print(f"{result.company}: first check, saved {len(result.new)} models")
            elif not result.new:
                print(f"{result.company}: nothing new")
            else:
                print(f"{result.company}: {len(result.new)} new")
                for model in result.new:
                    print(f"  {describe(model)}")
        waiting = len(memory.waiting_alerts())
        if waiting:
            print(f"Alerts waiting to be sent: {waiting}")
    return ok


def main():
    parser = argparse.ArgumentParser(description="Track new AI model releases")
    parser.add_argument("--list", type=int, nargs="?", const=5, metavar="COUNT", help="show the newest models of each company (default: 5)")
    parser.add_argument("--check", action="store_true", help="look for new models and save them")
    args = parser.parse_args()
    sys.stdout.reconfigure(errors="replace")
    if args.check:
        sys.exit(0 if check_models() else 1)
    if args.list is not None:
        sys.exit(0 if list_models(args.list) else 1)
    parser.print_help()


if __name__ == "__main__":
    main()
