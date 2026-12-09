import re
from pathlib import Path

from job_helper.application.browser_session import BrowserSessionError
from job_helper.application.run_brake import build_run_brake
from job_helper.domain.company_peek import CompanyPeek
from job_helper.domain.criteria import Query
from job_helper.domain.human_pacer import MAX_READING_SECONDS
from job_helper.domain.posted import PostedWindow
from job_helper.domain.volume_budget import volume_budget
from job_helper.domain.work_mode import WorkMode
from job_helper.infrastructure.browser.linkedin_jobs import LinkedInJobSearch, describe_query
from tests.application.test_run_brake import MemoryBlocker, MemoryLog
from tests.domain.conftest import sample_criteria

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


class FakeKeyboard:
    def __init__(self, page: "FakePage") -> None:
        self._page = page

    def type(self, char: str) -> None:
        self._page.typed.append(char)

    def press(self, key: str) -> None:
        self._page.pressed.append(key)


class FakeLocator:
    def __init__(self, page: "FakePage") -> None:
        self._page = page
        self.first = self

    def count(self) -> int:
        return 1

    def click(self) -> None:
        self._page.clicks += 1

    def fill(self, value: str) -> None:
        self._page.filled.append(value)

    def inner_text(self) -> str:
        text = re.sub(
            r"<(script|style)[^>]*>.*?</\1>",
            " ",
            self._page._html,
            flags=re.IGNORECASE | re.DOTALL,
        )
        return " ".join(re.sub(r"<[^>]+>", " ", text).split())


class FakePage:
    def __init__(self, html_by_url: dict[str, str]) -> None:
        self.html_by_url = html_by_url
        self.url = "https://www.linkedin.com/jobs/search/"
        self.typed: list[str] = []
        self.pressed: list[str] = []
        self.filled: list[str] = []
        self.accessible_names: list[str] = []
        self.gotos: list[str] = []
        self.clicks = 0
        self.keyboard = FakeKeyboard(self)
        self._html = next(iter(html_by_url.values()))

    def goto(self, url: str, wait_until: str = "load") -> None:
        del wait_until
        self.gotos.append(url)
        self.url = url
        for key, html in self.html_by_url.items():
            if key in url:
                self._html = html
                break

    def title(self) -> str:
        return "Empleos"

    def content(self) -> str:
        return self._html

    def locator(self, selector: str) -> FakeLocator:
        del selector
        return FakeLocator(self)

    def get_by_role(self, role: str, name=None, **kwargs) -> FakeLocator:
        del role, kwargs
        if name is not None:
            self.accessible_names.append(getattr(name, "pattern", str(name)))
        return FakeLocator(self)

    def get_by_text(self, text, **kwargs) -> FakeLocator:
        del kwargs
        self.accessible_names.append(getattr(text, "pattern", str(text)))
        return FakeLocator(self)

    def evaluate(self, script: str):
        del script
        return None


class LegacyPage(FakePage):
    """Página antigua de LinkedIn: campos de cargo y ubicación, sin cuadro semántico."""

    def locator(self, selector: str) -> FakeLocator:
        locator = FakeLocator(self)
        if "typeahead-input" in selector or "semanticSearchBox" in selector:
            locator.count = lambda: 0
        return locator


def test_reading_delay_uses_visible_text_not_html() -> None:
    html = f"<html><body><script>{'x' * 5000}</script><p>Hola</p></body></html>"
    page = FakePage({"jobs/search": html})
    sleeps: list[float] = []
    search = LinkedInJobSearch(page, sleeper=sleeps.append, scroll_steps=0)
    criteria = sample_criteria()
    brake = build_run_brake(MemoryBlocker(), MemoryLog())
    brake.start(limits=criteria.caps)
    search.collect_cards(criteria.queries[0], brake)
    assert max(sleeps) < MAX_READING_SECONDS


