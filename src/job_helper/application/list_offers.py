from dataclasses import dataclass

from job_helper.application.application_store import ApplicationStore
from job_helper.application.offer_state_store import OfferStateStore
from job_helper.domain.offer_state import OfferState, TrackedOffer, sort_tracked_offers

LINKEDIN_VIEW_URL = "https://www.linkedin.com/jobs/view/{linkedin_id}"


@dataclass(frozen=True, slots=True)
class ListOffersCommand:
    pass


@dataclass(frozen=True, slots=True)
class ListedOffer:
    linkedin_id: str
    state: OfferState
    title: str | None
    company: str | None
    url: str
    location: str | None
    fit_score: int | None
    has_cv: bool
    has_cover_letter: bool


@dataclass(frozen=True, slots=True)
class ListedOffers:
    new: tuple[ListedOffer, ...] = ()
    seen: tuple[ListedOffer, ...] = ()
    rejected: tuple[ListedOffer, ...] = ()


def list_offers(*, states: OfferStateStore, store: ApplicationStore):
    def execute(command: ListOffersCommand) -> ListedOffers:
        del command
        ordered = sort_tracked_offers(states.list_offers())
        grouped: dict[OfferState, list[ListedOffer]] = {
            OfferState.NEW: [],
            OfferState.SEEN: [],
            OfferState.REJECTED: [],
        }
        for offer in ordered:
            grouped[offer.state].append(_to_listed_offer(offer, store))
        return ListedOffers(
            new=tuple(grouped[OfferState.NEW]),
            seen=tuple(grouped[OfferState.SEEN]),
            rejected=tuple(grouped[OfferState.REJECTED]),
        )

    return execute


def _to_listed_offer(offer: TrackedOffer, store: ApplicationStore) -> ListedOffer:
    return ListedOffer(
        linkedin_id=offer.linkedin_id,
        state=offer.state,
        title=offer.title,
        company=offer.company,
        url=offer.url or LINKEDIN_VIEW_URL.format(linkedin_id=offer.linkedin_id),
        location=offer.location,
        fit_score=offer.fit_score,
        has_cv=store.has_cv(offer.linkedin_id),
        has_cover_letter=store.has_cover_letter(offer.linkedin_id),
    )
