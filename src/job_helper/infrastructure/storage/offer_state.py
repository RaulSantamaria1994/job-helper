import sqlite3
from contextlib import closing
from pathlib import Path

from job_helper.domain.offer_state import OfferState, TrackedOffer

_EXTRA_COLUMNS: tuple[tuple[str, str], ...] = (
    ("title", "TEXT"),
    ("company", "TEXT"),
    ("url", "TEXT"),
    ("location", "TEXT"),
    ("description", "TEXT"),
    ("fit_score", "INTEGER"),
)
_SELECT_COLUMNS = "linkedin_id, state, title, company, url, location, description, fit_score"


class SqliteOfferStateStore:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS offer_state (
                    linkedin_id TEXT PRIMARY KEY,
                    state TEXT NOT NULL,
                    title TEXT,
                    company TEXT,
                    url TEXT,
                    location TEXT,
                    description TEXT,
                    fit_score INTEGER
                )"""
            )
            self._ensure_columns(connection)

    def load_known_ids(self) -> set[str]:
        with closing(self._connect()) as connection:
            rows = connection.execute("SELECT linkedin_id FROM offer_state").fetchall()
        return {row[0] for row in rows}

    def mark_state(self, linkedin_id: str, state: OfferState) -> None:
        with closing(self._connect()) as connection:
            connection.execute(
                """INSERT INTO offer_state(linkedin_id, state) VALUES (?, ?)
                ON CONFLICT(linkedin_id) DO UPDATE SET state = excluded.state""",
                (linkedin_id, state.value),
            )

    def save_offer(self, offer: TrackedOffer) -> None:
        with closing(self._connect()) as connection:
            connection.execute(
                """INSERT INTO offer_state(
                    linkedin_id, state, title, company, url, location, description, fit_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(linkedin_id) DO UPDATE SET
                    state = excluded.state,
                    title = COALESCE(excluded.title, offer_state.title),
                    company = COALESCE(excluded.company, offer_state.company),
                    url = COALESCE(excluded.url, offer_state.url),
                    location = COALESCE(excluded.location, offer_state.location),
                    description = COALESCE(excluded.description, offer_state.description),
                    fit_score = COALESCE(excluded.fit_score, offer_state.fit_score)""",
                (
                    offer.linkedin_id,
                    offer.state.value,
                    offer.title,
                    offer.company,
                    offer.url,
                    offer.location,
                    offer.description,
                    offer.fit_score,
                ),
            )

    def get_offer(self, linkedin_id: str) -> TrackedOffer | None:
        with closing(self._connect()) as connection:
            row = connection.execute(
                f"SELECT {_SELECT_COLUMNS} FROM offer_state WHERE linkedin_id = ?",
                (linkedin_id,),
            ).fetchone()
        return _row_to_offer(row) if row is not None else None

    def list_offers(self) -> tuple[TrackedOffer, ...]:
        with closing(self._connect()) as connection:
            rows = connection.execute(f"SELECT {_SELECT_COLUMNS} FROM offer_state").fetchall()
        return tuple(_row_to_offer(row) for row in rows)

    def promote_new_to_seen(self) -> None:
        with closing(self._connect()) as connection:
            connection.execute(
                "UPDATE offer_state SET state = ? WHERE state = ?",
                (OfferState.SEEN.value, OfferState.NEW.value),
            )

    def _ensure_columns(self, connection: sqlite3.Connection) -> None:
        existing = {
            row[1] for row in connection.execute("PRAGMA table_info(offer_state)").fetchall()
        }
        for name, column_type in _EXTRA_COLUMNS:
            if name not in existing:
                connection.execute(f"ALTER TABLE offer_state ADD COLUMN {name} {column_type}")

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._path)
        connection.isolation_level = None
        return connection


def _row_to_offer(row: tuple) -> TrackedOffer:
    return TrackedOffer(
        linkedin_id=row[0],
        state=OfferState(row[1]),
        title=row[2],
        company=row[3],
        url=row[4],
        location=row[5],
        description=row[6],
        fit_score=row[7],
    )
