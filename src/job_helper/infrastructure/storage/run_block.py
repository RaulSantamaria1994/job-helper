import json
import os
from datetime import datetime
from pathlib import Path

from job_helper.domain.risk_signal import RiskSignal


class FileRunBlocker:
    def __init__(self, path: Path | None = None) -> None:
        self._path = path or Path("data") / "run-block"

    def blocked(self) -> bool:
        return os.path.lexists(self._path)

    def block(self, signal: RiskSignal, when: datetime) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(
            {"signal": signal.value, "blocked_at": when.isoformat()},
            ensure_ascii=False,
        )
        flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        fd = os.open(self._path, flags, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
