from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True, slots=True)
class OfferMemory:
    linkedin_id: str
    title: str
    company: str
    url: str
    description: str | None
    total: int


@runtime_checkable
class SemanticMemory(Protocol):
    def remember_profile(self, text: str) -> None: ...

    def remember_offer(self, record: OfferMemory) -> None: ...
