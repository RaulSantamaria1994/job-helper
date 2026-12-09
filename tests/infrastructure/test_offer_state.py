import sqlite3
from pathlib import Path

from job_helper.domain.offer_state import OfferState, TrackedOffer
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


def test_save_offer_preserves_metadata_across_state_updates(tmp_path: Path) -> None:
    store = SqliteOfferStateStore(tmp_path / "offer-state.sqlite")
    offer = TrackedOffer(
        linkedin_id="100",
        state=OfferState.NEW,
        title="Backend Python",
        company="Almazara",
        url="https://www.linkedin.com/jobs/view/100",
        location="Murcia",
        description="FastAPI y PostgreSQL.",
        fit_score=84,
    )
    store.save_offer(offer)
    store.mark_state("100", OfferState.REJECTED)

    loaded = store.get_offer("100")
    assert loaded == offer.model_copy(update={"state": OfferState.REJECTED})
    assert store.list_offers() == (loaded,)


def test_promote_new_to_seen_leaves_rejected_untouched(tmp_path: Path) -> None:
    store = SqliteOfferStateStore(tmp_path / "offer-state.sqlite")
    store.save_offer(TrackedOffer(linkedin_id="1", state=OfferState.NEW, title="Nueva"))
    store.save_offer(TrackedOffer(linkedin_id="2", state=OfferState.REJECTED, title="Rechazada"))

    store.promote_new_to_seen()

    assert store.get_offer("1").state is OfferState.SEEN
    assert store.get_offer("2").state is OfferState.REJECTED


def test_migrates_legacy_two_column_database(tmp_path: Path) -> None:
    db_path = tmp_path / "offer-state.sqlite"
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            "CREATE TABLE offer_state (linkedin_id TEXT PRIMARY KEY, state TEXT NOT NULL)"
        )
        connection.execute("INSERT INTO offer_state(linkedin_id, state) VALUES ('42', 'seen')")

    store = SqliteOfferStateStore(db_path)
    loaded = store.get_offer("42")
    assert loaded == TrackedOffer(linkedin_id="42", state=OfferState.SEEN)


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
