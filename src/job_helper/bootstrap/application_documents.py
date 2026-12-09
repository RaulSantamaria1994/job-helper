from pathlib import Path

from job_helper.application.build_application_documents import (
    ApplicationDocuments,
    BuildApplicationDocumentsCommand,
    build_application_documents,
)
from job_helper.domain.shortlist import Shortlist
from job_helper.infrastructure.ai.document_tailor import (
    OpenCodeDocumentTailor,
    build_opencode_client,
)
from job_helper.infrastructure.ai.semantic_memory import MemorySettings
from job_helper.infrastructure.storage.application_documents import FileApplicationStore
from job_helper.infrastructure.storage.template import FileTemplateSource


def build_application_documents_service(
    *,
    cv_path: Path,
    cover_letter_path: Path,
    data_dir: Path,
    settings: MemorySettings,
    client=None,
):
    return build_application_documents(
        cv_template=FileTemplateSource(cv_path, label="el CV modelo"),
        cover_letter_template=FileTemplateSource(cover_letter_path, label="la cover letter modelo"),
        tailor=OpenCodeDocumentTailor(
            client or build_opencode_client(settings),
            model=settings.chat_model,
        ),
        store=FileApplicationStore(data_dir / "applications"),
    )


def generate_application_documents(
    shortlist: Shortlist,
    *,
    cv_path: Path,
    cover_letter_path: Path,
    data_dir: Path,
    settings: MemorySettings | None = None,
) -> tuple[ApplicationDocuments, ...]:
    service = build_application_documents_service(
        cv_path=cv_path,
        cover_letter_path=cover_letter_path,
        data_dir=data_dir,
        settings=settings or MemorySettings.from_env(),
    )
    return service(BuildApplicationDocumentsCommand(shortlist=shortlist))
