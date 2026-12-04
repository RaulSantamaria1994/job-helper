from pathlib import Path

from job_helper.domain.offer_state import OfferState
from job_helper.infrastructure.storage.offer_state import SqliteOfferStateStore


def test_sqlite_store_roundtrip(tmp_path: Path) -> None:
    store = SqliteOfferStateStore(tmp_path / "offer-state.sqlite")
    assert store.load_known_ids() == set()
    store.mark_state("42", OfferState.SEEN)
    assert store.load_known_ids() == {"42"}
