import re
from collections.abc import Callable
from typing import Any

from job_helper.application.browser_session import BrowserSessionError
from job_helper.application.run_brake import RunBrake
from job_helper.domain.company_page import extract_company_page
from job_helper.domain.company_peek import CompanyPeek
from job_helper.domain.criteria import Criteria, Query
from job_helper.domain.deduplication import deduplicate_offers
from job_helper.domain.exclusion import exclude_offer
from job_helper.domain.human_pacer import (
    between_steps_delay,
    reading_delay,
    startup_delay,
)
from job_helper.domain.job_card import extract_job_cards
from job_helper.domain.job_offer import JobOffer
from job_helper.domain.keystroke import keystroke_delays
from job_helper.domain.offer_detail import extract_offer_detail
from job_helper.domain.peek_policy import (
    apply_company_page,
    apply_detail,
    decide_company_peek,
)
from job_helper.domain.posted import PostedWindow
from job_helper.domain.volume_budget import VolumeBudget, clip_budget
from job_helper.domain.work_mode import WorkMode
from job_helper.infrastructure.browser.sleep import sleep as real_sleep

JOBS_HOME = "https://www.linkedin.com/jobs/search/"
# Buscador nuevo: un solo cuadro en lenguaje natural ("Describe el empleo que te gustaría").
SEMANTIC_SEARCH_SELECTORS = (
    "input[data-testid='typeahead-input']",
    "input[componentkey='semanticSearchBox']",
)
WORK_MODE_WORDS = {
    WorkMode.HYBRID: "híbrido",
    WorkMode.REMOTE: "en remoto",
    WorkMode.ONSITE: "presencial",
}
POSTED_WORDS = {
    PostedWindow.LAST_24H: "publicado en las últimas 24 horas",
    PostedWindow.LAST_WEEK: "publicado en la última semana",
}
KEYWORD_SELECTORS = (
    "input[aria-label*='title' i]",
    "input[aria-label*='cargo' i]",
    "input[aria-label*='keywords' i]",
    "input[placeholder*='title' i]",
    "input[placeholder*='Cargo' i]",
)
LOCATION_SELECTORS = (
    "input[aria-label*='location' i]",
    "input[aria-label*='ubicación' i]",
    "input[aria-label*='ubicacion' i]",
    "input[placeholder*='City' i]",
    "input[placeholder*='Ciudad' i]",
)


def describe_query(query: Query) -> str:
    parts = [query.keywords]
    if query.locations:
        parts[0] += " en " + " o ".join(query.locations)
    modes = [WORK_MODE_WORDS[mode] for mode in query.work_modes if mode in WORK_MODE_WORDS]
    if modes:
        parts.append(" o ".join(modes))
    if query.posted in POSTED_WORDS:
        parts.append(POSTED_WORDS[query.posted])
    return ", ".join(parts)


