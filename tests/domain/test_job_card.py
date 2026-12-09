from pathlib import Path

from job_helper.domain.job_card import extract_job_cards, linkedin_id_from_url

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def test_extracts_unique_cards_without_css_classes() -> None:
    html = (FIXTURES / "search_cards.html").read_text(encoding="utf-8")
    cards = extract_job_cards(html)
    assert [card.linkedin_id for card in cards] == ["90011", "90012"]
    first = cards[0]
    assert first.title == "Backend Python"
    assert first.company == "Ribera Software"
    assert first.location == "Murcia, España"
    assert first.url == "https://www.linkedin.com/jobs/view/90011"
    assert first.company_url == "https://www.linkedin.com/company/ribera-software"


def test_script_job_id_is_ignored() -> None:
    html = (FIXTURES / "search_cards.html").read_text(encoding="utf-8")
    cards = extract_job_cards(html)
    assert all(card.linkedin_id != "99999" for card in cards)


def test_id_from_url_rejects_javascript() -> None:
    assert linkedin_id_from_url("javascript:void(0)") is None
    assert linkedin_id_from_url("/jobs/view/42?ref=x") == "42"


def test_extracts_cards_from_semantic_search_layout() -> None:
    html = (FIXTURES / "search_results_semantic.html").read_text(encoding="utf-8")
    cards = extract_job_cards(html)
    assert [card.linkedin_id for card in cards] == ["71001", "71002"]
    first, second = cards
    assert first.title == "Ingeniera de IA con Python"
    assert first.company == "Duero Datos"
    assert first.location == "Valladolid y alrededores (Híbrido)"
    assert first.url == "https://www.linkedin.com/jobs/view/71001"
    assert second.title == "Backend Python FastAPI"
    assert second.company == "Meseta Cloud"
    assert second.location == "Madrid (En remoto)"
