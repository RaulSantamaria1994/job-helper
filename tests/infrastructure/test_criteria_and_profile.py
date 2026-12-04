from pathlib import Path

from job_helper.infrastructure.storage.criteria import load_criteria
from job_helper.infrastructure.storage.profile import (
    FileProfileSource,
    ProfileLoadError,
)


def test_example_yaml_loads_and_weights_sum_100(tmp_path: Path) -> None:
    source = Path("criteria.example.yaml")
    copied = tmp_path / "criteria.yaml"
    copied.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
    criteria = load_criteria(copied)
    scoring = criteria.scoring
    assert (
        scoring.stack
        + scoring.seniority
        + scoring.work_mode
        + scoring.salary
        + scoring.trust
        + scoring.headcount
        == 100
    )
    assert criteria.wants.seniority.value == "mid"
    assert criteria.caps.min_fit == 63


def test_empty_profile_fails(tmp_path: Path) -> None:
    path = tmp_path / "profile.md"
    path.write_text("   ", encoding="utf-8")
    try:
        FileProfileSource(path).load()
        raise AssertionError("expected ProfileLoadError")
    except ProfileLoadError:
        pass


def test_example_profile_loads() -> None:
    text = FileProfileSource(Path("profile.example.md")).load()
    assert "Clara Montes" in text
