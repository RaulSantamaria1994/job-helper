from job_helper.domain.fit_score import FitBreakdown
from job_helper.domain.job_offer import JobOffer
from job_helper.domain.model import DomainModel

SHORTLIST_SIZE = 5


class ScoredOffer(DomainModel):
    linkedin_id: str
    title: str
    company: str
    url: str
    location: str | None
    breakdown: FitBreakdown
    description: str | None = None
    trust_labels: tuple[str, ...]


class Shortlist(DomainModel):
    offers: tuple[ScoredOffer, ...]
    cards_seen: int = 0
    offers_opened: int = 0
    offers_evaluated: int = 0


def to_scored_offer(offer: JobOffer, breakdown: FitBreakdown) -> ScoredOffer:
    return ScoredOffer(
        linkedin_id=offer.linkedin_id,
        title=offer.title,
        company=offer.company,
        url=offer.url,
        location=offer.location,
        breakdown=breakdown,
        description=offer.description,
        trust_labels=offer.trust.labels(),
    )


def select_shortlist(
    scored: tuple[ScoredOffer, ...],
    *,
    min_fit: int,
    size: int = SHORTLIST_SIZE,
) -> Shortlist:
    eligible = [item for item in scored if item.breakdown.total >= min_fit]
    ordered = sorted(eligible, key=lambda item: item.breakdown.total, reverse=True)
    return Shortlist(offers=tuple(ordered[:size]))
