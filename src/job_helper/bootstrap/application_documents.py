from collections.abc import Sequence
from pathlib import Path

from job_helper.application._tailoring import TailoredDocument
from job_helper.application.tailor_cover_letter import (
    TailorCoverLetterCommand,
    tailor_cover_letter,
)
from job_helper.application.tailor_cv import TailorCvCommand, tailor_cv
from job_helper.domain.application_documents import normalize_offer_ids
from job_helper.domain.shortlist import Shortlist
from job_helper.infrastructure.ai.document_tailor import (
    OpenCodeDocumentTailor,
    build_opencode_client,
)
from job_helper.infrastructure.ai.semantic_memory import MemorySettings
from job_helper.infrastructure.storage.application_documents import FileApplicationStore
from job_helper.infrastructure.storage.offer_state import SqliteOfferStateStore
from job_helper.infrastructure.storage.template import FileTemplateSource


def build_tailor_cv_service(
    *,
    cv_path: Path,
    data_dir: Path,
    settings: MemorySettings,
    client=None,
):
    return tailor_cv(
        cv_template=FileTemplateSource(cv_path, label="el CV modelo"),
        tailor=OpenCodeDocumentTailor(
            client or build_opencode_client(settings),
            model=settings.chat_model,
        ),
        store=FileApplicationStore(data_dir / "applications"),
        states=SqliteOfferStateStore(data_dir / "offer-state.sqlite"),
    )


def generate_tailored_cvs(
    offer_ids: Sequence[str | int],
    *,
    cv_path: Path,
    data_dir: Path,
    shortlist: Shortlist | None = None,
    settings: MemorySettings | None = None,
) -> tuple[TailoredDocument, ...]:
    normalized = normalize_offer_ids(offer_ids)
    if not normalized:
        return ()
    service = build_tailor_cv_service(
        cv_path=cv_path,
        data_dir=data_dir,
        settings=settings or MemorySettings.from_env(),
    )
    return service(TailorCvCommand(offer_ids=normalized, shortlist=shortlist))


def build_tailor_cover_letter_service(
    *,
    cover_letter_path: Path,
    cv_path: Path,
    data_dir: Path,
    settings: MemorySettings,
    client=None,
):
    return tailor_cover_letter(
        cover_letter_template=FileTemplateSource(cover_letter_path, label="la cover letter modelo"),
        cv_template=FileTemplateSource(cv_path, label="el CV modelo"),
        tailor=OpenCodeDocumentTailor(
            client or build_opencode_client(settings),
            model=settings.chat_model,
        ),
        store=FileApplicationStore(data_dir / "applications"),
        states=SqliteOfferStateStore(data_dir / "offer-state.sqlite"),
    )


def generate_tailored_cover_letters(
    offer_ids: Sequence[str | int],
    *,
    cover_letter_path: Path,
    cv_path: Path,
    data_dir: Path,
    shortlist: Shortlist | None = None,
    settings: MemorySettings | None = None,
) -> tuple[TailoredDocument, ...]:
    normalized = normalize_offer_ids(offer_ids)
    if not normalized:
        return ()
    service = build_tailor_cover_letter_service(
        cover_letter_path=cover_letter_path,
        cv_path=cv_path,
        data_dir=data_dir,
        settings=settings or MemorySettings.from_env(),
    )
    return service(TailorCoverLetterCommand(offer_ids=normalized, shortlist=shortlist))
