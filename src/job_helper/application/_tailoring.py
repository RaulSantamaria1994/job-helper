from collections.abc import Callable, Sequence
from dataclasses import dataclass

from job_helper.application.application_store import ApplicationStoreError
from job_helper.application.document_tailor import DocumentTailoringError
from job_helper.application.offer_state_store import OfferStateStore
from job_helper.domain.application_documents import (
    OfferBrief,
    brief_from,
    has_offer_detail,
    is_valid_linkedin_id,
    normalize_offer_ids,
)
from job_helper.domain.shortlist import ScoredOffer, Shortlist


@dataclass(frozen=True, slots=True)
class TailoredDocument:
    linkedin_id: str
    title: str
    company: str
    location: str | None = None
    terms_to_review: tuple[str, ...] = ()
    error: str | None = None


def run_tailoring_for_offers(
    *,
    offer_ids: Sequence[str | int],
    shortlist: Shortlist | None,
    states: OfferStateStore,
    tailor_one: Callable[[OfferBrief], tuple[str, tuple[str, ...]]],
    prepare: Callable[[], None] | None = None,
) -> tuple[TailoredDocument, ...]:
    """Ejecuta una operación de adaptación de documento para los IDs elegidos."""
    normalized = normalize_offer_ids(offer_ids)
    if not normalized:
        return ()
    if prepare is not None:
        prepare()

    by_id: dict[str, ScoredOffer] = (
        {item.linkedin_id: item for item in shortlist.offers} if shortlist is not None else {}
    )
    results: list[TailoredDocument] = []
    for linkedin_id in normalized:
        if not is_valid_linkedin_id(linkedin_id):
            results.append(
                TailoredDocument(
                    linkedin_id=linkedin_id,
                    title="",
                    company="",
                    error="El identificador de la oferta no es válido.",
                )
            )
            continue
        offer = by_id.get(linkedin_id) or states.get_offer(linkedin_id)
        if offer is None:
            results.append(
                TailoredDocument(
                    linkedin_id=linkedin_id,
                    title="",
                    company="",
                    error="No encuentro la oferta en la shortlist ni en el histórico local.",
                )
            )
            continue
        if not has_offer_detail(offer):
            results.append(
                TailoredDocument(
                    linkedin_id=linkedin_id,
                    title=offer.title or "",
                    company=offer.company or "",
                    error="La oferta no tiene detalle guardado; vuelve a recogerla o elige otra.",
                )
            )
            continue
        brief = brief_from(offer)
        try:
            location, review = tailor_one(brief)
        except (DocumentTailoringError, ApplicationStoreError) as error:
            results.append(
                TailoredDocument(
                    linkedin_id=brief.linkedin_id,
                    title=brief.title,
                    company=brief.company,
                    error=str(error),
                )
            )
            continue
        results.append(
            TailoredDocument(
                linkedin_id=brief.linkedin_id,
                title=brief.title,
                company=brief.company,
                location=location,
                terms_to_review=review,
            )
        )
    return tuple(results)
