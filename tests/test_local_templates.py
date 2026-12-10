import subprocess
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


_PERSONAL_PATHS = (".env", "profile.md", "criteria.yaml", "cv.md", "cover-letter.md", "data/")


def test_contributing_lists_the_local_exclusions_for_personal_files() -> None:
    guide = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
    block = guide.split("```gitignore", 1)[1].split("```", 1)[0]
    lines = {line.strip() for line in block.splitlines()}
    for path in _PERSONAL_PATHS:
        assert path in lines


def test_real_personal_files_are_not_tracked() -> None:
    tracked = subprocess.run(
        ["git", "ls-files", "--", *_PERSONAL_PATHS],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert tracked == ""


def test_example_cv_and_cover_letter_use_the_invented_person() -> None:
    cv = (ROOT / "cv.example.md").read_text(encoding="utf-8")
    letter = (ROOT / "cover-letter.example.md").read_text(encoding="utf-8")
    assert "Clara Montes" in cv and "## Experiencia" in cv
    assert "@example.com" in cv
    assert "{empresa}" in letter and "{puesto}" in letter
