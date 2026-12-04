from pathlib import Path

from job_helper.domain.profile_terms import parse_profile_terms

EXAMPLE = Path("profile.example.md")


def test_example_profile_splits_toolbox_and_learning() -> None:
    terms = parse_profile_terms(EXAMPLE.read_text(encoding="utf-8"))
    assert "fastapi" in terms.dominated
    assert "python" in terms.dominated
    assert "kafka" in terms.learning


def test_missing_sections_yield_empty_terms() -> None:
    terms = parse_profile_terms("# Clara\n\nSin secciones de stack.\n")
    assert terms.dominated == ()
    assert terms.learning == ()
