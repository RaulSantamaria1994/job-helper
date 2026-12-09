import asyncio
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any
from urllib.request import urlopen

from job_helper.application.build_daily_shortlist import (
    BuildDailyShortlistCommand,
    build_daily_shortlist,
)
from job_helper.application.run_brake import build_run_brake
from job_helper.domain.shortlist import Shortlist
from job_helper.infrastructure.ai.semantic_memory import (
    Mem0SemanticMemory,
    MemorySettings,
    build_mem0_memory,
)
from job_helper.infrastructure.browser.chrome_session import (
    DEFAULT_CDP_URL,
    ChromeSession,
)
from job_helper.infrastructure.browser.linkedin_jobs import LinkedInJobSearch
from job_helper.infrastructure.storage.criteria import FileCriteriaSource
from job_helper.infrastructure.storage.offer_state import SqliteOfferStateStore
from job_helper.infrastructure.storage.profile import FileProfileSource
from job_helper.infrastructure.storage.run_block import FileRunBlocker
from job_helper.infrastructure.storage.run_log import JsonRunLog


def chrome_is_reachable(cdp_url: str = DEFAULT_CDP_URL) -> bool:
    version = cdp_url.rstrip("/") + "/json/version"
    try:
        with urlopen(version, timeout=2) as response:  # noqa: S310
            return 200 <= response.status < 300
    except OSError:
        return False


def build_daily_shortlist_service(
    *,
    page: Any,
    profile_path: Path,
    criteria_path: Path,
    data_dir: Path,
    memory: MemorySettings,
):
    blocker = FileRunBlocker(data_dir / "run-block")
    log = JsonRunLog(data_dir / "runs.jsonl")
    return build_daily_shortlist(
        profile=FileProfileSource(profile_path),
        criteria=FileCriteriaSource(criteria_path),
        offers=LinkedInJobSearch(page),
        states=SqliteOfferStateStore(data_dir / "offer-state.sqlite"),
        memory=Mem0SemanticMemory(
            build_mem0_memory(memory, history_db_path=data_dir / "mem0_history.db")
        ),
        new_brake=lambda: build_run_brake(blocker, log),
    )


def run_daily_shortlist(
    *,
    profile_path: Path,
    criteria_path: Path,
    data_dir: Path,
    cdp_url: str = DEFAULT_CDP_URL,
    memory: MemorySettings | None = None,
) -> Shortlist:
    arguments = dict(
        profile_path=profile_path,
        criteria_path=criteria_path,
        data_dir=data_dir,
        cdp_url=cdp_url,
        memory=memory,
    )
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return _run_daily_shortlist(**arguments)
    # Jupyter ejecuta las celdas dentro de un bucle asyncio y la API síncrona de
    # Playwright no arranca ahí: la ejecución entera va a un hilo sin bucle.
    with ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(_run_daily_shortlist, **arguments).result()


def _run_daily_shortlist(
    *,
    profile_path: Path,
    criteria_path: Path,
    data_dir: Path,
    cdp_url: str,
    memory: MemorySettings | None,
) -> Shortlist:
    memory_settings = memory or MemorySettings.from_env()
    session = ChromeSession(cdp_url)
    session.connect()
    try:
        daily = build_daily_shortlist_service(
            page=session.new_page(),
            profile_path=profile_path,
            criteria_path=criteria_path,
            data_dir=data_dir,
            memory=memory_settings,
        )
        return daily(BuildDailyShortlistCommand())
    finally:
        session.close()
