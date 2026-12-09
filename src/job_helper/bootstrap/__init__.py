"""Raíz de composición: crea y conecta las dependencias concretas."""

from job_helper.application.build_daily_shortlist import BuildDailyShortlistCommand
from job_helper.bootstrap.application_documents import (
    build_application_documents_service,
    generate_application_documents,
)
from job_helper.bootstrap.daily_shortlist import (
    build_daily_shortlist_service,
    chrome_is_reachable,
    run_daily_shortlist,
)
from job_helper.infrastructure.ai.semantic_memory import MemorySettings
from job_helper.infrastructure.browser.chrome_session import DEFAULT_CDP_URL

__all__ = [
    "BuildDailyShortlistCommand",
    "DEFAULT_CDP_URL",
    "MemorySettings",
    "build_application_documents_service",
    "build_daily_shortlist_service",
    "chrome_is_reachable",
    "generate_application_documents",
    "run_daily_shortlist",
]
