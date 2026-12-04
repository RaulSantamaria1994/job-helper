from datetime import datetime
from typing import Protocol, runtime_checkable

from job_helper.domain.risk_signal import RiskSignal


@runtime_checkable
class RunBlocker(Protocol):
    def blocked(self) -> bool: ...

    def block(self, signal: RiskSignal, when: datetime) -> None: ...
