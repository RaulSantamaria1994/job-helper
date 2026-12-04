from typing import Protocol, runtime_checkable

from job_helper.domain.offer_state import OfferState


@runtime_checkable
class OfferStateStore(Protocol):
    def load_known_ids(self) -> set[str]: ...

    def mark_state(self, linkedin_id: str, state: OfferState) -> None: ...
