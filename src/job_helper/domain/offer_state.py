from enum import StrEnum

from job_helper.domain.model import DomainModel


class OfferState(StrEnum):
    NEW = "new"
    SEEN = "seen"
    REJECTED = "rejected"


class TrackedOffer(DomainModel):
    """Estado y resumen de una oferta conocida en disco, sin contacto de contratación."""

    linkedin_id: str
    state: OfferState
    title: str | None = None
    company: str | None = None
    url: str | None = None
    location: str | None = None
    description: str | None = None
    fit_score: int | None = None


def sort_tracked_offers(offers: tuple[TrackedOffer, ...]) -> tuple[TrackedOffer, ...]:
    """Ordena ofertas poniendo primero las de mayor puntuación y luego las heredadas sin nota."""
    return tuple(
        sorted(
            offers,
            key=lambda item: (
                item.fit_score is None,
                -(item.fit_score or 0),
                item.linkedin_id,
            ),
        )
    )
