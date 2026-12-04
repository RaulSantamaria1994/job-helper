from collections.abc import Callable
from datetime import UTC, datetime
from urllib.parse import urlsplit, urlunsplit

from job_helper.application.run_blocker import RunBlocker
from job_helper.application.run_log_writer import PageVisit, RunLogEntry, RunLogWriter
from job_helper.domain.criteria import Caps
from job_helper.domain.risk_signal import detect_risk
from job_helper.domain.volume_budget import (
    HARD_MAX_COMPANY_PAGES,
    HARD_MAX_OFFERS_OPENED,
    HARD_MAX_SEARCHES,
    clip_cap,
)


class RunBlockedError(Exception):
    def __init__(self) -> None:
        super().__init__("Hay un bloqueo de ejecución. Borra data/run-block a mano para reanudar.")


class RiskDetectedError(Exception):
    def __init__(self, signal) -> None:
        super().__init__("La ejecución se detuvo por una señal de riesgo.")
        self.signal = signal


def utc_now() -> datetime:
    return datetime.now(UTC)


class RunBrake:
    def __init__(
        self,
        blocker: RunBlocker,
        log: RunLogWriter,
        clock: Callable[[], datetime],
    ) -> None:
        self._blocker = blocker
        self._log = log
        self._clock = clock
        self._started_at: datetime | None = None
        self._pages: list[PageVisit] = []
        self._max_searches = 0
        self._max_offers_opened = 0
        self._max_company_pages = 0

    def start(self, *, limits: Caps) -> None:
        if self._blocker.blocked():
            raise RunBlockedError()
        self._started_at = self._clock()
        self._max_searches = clip_cap(limits.searches, HARD_MAX_SEARCHES)
        self._max_offers_opened = clip_cap(limits.offers_opened, HARD_MAX_OFFERS_OPENED)
        self._max_company_pages = clip_cap(limits.company_pages, HARD_MAX_COMPANY_PAGES)
        self._pages = []

    def observe(self, *, url: str, title: str) -> None:
        if self._started_at is None:
            raise RuntimeError("start() antes de observe()")
        parts = urlsplit(url)
        clean = urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))
        self._pages.append(PageVisit(url=clean, visited_at=self._clock()))
        signal = detect_risk(url=url, title=title)
        if signal is None:
            return
        when = self._clock()
        self._blocker.block(signal, when)
        self._log.write(
            RunLogEntry(
                started_at=self._started_at,
                finished_at=when,
                pages=tuple(self._pages),
                max_searches=self._max_searches,
                max_offers_opened=self._max_offers_opened,
                max_company_pages=self._max_company_pages,
                signal=signal,
                result="stopped_by_risk",
            )
        )
        raise RiskDetectedError(signal)

    def finish(self, *, result: str) -> None:
        if self._started_at is None:
            raise RuntimeError("start() antes de finish()")
        self._log.write(
            RunLogEntry(
                started_at=self._started_at,
                finished_at=self._clock(),
                pages=tuple(self._pages),
                max_searches=self._max_searches,
                max_offers_opened=self._max_offers_opened,
                max_company_pages=self._max_company_pages,
                signal=None,
                result=result,
            )
        )


def build_run_brake(
    blocker: RunBlocker,
    log: RunLogWriter,
    clock: Callable[[], datetime] = utc_now,
) -> RunBrake:
    return RunBrake(blocker, log, clock)
