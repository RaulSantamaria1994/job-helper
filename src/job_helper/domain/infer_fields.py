import re

from job_helper.domain.job_offer import JobOffer
from job_helper.domain.pay import AnnualPay
from job_helper.domain.seniority import Seniority
from job_helper.domain.text_match import contains_term, normalize
from job_helper.domain.work_mode import WorkMode

_SENIORITY_TERMS: tuple[tuple[Seniority, tuple[str, ...]], ...] = (
    (Seniority.INTERN, ("intern", "internship", "becario", "beca")),
    (Seniority.PRINCIPAL, ("principal",)),
    (Seniority.STAFF, ("staff",)),
    (Seniority.JUNIOR, ("junior",)),
    (Seniority.MID, ("semi-senior", "semisenior", "mid-level", "mid")),
    (Seniority.SENIOR, ("senior",)),
)

_CONTRACT_TERMS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("internship", ("internship", "intern", "becario", "practicas", "beca")),
    ("freelance", ("freelance", "autonomo", "contractor")),
    ("indefinido", ("indefinido", "permanent")),
)

_HYBRID_TERMS = ("hybrid", "hibrido", "mixto")
_REMOTE_TERMS = ("remote", "remoto", "teletrabajo")
_ONSITE_TERMS = ("onsite", "on-site", "presencial")

_RANGE_K = re.compile(r"(\d{2,3})\s*k?\s*[–\-]\s*(\d{2,3})\s*k\b", re.I)
_SINGLE_K = re.compile(r"(\d{2,3})\s*k\b", re.I)
_RANGE_CURRENCY = re.compile(
    r"(?:€|eur|euros)?\s*(\d{1,3}(?:[.,]\d{3})+|\d{4,6})\s*[–\-]\s*"
    r"(\d{1,3}(?:[.,]\d{3})+|\d{4,6})\s*(?:€|eur|euros)",
    re.I,
)
_SINGLE_CURRENCY = re.compile(
    r"(?:€|eur|euros)\s*(\d{1,3}(?:[.,]\d{3})+|\d{4,6})"
    r"|(\d{1,3}(?:[.,]\d{3})+|\d{4,6})\s*(?:€|eur|euros)",
    re.I,
)
_MONTHLY_TERMS = ("/mes", "/month", "al mes", "por mes", "per month", "mensual", "monthly")


def infer_offer_fields(offer: JobOffer) -> JobOffer:
    haystack = " ".join(
        part for part in (offer.title, offer.location or "", offer.description or "") if part
    )
    updates: dict[str, object] = {}
    if offer.work_mode is WorkMode.UNKNOWN:
        mode = infer_work_mode(haystack)
        if mode is not WorkMode.UNKNOWN:
            updates["work_mode"] = mode
    if offer.seniority is Seniority.UNKNOWN:
        seniority = infer_seniority(offer.title)
        if seniority is Seniority.UNKNOWN:
            seniority = infer_seniority(haystack)
        if seniority is not Seniority.UNKNOWN:
            updates["seniority"] = seniority
    if offer.pay is None:
        pay = infer_pay(haystack)
        if pay is not None:
            updates["pay"] = pay
    if not offer.contract_type:
        contract = infer_contract(haystack)
        if contract:
            updates["contract_type"] = contract
    if not updates:
        return offer
    return offer.model_copy(update=updates)


def infer_work_mode(text: str) -> WorkMode:
    if _any_term(text, _HYBRID_TERMS):
        return WorkMode.HYBRID
    if _any_term(text, _REMOTE_TERMS):
        return WorkMode.REMOTE
    if _any_term(text, _ONSITE_TERMS):
        return WorkMode.ONSITE
    return WorkMode.UNKNOWN


def infer_seniority(text: str) -> Seniority:
    for seniority, terms in _SENIORITY_TERMS:
        if _any_term(text, terms):
            return seniority
    return Seniority.UNKNOWN


def infer_pay(text: str) -> AnnualPay | None:
    lowered = normalize(text)
    ranged_k = _RANGE_K.search(lowered)
    if ranged_k:
        factor = _period_factor(lowered, ranged_k)
        return AnnualPay(
            minimum=int(ranged_k.group(1)) * 1000 * factor,
            maximum=int(ranged_k.group(2)) * 1000 * factor,
        )
    ranged = _RANGE_CURRENCY.search(lowered)
    if ranged:
        factor = _period_factor(lowered, ranged)
        minimum = _to_annual(ranged.group(1))
        maximum = _to_annual(ranged.group(2))
        if minimum is None or maximum is None:
            return None
        return AnnualPay(minimum=minimum * factor, maximum=maximum * factor)
    single_k = _SINGLE_K.search(lowered)
    if single_k:
        amount = int(single_k.group(1)) * 1000 * _period_factor(lowered, single_k)
        return AnnualPay(minimum=amount, maximum=amount)
    single = _SINGLE_CURRENCY.search(lowered)
    if single:
        raw = single.group(1) or single.group(2)
        amount = _to_annual(raw)
        if amount is None:
            return None
        amount *= _period_factor(lowered, single)
        return AnnualPay(minimum=amount, maximum=amount)
    return None


def infer_contract(text: str) -> str | None:
    for label, terms in _CONTRACT_TERMS:
        if _any_term(text, terms):
            return label
    return None


def _any_term(text: str, terms: tuple[str, ...]) -> bool:
    return any(contains_term(text, term) for term in terms)


def _period_factor(lowered: str, match: re.Match[str]) -> int:
    before = lowered[max(0, match.start() - 20) : match.start()]
    after = lowered[match.end() : match.end() + 25]
    window = f"{before} {after}"
    return 12 if any(term in window for term in _MONTHLY_TERMS) else 1


def _to_annual(raw: str) -> int | None:
    compact = raw.replace(" ", "")
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", compact):
        return int(compact.replace(".", ""))
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+", compact):
        return int(compact.replace(",", ""))
    if compact.isdigit():
        value = int(compact)
        return value if value >= 1000 else None
    return None
