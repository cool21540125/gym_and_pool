"""SQLite 時序儲存."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from core.base import Reading

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "gym.db"

_SCHEMA = """
CREATE TABLE IF NOT EXISTS observations (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    venue_name    TEXT    NOT NULL,
    venue_type    TEXT    NOT NULL,
    people_count  INTEGER NOT NULL,
    scraped_at    TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_obs_venue_time
    ON observations (venue_name, scraped_at);
"""


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(_SCHEMA)
    return conn


def save(readings: list[Reading]) -> None:
    """將一批觀測值寫入 DB, 共用同一個爬取時間戳."""
    if not readings:
        return
    scraped_at = datetime.now(timezone.utc).isoformat()
    conn = _connect()
    try:
        conn.executemany(
            "INSERT INTO observations "
            "(venue_name, venue_type, people_count, scraped_at) "
            "VALUES (?, ?, ?, ?)",
            [
                (r.venue_name, r.venue_type, r.people_count, scraped_at)
                for r in readings
            ],
        )
        conn.commit()
    finally:
        conn.close()
