from datetime import UTC, datetime
from pathlib import Path

from job_helper.application.run_log_writer import PageVisit, RunLogEntry
from job_helper.domain.risk_signal import RiskSignal
from job_helper.infrastructure.storage.run_block import FileRunBlocker
from job_helper.infrastructure.storage.run_log import JsonRunLog


def test_block_file_exists_until_deleted(tmp_path: Path) -> None:
    path = tmp_path / "run-block"
    blocker = FileRunBlocker(path)
    assert not blocker.blocked()
    blocker.block(RiskSignal.CAPTCHA, datetime(2026, 12, 4, tzinfo=UTC))
    assert blocker.blocked()
    path.unlink()
    assert not blocker.blocked()


def test_run_log_appends_one_json_line(tmp_path: Path) -> None:
    path = tmp_path / "runs.jsonl"
    log = JsonRunLog(path)
    now = datetime(2026, 12, 4, tzinfo=UTC)
    log.write(
        RunLogEntry(
            started_at=now,
            finished_at=now,
            pages=(PageVisit(url="https://www.linkedin.com/jobs/search/", visited_at=now),),
            max_searches=2,
            max_offers_opened=8,
            max_company_pages=2,
            signal=None,
            result="completed",
        )
    )
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    assert "completed" in lines[0]
    assert "li_at" not in lines[0]
