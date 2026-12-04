import sqlite3
from pathlib import Path

from job_helper.domain.offer_state import OfferState
from job_helper.infrastructure.storage.offer_state import SqliteOfferStateStore


class TrackedConnection:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection
        self.closed = False

    def execute(self, *args, **kwargs):
        return self._connection.execute(*args, **kwargs)

    def close(self) -> None:
        self.closed = True
        self._connection.close()


def test_sqlite_store_roundtrip(tmp_path: Path) -> None:
    store = SqliteOfferStateStore(tmp_path / "offer-state.sqlite")
    assert store.load_known_ids() == set()
    store.mark_state("42", OfferState.SEEN)
    assert store.load_known_ids() == {"42"}


def test_store_closes_every_connection(tmp_path: Path, monkeypatch) -> None:
    original = SqliteOfferStateStore._connect
    tracked: list[TrackedConnection] = []

    def connect(self) -> TrackedConnection:
        wrapper = TrackedConnection(original(self))
        tracked.append(wrapper)
        return wrapper

    monkeypatch.setattr(SqliteOfferStateStore, "_connect", connect)
    store = SqliteOfferStateStore(tmp_path / "offer-state.sqlite")
    store.mark_state("42", OfferState.SEEN)
    assert store.load_known_ids() == {"42"}
    assert len(tracked) == 3
    assert all(item.closed for item in tracked)
