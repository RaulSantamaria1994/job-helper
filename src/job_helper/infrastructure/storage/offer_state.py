import sqlite3
from contextlib import closing
from pathlib import Path

from job_helper.domain.offer_state import OfferState


class SqliteOfferStateStore:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS offer_state (
                    linkedin_id TEXT PRIMARY KEY,
                    state TEXT NOT NULL
                )"""
            )

    def load_known_ids(self) -> set[str]:
        with closing(self._connect()) as connection:
            rows = connection.execute("SELECT linkedin_id FROM offer_state").fetchall()
        return {row[0] for row in rows}

    def mark_state(self, linkedin_id: str, state: OfferState) -> None:
        with closing(self._connect()) as connection:
            connection.execute(
                "INSERT OR REPLACE INTO offer_state(linkedin_id, state) VALUES (?, ?)",
                (linkedin_id, state.value),
            )

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._path)
        connection.isolation_level = None
        return connection
