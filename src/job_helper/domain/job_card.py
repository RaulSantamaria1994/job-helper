import re

from job_helper.domain.deduplication import deduplicate_offers
from job_helper.domain.job_offer import JobOffer
from job_helper.domain.visible_html import (
    CONTAINER_TAGS,
    HtmlNode,
    href_of,
    parse_tree,
    visible_text,
    walk,
)
from job_helper.domain.work_mode import WorkMode

JOBS_VIEW_RE = re.compile(r"/jobs/view/(\d+)")
LINKEDIN_JOBS_VIEW_URL = "https://www.linkedin.com/jobs/view/"


def linkedin_id_from_url(url: str | None) -> str | None:
    if not url:
        return None
    stripped = url.strip()
    if not stripped or stripped.startswith("#"):
        return None
    lowered = stripped.casefold()
    if lowered.startswith("javascript:") or lowered.startswith("mailto:"):
        return None
    match = JOBS_VIEW_RE.search(stripped)
    if not match:
        return None
    return match.group(1)


def jobs_view_url(linkedin_id: str) -> str:
    return f"{LINKEDIN_JOBS_VIEW_URL}{linkedin_id}"


CARD_COMPONENT_PREFIX = "job-card-component-ref-"


def extract_job_cards(html: str) -> tuple[JobOffer, ...]:
    semantic = _semantic_cards(html)
    if semantic:
        return semantic
    root = parse_tree(html)
    cards: list[JobOffer] = []
    for node in walk(root):
        href = href_of(node)
        found_id = linkedin_id_from_url(href)
        if found_id is None:
            continue
        container = _closest_container(node)
        if container is None:
            continue
        cards.append(_card_from(container, node, found_id))
    return deduplicate_offers(tuple(cards), set())


def _semantic_cards(html: str) -> tuple[JobOffer, ...]:
    # Buscador nuevo de LinkedIn: las tarjetas no enlazan a /jobs/view/; llevan el id en
    # componentkey y el título dentro de un span aria-hidden, que aquí sí se lee.
    root = parse_tree(html, keep_aria_hidden=True)
    cards: list[JobOffer] = []
    for node in walk(root):
        key = node.attrs.get("componentkey", "")
        if not key.startswith(CARD_COMPONENT_PREFIX):
            continue
        linkedin_id = key.removeprefix(CARD_COMPONENT_PREFIX)
        if not linkedin_id.isdigit():
            continue
        # Párrafos en orden: título, "Empresa | País", ubicación con modalidad, metadatos.
        paragraphs = [p for p in walk(node) if p.tag == "p" and visible_text(p).strip(" ·")]
        if not paragraphs:
            continue
        title = _shown_title(paragraphs[0])
        company = visible_text(paragraphs[1]).split(" | ")[0].strip() if len(paragraphs) > 1 else ""
        location = visible_text(paragraphs[2]) if len(paragraphs) > 2 else None
        cards.append(
            JobOffer(
                linkedin_id=linkedin_id,
                title=title,
                company=company,
                url=jobs_view_url(linkedin_id),
                work_mode=WorkMode.UNKNOWN,
                location=location,
                company_url=_company_href(node),
            )
        )
    return deduplicate_offers(tuple(cards), set())


def _shown_title(paragraph: HtmlNode) -> str:
    # El texto visible va en un span aria-hidden; el otro span es para lectores de
    # pantalla y añade "Seleccionado," o "(Empleo verificado)".
    for child in paragraph.children:
        if isinstance(child, HtmlNode) and child.attrs.get("aria-hidden", "") == "true":
            shown = visible_text(child)
            if shown:
                return shown
    return visible_text(paragraph)


def _closest_container(node: HtmlNode) -> HtmlNode | None:
    current = node.parent
    while current is not None:
        if current.tag in CONTAINER_TAGS:
            return current
        current = current.parent
    return None


def _card_from(container: HtmlNode, link: HtmlNode, linkedin_id: str) -> JobOffer:
    title = visible_text(link)
    chunks = _text_chunks(container)
    if not title:
        title = chunks[0] if chunks else ""
    outside = [chunk for chunk in chunks if chunk != title]
    company = outside[0] if outside else ""
    location = outside[1] if len(outside) > 1 else None
    return JobOffer(
        linkedin_id=linkedin_id,
        title=title,
        company=company,
        url=jobs_view_url(linkedin_id),
        work_mode=WorkMode.UNKNOWN,
        location=location,
        company_url=_company_href(container),
    )


def _text_chunks(node: HtmlNode) -> list[str]:
    chunks: list[str] = []
    _collect_chunks(node, chunks)
    return chunks


def _collect_chunks(node: HtmlNode, chunks: list[str]) -> None:
    for child in node.children:
        if isinstance(child, str):
            text = " ".join(child.split())
            if text:
                chunks.append(text)
        else:
            _collect_chunks(child, chunks)


def _company_href(node: HtmlNode) -> str | None:
    for child in walk(node):
        href = href_of(child)
        if not href or "/company/" not in href.casefold():
            continue
        path = href.split("?")[0]
        if path.startswith("/"):
            return f"https://www.linkedin.com{path}"
        return path
    return None
