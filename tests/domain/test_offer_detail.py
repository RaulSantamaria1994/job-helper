from pathlib import Path

from job_helper.domain.company_page import extract_company_page
from job_helper.domain.company_peek import CompanyPeek
from job_helper.domain.offer_detail import extract_offer_detail
from job_helper.domain.peek_policy import apply_detail, decide_company_peek
from job_helper.domain.volume_budget import volume_budget
from tests.domain.conftest import sample_criteria, sample_offer

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def test_detail_uses_headings_not_css() -> None:
    html = (FIXTURES / "offer_detail.html").read_text(encoding="utf-8")
    detail = extract_offer_detail(html)
    assert detail.description is not None
    assert "FastAPI" in detail.description
    assert detail.hiring_contact is not None
    assert "Iria Palomares" in detail.hiring_contact
    assert detail.trust.page_verified
    assert detail.headcount is not None
    assert detail.headcount.minimum == 80


def test_empty_signals_trigger_company_peek() -> None:
    html = (FIXTURES / "offer_detail_empty_signals.html").read_text(encoding="utf-8")
    detail = extract_offer_detail(html)
    offer = apply_detail(
        sample_offer(company_url="https://www.linkedin.com/company/almazara"),
        detail,
    )
    assert not offer.trust.any_visible()
    decision = decide_company_peek(offer, sample_criteria(), volume_budget(sample_criteria().caps))
    assert decision is CompanyPeek.OPENED


def test_company_page_reads_visible_signals() -> None:
    html = (FIXTURES / "company_page.html").read_text(encoding="utf-8")
    page = extract_company_page(html)
    assert page.trust.page_verified
    assert page.headcount is not None
    assert page.headcount.minimum == 120
    assert page.trust.founding_year == 2012
