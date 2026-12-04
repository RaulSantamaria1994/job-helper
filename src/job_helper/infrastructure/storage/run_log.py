import json
import os
from pathlib import Path

from job_helper.application.run_log_writer import RunLogEntry


class JsonRunLog:
    def __init__(self, path: Path | None = None) -> None:
        self._path = path or Path("data") / "runs.jsonl"

    def write(self, entry: RunLogEntry) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "started_at": entry.started_at.isoformat(),
            "finished_at": entry.finished_at.isoformat(),
            "pages": [
                {"url": page.url, "visited_at": page.visited_at.isoformat()} for page in entry.pages
            ],
            "max_searches": entry.max_searches,
            "max_offers_opened": entry.max_offers_opened,
            "max_company_pages": entry.max_company_pages,
            "signal": None if entry.signal is None else entry.signal.value,
            "result": entry.result,
        }
        line = json.dumps(payload, ensure_ascii=False) + "\n"
        flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        fd = os.open(self._path, flags, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as handle:
            handle.write(line)
