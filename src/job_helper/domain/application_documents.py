import re
from collections.abc import Sequence

from job_helper.domain.model import DomainModel
from job_helper.domain.offer_state import TrackedOffer
from job_helper.domain.shortlist import ScoredOffer
from job_helper.domain.text_match import contains_term
from job_helper.shared.errors import fail

_DIGITS = re.compile(r"\d+")
_WORD = re.compile(r"[^\W\d_][\w+#.]*")


class OfferBrief(DomainModel):
    """Lo que se cuenta de una oferta para adaptar el CV y la carta."""

    linkedin_id: str
    title: str
    company: str
    location: str | None = None
    description: str | None = None


def normalize_offer_ids(offer_ids: Sequence[str | int]) -> tuple[str, ...]:
    """Normaliza una lista de IDs elegidos eliminando huecos y duplicados."""
    seen: set[str] = set()
    ordered: list[str] = []
    for raw in offer_ids:
        if isinstance(raw, bool):
            continue
        cleaned = str(raw).strip()
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        ordered.append(cleaned)
    return tuple(ordered)


def is_valid_linkedin_id(linkedin_id: str) -> bool:
    return bool(_DIGITS.fullmatch(linkedin_id))


def has_offer_detail(offer: ScoredOffer | TrackedOffer) -> bool:
    if isinstance(offer, ScoredOffer):
        return True
    return bool(offer.title and offer.company)


def brief_from(offer: ScoredOffer | TrackedOffer) -> OfferBrief:
    if not _DIGITS.fullmatch(offer.linkedin_id):
        fail("offer_brief.linkedin_id", "not_digits")
    return OfferBrief(
        linkedin_id=offer.linkedin_id,
        title=offer.title or "",
        company=offer.company or "",
        location=offer.location,
        description=offer.description,
    )


def terms_not_in_template(
    *,
    template: str,
    tailored: str,
    offer: OfferBrief,
    ignore_title: bool = False,
) -> tuple[str, ...]:
    """Nombres propios de la oferta que aparecen en el documento adaptado y no en el modelo.

    Es un aviso para revisar a mano, no una prueba: señala lo que pudo colarse desde la oferta.
    Con `ignore_title`, las palabras del puesto no cuentan: una carta lo nombra siempre.
    """
    found: list[str] = []
    for word in _offer_names(offer):
        if contains_term(offer.company, word):
            continue
        if ignore_title and contains_term(offer.title, word):
            continue
        if contains_term(tailored, word) and not contains_term(template, word):
            found.append(word)
    return tuple(found)


def _offer_names(offer: OfferBrief) -> tuple[str, ...]:
    names: dict[str, str] = {}
    for text in (offer.title, offer.description or ""):
        for match in _WORD.finditer(text):
            word = match.group().rstrip(".")
            key = word.casefold()
            if len(word) < 2 or key in names:
                continue
            if _looks_like_a_name(word, sentence_start=_starts_a_sentence(text, match.start())):
                names[key] = word
    return tuple(names.values())


def _starts_a_sentence(text: str, index: int) -> bool:
    before = text[:index].rstrip()
    return not before or before[-1] in ".!?:;\n-*•·|"


def _looks_like_a_name(word: str, *, sentence_start: bool) -> bool:
    if any(char in word for char in "+#.") or any(char.isupper() for char in word[1:]):
        return True
    return word[0].isupper() and not sentence_start