def test_collect_types_keywords_excludes_then_peeks_company(tmp_path: Path) -> None:
    del tmp_path
    cards = (FIXTURES / "search_cards.html").read_text(encoding="utf-8")
    empty = (FIXTURES / "offer_detail_empty_signals.html").read_text(encoding="utf-8")
    company = (FIXTURES / "company_page.html").read_text(encoding="utf-8")
    page = LegacyPage(
        {
            "jobs/search": cards,
            "jobs/view": empty,
            "/company/": company,
        }
    )
    sleeps: list[float] = []
    search = LinkedInJobSearch(page, sleeper=sleeps.append, scroll_steps=1)
    criteria = sample_criteria()
    brake = build_run_brake(MemoryBlocker(), MemoryLog())
    brake.start(limits=criteria.caps)
    offers, budget = search.collect_offers(
        criteria.queries[:1],
        criteria=criteria,
        seen_ids=set(),
        brake=brake,
        budget=volume_budget(criteria.caps),
    )
    assert "".join(page.typed).startswith("python fastapi")
    assert page.filled == []
    assert "Control+a" in page.pressed
    assert "Backspace" in page.pressed
    assert any("Remote" in name for name in page.accessible_names)
    assert any("24" in name for name in page.accessible_names)
    assert offers
    assert offers[0].company_peek is CompanyPeek.OPENED
    assert offers[0].trust.page_verified
    assert budget.company_pages == 2
    assert budget.offers_opened >= 1
    assert sleeps


class SemanticPage(FakePage):
    """Página nueva de LinkedIn: solo existe el cuadro de búsqueda semántica."""

    def __init__(self, html_by_url: dict[str, str]) -> None:
        super().__init__(html_by_url)
        self.selectors: list[str] = []

    def locator(self, selector: str) -> FakeLocator:
        self.selectors.append(selector)
        locator = FakeLocator(self)
        if "typeahead-input" not in selector and selector != "body":
            locator.count = lambda: 0
        return locator


def test_semantic_search_types_one_description_without_clicking_filters() -> None:
    cards = (FIXTURES / "search_results_semantic.html").read_text(encoding="utf-8")
    page = SemanticPage({"jobs/search": cards})
    search = LinkedInJobSearch(page, sleeper=lambda _: None, scroll_steps=0)
    criteria = sample_criteria()
    brake = build_run_brake(MemoryBlocker(), MemoryLog())
    brake.start(limits=criteria.caps)
    found = search.collect_cards(criteria.queries[0], brake)
    typed = "".join(page.typed)
    assert typed == describe_query(criteria.queries[0])
    assert page.accessible_names == []
    assert [card.linkedin_id for card in found] == ["71001", "71002"]


def test_describe_query_puts_location_mode_and_date_in_text() -> None:
    query = Query(
        keywords="ai engineer python",
        locations=("Valladolid", "Madrid"),
        work_modes=(WorkMode.HYBRID, WorkMode.REMOTE),
        posted=PostedWindow.LAST_WEEK,
    )
    assert describe_query(query) == (
        "ai engineer python en Valladolid o Madrid, híbrido o en remoto, "
        "publicado en la última semana"
    )


def test_missing_search_box_fails_loudly() -> None:
    page = SemanticPage({"jobs/search": "<html><body><p>Nada</p></body></html>"})
    page.locator = lambda selector: _empty_locator(page, selector)
    search = LinkedInJobSearch(page, sleeper=lambda _: None, scroll_steps=0)
    criteria = sample_criteria()
    brake = build_run_brake(MemoryBlocker(), MemoryLog())
    brake.start(limits=criteria.caps)
    try:
        search.collect_cards(criteria.queries[0], brake)
        raise AssertionError("expected BrowserSessionError")
    except BrowserSessionError as error:
        assert "cuadro de búsqueda" in str(error)
    assert page.typed == []


def _empty_locator(page: FakePage, selector: str) -> FakeLocator:
    locator = FakeLocator(page)
    if selector != "body":
        locator.count = lambda: 0
    return locator


def test_collect_offers_counts_cards_seen() -> None:
    cards = (FIXTURES / "search_results_semantic.html").read_text(encoding="utf-8")
    detail = (FIXTURES / "offer_detail_semantic.html").read_text(encoding="utf-8")
    page = SemanticPage({"jobs/search": cards, "jobs/view": detail})
    search = LinkedInJobSearch(page, sleeper=lambda _: None, scroll_steps=0)
    criteria = sample_criteria()
    brake = build_run_brake(MemoryBlocker(), MemoryLog())
    brake.start(limits=criteria.caps)
    _offers, budget = search.collect_offers(
        criteria.queries[:1],
        criteria=criteria,
        seen_ids={"71002"},
        brake=brake,
        budget=volume_budget(criteria.caps),
    )
    assert budget.cards_seen == 2
