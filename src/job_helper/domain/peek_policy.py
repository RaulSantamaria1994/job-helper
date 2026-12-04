from job_helper.domain.company_page import CompanyPage
from job_helper.domain.company_peek import CompanyPeek
from job_helper.domain.criteria import Criteria
from job_helper.domain.infer_fields import infer_offer_fields
from job_helper.domain.job_offer import JobOffer
from job_helper.domain.offer_detail import OfferDetail
from job_helper.domain.volume_budget import VolumeBudget


def apply_detail(offer: JobOffer, detail: OfferDetail) -> JobOffer:
    filled = offer.model_copy(
        update={
            "description": detail.description,
            "hiring_contact": detail.hiring_contact,
            "trust": detail.trust,
            "headcount": detail.headcount,
        }
    )
    return infer_offer_fields(filled)


def apply_company_page(offer: JobOffer, page: CompanyPage) -> JobOffer:
    return offer.model_copy(
        update={
            "trust": page.trust,
            "headcount": page.headcount or offer.headcount,
            "company_peek": CompanyPeek.OPENED,
        }
    )


def decide_company_peek(
    offer: JobOffer,
    criteria: Criteria,
    budget: VolumeBudget,
) -> CompanyPeek:
    has_signals = offer.trust.any_visible() or offer.headcount is not None
    if criteria.rules.skip_company_page_if_signals_present and has_signals:
        return CompanyPeek.NOT_NEEDED
    if not offer.company_url:
        return CompanyPeek.NO_COMPANY_URL
    if budget.company_limit_reached():
        return CompanyPeek.SKIPPED_NO_BUDGET
    return CompanyPeek.OPENED
