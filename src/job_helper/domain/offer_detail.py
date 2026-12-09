import re

from job_helper.domain.headcount import HeadcountRange
from job_helper.domain.model import DomainModel
from job_helper.domain.text_match import normalize
from job_helper.domain.trust import VisibleTrust
from job_helper.domain.visible_html import (
    HtmlNode,
    heading_level,
    is_heading,
    parse_tree,
    visible_text,
    walk,
)

DESCRIPTION_HEADINGS = frozenset(
    {"descripcion", "acerca del empleo", "about the job", "job description"}
)
HIRING_HEADINGS = frozenset({"conoce al equipo de contratacion", "meet the hiring team"})


class OfferDetail(DomainModel):
    description: str | None = None
    hiring_contact: str | None = None
    trust: VisibleTrust = VisibleTrust()
    headcount: HeadcountRange | None = None


def extract_offer_detail(html: str) -> OfferDetail:
    root = parse_tree(html)
    nodes = list(walk(root))
    headings = [node for node in nodes if is_heading(node)]
    description = _section_between(nodes, headings, DESCRIPTION_HEADINGS)
    hiring_contact = _section_between(nodes, headings, HIRING_HEADINGS)
    body = visible_text(root)
    remainder = body
    for section in (description, hiring_contact):
        if section:
            remainder = remainder.replace(section, " ", 1)
    remainder = " ".join(remainder.split())
    return OfferDetail(
        description=description,
        hiring_contact=hiring_contact,
        trust=detect_visible_trust(remainder),
        headcount=detect_headcount(remainder),
    )


def detect_visible_trust(text: str) -> VisibleTrust:
    lowered = normalize(text)
    year_match = re.search(r"fun" + r"dada" + r"\s+en\s+(\d{4})", lowered) or re.search(
        r"founded in\s+(\d{4})", lowered
    )
    year = int(year_match.group(1)) if year_match else None
    headcount = detect_headcount(text)
    return VisibleTrust(
        page_verified=bool(re.search(r"\bverificada\b|\bverified\b", lowered)),
        headcount_visible=headcount is not None,
        founding_year=year,
        staffing_agency=bool(
            re.search(
                r"agencia de seleccion|consultora|staffing agency",
                lowered,
            )
        ),
        reposted=bool(re.search(r"\brepublicada\b|\breposted\b", lowered)),
    )


def detect_headcount(text: str) -> HeadcountRange | None:
    lowered = normalize(text)
    ranged = re.search(
        r"(\d+)\s*[–\-]\s*(\d+)\s+(?:empleados|employees)",
        lowered,
    )
    if ranged:
        return HeadcountRange(minimum=int(ranged.group(1)), maximum=int(ranged.group(2)))
    single = re.search(r"(\d+)\s+(?:empleados|employees)", lowered)
    if single:
        number = int(single.group(1))
        return HeadcountRange(minimum=number, maximum=number)
    return None


def _section_between(
    nodes: list[HtmlNode],
    headings: list[HtmlNode],
    names: frozenset[str],
) -> str | None:
    for index, heading in enumerate(headings):
        if normalize(visible_text(heading)) not in names:
            continue
        # Los subtítulos más profundos forman parte de la sección; solo la corta
        # el siguiente encabezado del mismo nivel o de uno superior.
        level = heading_level(heading) or 2
        stop = next(
            (
                candidate
                for candidate in headings[index + 1 :]
                if (heading_level(candidate) or 2) <= level
            ),
            None,
        )
        # El texto se recoge en orden de documento: las negritas y enlaces en línea
        # quedan en su sitio dentro de la frase.
        root = nodes[0]
        inside_heading = {id(node) for node in walk(heading)}
        capturing = False
        parts: list[str] = []
        for item, parent in _document_order(root):
            if item is heading:
                capturing = True
                continue
            if stop is not None and item is stop:
                break
            if capturing and isinstance(item, str) and id(parent) not in inside_heading:
                parts.append(item)
        text = " ".join(" ".join(parts).split())
        return text or None
    return None


def _document_order(node: HtmlNode):
    yield node, node.parent
    for child in node.children:
        if isinstance(child, str):
            yield child, node
        else:
            yield from _document_order(child)
