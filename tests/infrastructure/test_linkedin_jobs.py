import re
from pathlib import Path

from job_helper.application.run_brake import build_run_brake
from job_helper.domain.company_peek import CompanyPeek
from job_helper.domain.human_pacer import MAX_READING_SECONDS
from job_helper.domain.volume_budget import volume_budget
from job_helper.infrastructure.browser.linkedin_jobs import LinkedInJobSearch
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
    page = FakePage(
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