class LinkedInJobSearch:
    def __init__(
        self,
        page: Any,
        sleeper: Callable[[float], None] = real_sleep,
        scroll_steps: int = 3,
        scroll_pixels: int = 800,
    ) -> None:
        self._page = page
        self._sleep = sleeper
        self._scroll_steps = scroll_steps
        self._scroll_pixels = scroll_pixels

    def _visible_text(self) -> str:
        return self._page.locator("body").inner_text()

    def collect_cards(self, query: Query, brake: RunBrake) -> tuple[JobOffer, ...]:
        self._page.goto(JOBS_HOME, wait_until="load")
        brake.observe(url=self._page.url, title=self._page.title())
        self._sleep(startup_delay())
        if self._type_into(SEMANTIC_SEARCH_SELECTORS, describe_query(query)):
            # Ubicación, modalidad y fecha ya van en el texto: no hay filtros que pulsar.
            self._page.keyboard.press("Enter")
            self._sleep(between_steps_delay())
        elif self._type_into(KEYWORD_SELECTORS, query.keywords):
            location = " ".join(query.locations)
            if location:
                self._type_into(LOCATION_SELECTORS, location)
            self._page.keyboard.press("Enter")
            self._sleep(between_steps_delay())
            self._apply_search_filters(query)
        else:
            raise BrowserSessionError(
                "No encuentro el cuadro de búsqueda de empleos de LinkedIn.",
                hint="LinkedIn ha podido cambiar la página; revisa los selectores.",
            )
        self._sleep(between_steps_delay())
        for _ in range(self._scroll_steps):
            self._page.evaluate(f"window.scrollBy(0, {self._scroll_pixels})")
            self._sleep(between_steps_delay())
        self._sleep(reading_delay(self._visible_text()))
        html = self._page.content()
        return extract_job_cards(html)

    def open_offer(self, card: JobOffer, brake: RunBrake) -> JobOffer:
        self._page.goto(card.url, wait_until="load")
        brake.observe(url=self._page.url, title=self._page.title())
        self._sleep(reading_delay(self._visible_text()))
        html = self._page.content()
        return apply_detail(card, extract_offer_detail(html))

    def open_company_page(self, offer: JobOffer, brake: RunBrake) -> JobOffer:
        if not offer.company_url:
            return offer
        self._page.goto(offer.company_url, wait_until="load")
        brake.observe(url=self._page.url, title=self._page.title())
        self._sleep(reading_delay(self._visible_text()))
        html = self._page.content()
        return apply_company_page(offer, extract_company_page(html))

    def collect_offers(
        self,
        queries: tuple[Query, ...],
        *,
        criteria: Criteria,
        seen_ids: set[str],
        brake: RunBrake,
        budget: VolumeBudget,
    ) -> tuple[tuple[JobOffer, ...], VolumeBudget]:
        budget = clip_budget(budget)
        kept: list[JobOffer] = []
        for query in queries:
            if budget.search_limit_reached():
                break
            cards = self.collect_cards(query, brake)
            budget = budget.record_search().record_cards_seen(len(cards))
            fresh = deduplicate_offers(cards, seen_ids)
            for card in fresh:
                if budget.offer_limit_reached():
                    break
                if exclude_offer(card, criteria).discarded:
                    continue
                opened = self.open_offer(card, brake)
                budget = budget.record_offer_opened()
                if exclude_offer(opened, criteria).discarded:
                    continue
                peek = decide_company_peek(opened, criteria, budget)
                opened = opened.model_copy(update={"company_peek": peek})
                if peek is CompanyPeek.OPENED:
                    opened = self.open_company_page(opened, brake)
                    budget = budget.record_company_page()
                kept.append(opened)
        return tuple(kept), budget

    def _type_into(self, selectors: tuple[str, ...], text: str) -> bool:
        locator = None
        for selector in selectors:
            candidate = self._page.locator(selector)
            if candidate.count() > 0:
                locator = candidate.first
                break
        if locator is None:
            return False
        locator.click()
        self._page.keyboard.press("Control+a")
        self._page.keyboard.press("Backspace")
        for char, delay in zip(text, keystroke_delays(text), strict=True):
            self._page.keyboard.type(char)
            self._sleep(delay)
        return True

    def _apply_search_filters(self, query: Query) -> None:
        if WorkMode.REMOTE in query.work_modes:
            self._click_named(("Remote", "Remoto", "En remoto"))
        if WorkMode.HYBRID in query.work_modes:
            self._click_named(("Hybrid", "Híbrido", "Hibrido"))
        if query.posted is PostedWindow.LAST_24H:
            self._click_named(
                ("Past 24 hours", "Last 24 hours", "Últimas 24 h", "Últimas 24 horas")
            )

    def _click_named(self, names: tuple[str, ...]) -> None:
        for name in names:
            pattern = re.compile(re.escape(name), re.IGNORECASE)
            locators: list[Any] = []
            try:
                locators.append(self._page.get_by_role("button", name=pattern))
            except AttributeError:
                pass
            try:
                locators.append(self._page.get_by_text(pattern))
            except AttributeError:
                pass
            for locator in locators:
                try:
                    if locator.count() > 0:
                        locator.first.click()
                        return
                except Exception:
                    continue
