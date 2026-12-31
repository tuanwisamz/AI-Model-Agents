"""Logs to the screen and to logs/agent.log. The bot token is always hidden."""
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_PATH = Path(__file__).resolve().parents[2] / "logs" / "agent.log"


class HideSecret(logging.Formatter):
    def __init__(self, layout, secret):
        super().__init__(layout)
        self.secret = secret

    def format(self, record):
        text = super().format(record)
        return text.replace(self.secret, "[hidden]") if self.secret else text


def setup_logs(secret="", path=LOG_PATH):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    # At most 3 files of 1 MB
    file = RotatingFileHandler(path, maxBytes=1_000_000, backupCount=2, encoding="utf-8")
    file.setFormatter(HideSecret("%(asctime)s %(levelname)s %(message)s", secret))
    screen = logging.StreamHandler(sys.stdout)
    screen.setFormatter(HideSecret("%(message)s", secret))
    logging.basicConfig(level=logging.INFO, handlers=[file, screen], force=True)
    # These log every request, and the address contains the bot token
    for name in ("httpx", "httpcore"):
        logging.getLogger(name).setLevel(logging.WARNING)
