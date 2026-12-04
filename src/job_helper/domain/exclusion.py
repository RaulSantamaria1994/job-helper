from job_helper.domain.criteria import Criteria, Wants
from job_helper.domain.job_offer import JobOffer
from job_helper.domain.languages import mentions_unaccepted_language
from job_helper.domain.model import DomainModel
from job_helper.domain.seniority import Seniority
from job_helper.domain.text_match import contains_term
from job_helper.domain.work_mode import WorkMode


class ExclusionDecision(DomainModel):
    discarded: bool
    rule: str = ""


def exclude_offer(offer: JobOffer, criteria: Criteria) -> ExclusionDecision:
    filters = criteria.hard_filters
    if _any_term(offer.title, filters.title):
        return ExclusionDecision(discarded=True, rule="title")
    if offer.description and _any_term(offer.description, filters.description):
        return ExclusionDecision(discarded=True, rule="description")
    haystack = " ".join(part for part in (offer.title, offer.description or "") if part)
    if _any_term(haystack, filters.techs):
        return ExclusionDecision(discarded=True, rule="techs")
    language_text = " ".join(part for part in (offer.title, offer.description or "") if part)
    if language_text and mentions_unaccepted_language(language_text, criteria.languages_ok):
        return ExclusionDecision(discarded=True, rule="language")
    if offer.seniority in filters.seniority or _seniority_in_title(offer.title, filters.seniority):
        return ExclusionDecision(discarded=True, rule="seniority")
    if _any_term(offer.company, filters.employers):
        return ExclusionDecision(discarded=True, rule="employers")
    if offer.industry and _any_term(offer.industry, filters.industries):
        return ExclusionDecision(discarded=True, rule="industries")
    if offer.contract_type and _any_term(offer.contract_type, filters.contracts):
        return ExclusionDecision(discarded=True, rule="contracts")
    if _onsite_without_preferred_city(offer, criteria.wants):
        return ExclusionDecision(discarded=True, rule="work_mode")
    if _pay_ceiling_below_minimum(offer, criteria.wants):
        return ExclusionDecision(discarded=True, rule="salary")
    return ExclusionDecision(discarded=False)


def _any_term(text: str, terms: tuple[str, ...]) -> bool:
    return any(contains_term(text, term) for term in terms)


def _seniority_in_title(title: str, blocked: tuple[Seniority, ...]) -> bool:
    return any(contains_term(title, level.value) for level in blocked)


def _onsite_without_preferred_city(offer: JobOffer, wants: Wants) -> bool:
    if offer.work_mode not in (WorkMode.ONSITE, WorkMode.HYBRID):
        return False
    location = offer.location or ""
    return not any(contains_term(location, place) for place in wants.locations)


def _pay_ceiling_below_minimum(offer: JobOffer, wants: Wants) -> bool:
    if offer.pay is None or offer.pay.maximum is None:
        return False
    return offer.pay.maximum < wants.salary.minimum
