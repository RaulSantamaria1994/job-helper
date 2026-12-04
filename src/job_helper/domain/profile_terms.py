import re

from job_helper.domain.model import DomainModel
from job_helper.domain.text_match import normalize

_DOMINATED_HEADING = normalize("Caja de herramientas")
_LEARNING_HEADING = normalize("En curso")
_HEADING_RE = re.compile(r"^\s*#{1,6}\s+(.*?)\s*#*\s*$")
_SEPARATOR_RE = re.compile(r",|\n|\s+y\s+", re.IGNORECASE)


class ProfileTerms(DomainModel):
    dominated: tuple[str, ...] = ()
    learning: tuple[str, ...] = ()


def parse_profile_terms(profile: str) -> ProfileTerms:
    bodies = _section_bodies(profile)
    return ProfileTerms(
        dominated=_split_terms(bodies.get(_DOMINATED_HEADING, [])),
        learning=_split_terms(bodies.get(_LEARNING_HEADING, [])),
    )


def _section_bodies(profile: str) -> dict[str, list[str]]:
    bodies: dict[str, list[str]] = {}
    current: str | None = None
    for line in profile.splitlines():
        heading = _HEADING_RE.match(line)
        if heading is not None:
            title = normalize(heading.group(1))
            current = title if title in (_DOMINATED_HEADING, _LEARNING_HEADING) else None
            if current is not None:
                bodies.setdefault(current, [])
            continue
        if current is not None:
            bodies[current].append(line)
    return bodies


def _split_terms(lines: list[str]) -> tuple[str, ...]:
    text = "\n".join(lines)
    terms: list[str] = []
    for part in _SEPARATOR_RE.split(text):
        term = part.strip().rstrip(".;").strip().lower()
        if term:
            terms.append(term)
    return tuple(terms)
