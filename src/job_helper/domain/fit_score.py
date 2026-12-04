import math
from fractions import Fraction

from job_helper.domain.company_peek import CompanyPeek
from job_helper.domain.criteria import Criteria, Scoring, Wants
from job_helper.domain.job_offer import JobOffer
from job_helper.domain.model import DomainModel
from job_helper.domain.profile_terms import ProfileTerms
from job_helper.domain.seniority import Seniority
from job_helper.domain.text_match import contains_term
from job_helper.domain.trust import TrustCue, VisibleTrust
from job_helper.domain.work_mode import WorkMode

_FULL = 100
_HALF = Fraction(1, 2)
_UNKNOWN = 50
_DOMINATED_WEIGHT = Fraction(1)
_LEARNING_WEIGHT = Fraction(7, 10)

_WORK_MODE_SCORES = {
    WorkMode.REMOTE: 100,
    WorkMode.HYBRID: 50,
    WorkMode.ONSITE: 0,
    WorkMode.UNKNOWN: _UNKNOWN,
}

_SENIORITY_WORDS: dict[Seniority, tuple[str, ...]] = {
    Seniority.INTERN: ("intern", "internship", "becario"),
    Seniority.JUNIOR: ("junior", "jr"),
    Seniority.MID: ("semi-senior", "mid-level", "mid"),
    Seniority.SENIOR: ("senior", "sr"),
    Seniority.STAFF: ("staff",),
    Seniority.PRINCIPAL: ("principal",),
}


class FitBreakdown(DomainModel):
    stack: int
    seniority: int
    work_mode: int
    salary: int
    trust: int
    headcount: int
    total: int
    why: str = ""


def clamp_score(value: int) -> int:
    return max(0, min(100, value))


def score_offer(offer: JobOffer, terms: ProfileTerms, criteria: Criteria) -> FitBreakdown:
    stack, matched = _stack_score(offer, terms)
    raw = FitBreakdown(
        stack=stack,
        seniority=_seniority_score(offer, criteria.wants.seniority),
        work_mode=_work_mode_score(offer, criteria.wants),
        salary=_salary_score(offer, criteria),
        trust=_trust_score(offer, criteria.wants),
        headcount=_headcount_score(offer, criteria),
        total=0,
        why=_why(matched),
    )
    return apply_fit_rules(raw, offer, criteria)


def apply_fit_rules(
    raw: FitBreakdown,
    offer: JobOffer,
    criteria: Criteria,
) -> FitBreakdown:
    salary = raw.salary
    if offer.pay is None and criteria.rules.missing_salary_is_neutral:
        salary = 100
    headcount = raw.headcount
    if offer.headcount is None and criteria.rules.missing_headcount_is_neutral:
        headcount = 100
    trust = raw.trust
    if not offer.trust.any_visible():
        if offer.company_peek is CompanyPeek.OPENED:
            trust = 0
        elif offer.company_peek is CompanyPeek.SKIPPED_NO_BUDGET:
            trust = 50
    adjusted = FitBreakdown(
        stack=clamp_score(raw.stack),
        seniority=clamp_score(raw.seniority),
        work_mode=clamp_score(raw.work_mode),
        salary=clamp_score(salary),
        trust=clamp_score(trust),
        headcount=clamp_score(headcount),
        total=0,
        why=raw.why,
    )
    return adjusted.model_copy(update={"total": weighted_total(adjusted, criteria.scoring)})


def weighted_total(breakdown: FitBreakdown, scoring: Scoring) -> int:
    points = (
        breakdown.stack * scoring.stack
        + breakdown.seniority * scoring.seniority
        + breakdown.work_mode * scoring.work_mode
        + breakdown.salary * scoring.salary
        + breakdown.trust * scoring.trust
        + breakdown.headcount * scoring.headcount
    )
    return _round_half_up(Fraction(points, 100))


def _round_half_up(value: Fraction) -> int:
    return math.floor(value + _HALF)


def _stack_score(offer: JobOffer, terms: ProfileTerms) -> tuple[int, tuple[str, ...]]:
    text = f"{offer.title}\n{offer.description or ''}"
    weighted = [(term, _DOMINATED_WEIGHT) for term in terms.dominated] + [
        (term, _LEARNING_WEIGHT) for term in terms.learning
    ]
    total = sum((weight for _, weight in weighted), Fraction(0))
    if total == 0:
        return 0, ()
    matched = tuple(term for term, _weight in weighted if contains_term(text, term))
    found = sum(
        (weight for term, weight in weighted if contains_term(text, term)),
        Fraction(0),
    )
    return _round_half_up(_FULL * found / total), matched


def _seniority_score(offer: JobOffer, desired: Seniority) -> int:
    levels: set[Seniority] = set()
    if offer.seniority is not Seniority.UNKNOWN:
        levels.add(offer.seniority)
    levels.update(_levels_in(offer.title))
    if not levels:
        return _UNKNOWN
    return _FULL if desired in levels else 0


def _levels_in(text: str) -> set[Seniority]:
    return {
        level
        for level, words in _SENIORITY_WORDS.items()
        if any(contains_term(text, word) for word in words)
    }


def _work_mode_score(offer: JobOffer, wants: Wants) -> int:
    modality_half = _WORK_MODE_SCORES[offer.work_mode]
    location_half = 0
    if offer.location and any(contains_term(offer.location, place) for place in wants.locations):
        location_half = _FULL
    return _round_half_up(Fraction(modality_half + location_half, 2))


def _salary_score(offer: JobOffer, criteria: Criteria) -> int:
    value: int | None = None
    if offer.pay is not None:
        value = offer.pay.maximum if offer.pay.maximum is not None else offer.pay.minimum
    if value is None:
        return _FULL if criteria.rules.missing_salary_is_neutral else 0
    wanted = criteria.wants.salary
    if value < wanted.minimum:
        return 0
    if value >= wanted.desired:
        return _FULL
    span = wanted.desired - wanted.minimum
    if span <= 0:
        return _FULL
    return _round_half_up(Fraction(_FULL * (value - wanted.minimum), span))


def _trust_score(offer: JobOffer, wants: Wants) -> int:
    configured = wants.trust_cues
    if not configured:
        return 0
    held = sum(1 for cue in configured if _cue_holds(cue, offer.trust))
    return _round_half_up(Fraction(_FULL * held, len(configured)))


def _cue_holds(cue: TrustCue, trust: VisibleTrust) -> bool:
    if cue is TrustCue.PAGE_VERIFIED:
        return trust.page_verified
    if cue is TrustCue.HEADCOUNT_VISIBLE:
        return trust.headcount_visible
    if cue is TrustCue.FOUNDING_YEAR:
        return trust.founding_year is not None
    if cue is TrustCue.STAFFING_AGENCY:
        return trust.staffing_agency
    if cue is TrustCue.REPOSTED:
        return trust.reposted
    if cue is TrustCue.NOT_STAFFING_AGENCY:
        return not trust.staffing_agency
    if cue is TrustCue.NOT_REPOSTED:
        return not trust.reposted
    return False


def _headcount_score(offer: JobOffer, criteria: Criteria) -> int:
    if offer.headcount is None:
        return _FULL if criteria.rules.missing_headcount_is_neutral else 0
    low = offer.headcount.minimum
    high = offer.headcount.maximum
    if any(
        size.minimum <= low and high <= size.maximum for size in criteria.wants.company_headcount
    ):
        return _FULL
    return 0


def _why(matched: tuple[str, ...]) -> str:
    if not matched:
        return "sin coincidencias de stack"
    return "coinciden: " + ", ".join(matched)
