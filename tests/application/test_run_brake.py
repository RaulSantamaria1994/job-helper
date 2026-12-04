from datetime import UTC, datetime

from job_helper.application.run_brake import (
    RiskDetectedError,
    RunBlockedError,
    build_run_brake,
)
from job_helper.application.run_log_writer import RunLogEntry
from job_helper.domain.risk_signal import RiskSignal
from tests.domain.conftest import sample_criteria


class MemoryBlocker:
    def __init__(self) -> None:
        self._blocked = False
        self.signal = None

    def blocked(self) -> bool:
        return self._blocked

    def block(self, signal: RiskSignal, when) -> None:
        del when
        self._blocked = True
        self.signal = signal


class MemoryLog:
    def __init__(self) -> None:
        self.entries: list[RunLogEntry] = []

    def write(self, entry: RunLogEntry) -> None:
        self.entries.append(entry)


def test_start_rejects_when_blocked() -> None:
    blocker = MemoryBlocker()
    blocker._blocked = True
    brake = build_run_brake(blocker, MemoryLog(), clock=lambda: datetime(2026, 12, 4, tzinfo=UTC))
    try:
        brake.start(limits=sample_criteria().caps)
        raise AssertionError("expected RunBlockedError")
    except RunBlockedError:
        pass


def test_observe_stops_on_captcha_and_writes_log() -> None:
    log = MemoryLog()
    brake = build_run_brake(MemoryBlocker(), log, clock=lambda: datetime(2026, 12, 4, tzinfo=UTC))
    brake.start(limits=sample_criteria().caps)
    try:
        brake.observe(url="https://www.linkedin.com/checkpoint/x?foo=1", title="Captcha")
        raise AssertionError("expected RiskDetectedError")
    except RiskDetectedError as error:
        assert error.signal is RiskSignal.CAPTCHA
    assert log.entries[0].result == "stopped_by_risk"
    assert log.entries[0].pages[0].url == "https://www.linkedin.com/checkpoint/x"
