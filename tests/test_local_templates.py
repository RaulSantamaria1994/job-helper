from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_example_profile_uses_invented_person_and_sections() -> None:
    text = (ROOT / "profile.example.md").read_text(encoding="utf-8")
    for heading in (
        "## Resumen",
        "## Qué he construido",
        "## Caja de herramientas",
        "## En curso",
        "## Cómo quiero trabajar",
        "## Líneas rojas",
        "## Qué busco en una empresa",
    ):
        assert heading in text
    assert "Clara Montes" in text
    assert "Murcia" in text


def test_example_criteria_has_own_keys_and_weights() -> None:
    text = (ROOT / "criteria.example.yaml").read_text(encoding="utf-8")
    for key in (
        "queries:",
        "languages_ok:",
        "hard_filters:",
        "wants:",
        "scoring:",
        "caps:",
        "rules:",
    ):
        assert key in text
    assert "stack: 34" in text
    assert "seniority: 16" in text
    assert "work_mode: 18" in text
    assert "salary: 10" in text
    assert "trust: 14" in text
    assert "headcount: 8" in text
    assert "min_fit: 63" in text


def test_real_profile_and_criteria_are_gitignored() -> None:
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "profile.md" in ignore
    assert "criteria.yaml" in ignore
    assert "cv.md" in ignore
    assert "cover-letter.md" in ignore
    assert "data/" in ignore


def test_example_cv_and_cover_letter_use_the_invented_person() -> None:
    cv = (ROOT / "cv.example.md").read_text(encoding="utf-8")
    letter = (ROOT / "cover-letter.example.md").read_text(encoding="utf-8")
    assert "Clara Montes" in cv and "## Experiencia" in cv
    assert "@example.com" in cv
    assert "{empresa}" in letter and "{puesto}" in letter
