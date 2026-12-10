"""Raíz de composición: crea y conecta las dependencias concretas."""

from job_helper.application.build_daily_shortlist import BuildDailyShortlistCommand
from job_helper.bootstrap.application_documents import (
    build_tailor_cover_letter_service,
    build_tailor_cv_service,
    generate_tailored_cover_letters,
    generate_tailored_cvs,
)
from job_helper.bootstrap.daily_shortlist import (
    build_daily_shortlist_service,
    chrome_is_reachable,
    run_daily_shortlist,
)
from job_helper.bootstrap.offers import (
    build_list_offers_service,
    build_update_offer_states_service,
    list_offers,
    update_offer_states,
)
from job_helper.infrastructure.ai.semantic_memory import MemorySettings
from job_helper.infrastructure.browser.chrome_session import DEFAULT_CDP_URL

__all__ = [
    "BuildDailyShortlistCommand",
    "DEFAULT_CDP_URL",
    "MemorySettings",
    "build_daily_shortlist_service",
    "build_list_offers_service",
    "build_tailor_cover_letter_service",
    "build_tailor_cv_service",
    "build_update_offer_states_service",
    "chrome_is_reachable",
    "generate_tailored_cover_letters",
    "generate_tailored_cvs",
    "list_offers",
    "run_daily_shortlist",
    "update_offer_states",
]
