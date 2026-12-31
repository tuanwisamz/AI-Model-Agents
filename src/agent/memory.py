"""Saved models (SQLite). Remembers which models we know and which alerts were sent."""
import sqlite3
from datetime import date, datetime, timezone
from pathlib import Path

from src.tools.common import Model

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "models.db"

TABLES = """
CREATE TABLE IF NOT EXISTS models (
    company    TEXT NOT NULL,
    model_id   TEXT NOT NULL,
    name       TEXT NOT NULL,
    released   TEXT NOT NULL,     -- 2026-12-21
    url        TEXT NOT NULL,
    preview    INTEGER NOT NULL,  -- 1 = preview
    text       TEXT NOT NULL,     -- release note, used for the summary
    first_seen TEXT NOT NULL,
    alerted_at TEXT,              -- empty = alert not sent yet
    PRIMARY KEY (company, model_id)
);
CREATE TABLE IF NOT EXISTS sources (
    company      TEXT PRIMARY KEY,
    failures     INTEGER NOT NULL DEFAULT 0,  -- failures in a row
    last_success TEXT,                        -- empty = never worked yet
    warned       INTEGER NOT NULL DEFAULT 0   -- 1 = user was told about the failures
);
"""

WARN_AFTER = 3  # failures in a row


class Memory:
    def __init__(self, path=DB_PATH):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(TABLES)
        # Databases made before warnings existed do not have this column
        if "warned" not in [row["name"] for row in self.db.execute("PRAGMA table_info(sources)")]:
            self.db.execute("ALTER TABLE sources ADD COLUMN warned INTEGER NOT NULL DEFAULT 0")

    def __enter__(self):
        return self

    def __exit__(self, *error):
        self.db.close()

    def is_first_check(self, company):
        row = self.db.execute("SELECT last_success FROM sources WHERE company = ?", (company,)).fetchone()
        return row is None or row["last_success"] is None

    def save(self, company, models):
        """Save a successful check. Return only the models we did not know."""
        now = _now()
        # On the first check every model is new to us, so mark them as already alerted
        alerted_at = now if self.is_first_check(company) else None
        new = []
        with self.db:  # save everything or nothing
            for model in models:
                result = self.db.execute(
                    "INSERT OR IGNORE INTO models VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (company, model.model_id, model.name, model.released.isoformat(), model.url, model.preview, model.text, now, alerted_at),
                )
                if result.rowcount == 1:
                    new.append(model)
            self.db.execute(
                """INSERT INTO sources (company, failures, last_success) VALUES (?, 0, ?)
                   ON CONFLICT (company) DO UPDATE SET failures = 0, warned = 0, last_success = excluded.last_success""",
                (company, now),
            )
        return new

    def save_failure(self, company):
        """Count a failed check. Return the failures in a row."""
        with self.db:
            self.db.execute(
                """INSERT INTO sources (company, failures) VALUES (?, 1)
                   ON CONFLICT (company) DO UPDATE SET failures = failures + 1""",
                (company,),
            )
        return self.db.execute("SELECT failures FROM sources WHERE company = ?", (company,)).fetchone()["failures"]

    def models(self, company):
        rows = self.db.execute("SELECT * FROM models WHERE company = ?", (company,))
        return [_to_model(row) for row in rows]

    def waiting_alerts(self):
        """Models whose alert was not sent yet, oldest first."""
        rows = self.db.execute("SELECT * FROM models WHERE alerted_at IS NULL ORDER BY released, company, model_id")
        return [_to_model(row) for row in rows]

    def mark_alerted(self, model):
        with self.db:
            self.db.execute(
                "UPDATE models SET alerted_at = ? WHERE company = ? AND model_id = ? AND alerted_at IS NULL",
                (_now(), model.company, model.model_id),
            )

    def waiting_warnings(self):
        """Companies that keep failing and the user was not told yet."""
        rows = self.db.execute("SELECT company FROM sources WHERE failures >= ? AND warned = 0", (WARN_AFTER,))
        return [row["company"] for row in rows]

    def mark_warned(self, company):
        with self.db:
            self.db.execute("UPDATE sources SET warned = 1 WHERE company = ?", (company,))


def _to_model(row):
    return Model(
        row["company"], row["model_id"], row["name"], date.fromisoformat(row["released"]), row["url"], bool(row["preview"]), row["text"]
    )


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
