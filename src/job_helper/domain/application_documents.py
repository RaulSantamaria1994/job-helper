import re

from job_helper.domain.model import DomainModel
from job_helper.domain.shortlist import ScoredOffer
from job_helper.domain.text_match import contains_term
from job_helper.shared.errors import fail

_DIGITS = re.compile(r"\d+")
_WORD = re.compile(r"[^\W\d_][\w+#.\-]*")


class OfferBrief(DomainModel):
    """Lo que se cuenta de una oferta para adaptar el CV y la carta."""

    linkedin_id: str
    title: str
    company: str
    location: str | None = None
    description: str | None = None


def brief_from(offer: ScoredOffer) -> OfferBrief:
    if not _DIGITS.fullmatch(offer.linkedin_id):
        fail("offer_brief.linkedin_id", "not_digits")
    return OfferBrief(
        linkedin_id=offer.linkedin_id,
        title=offer.title,
        company=offer.company,
        location=offer.location,
        description=offer.description,
    )


def terms_not_in_template(*, template: str, tailored: str, offer: OfferBrief) -> tuple[str, ...]:
    """Nombres propios de la oferta que aparecen en el documento adaptado y no en el modelo.

    Es un aviso para revisar a mano, no una prueba: señala lo que pudo colarse desde la oferta.
    """
    source = f"{offer.title}\n{offer.description or ''}"
    found: list[str] = []
    seen: set[str] = set()
    for match in _WORD.finditer(source):
        word = match.group().rstrip(".-")
        key = word.casefold()
        if len(word) < 2 or key in seen or not _looks_like_a_name(word):
            continue
        seen.add(key)
        if contains_term(offer.company, word):
            continue
        if contains_term(tailored, word) and not contains_term(template, word):
            found.append(word)
    return tuple(found)


def _looks_like_a_name(word: str) -> bool:
    return (
        word[0].isupper()
        or any(char in word for char in "+#.")
        or any(char.isupper() for char in word[1:])
    )
