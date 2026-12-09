from pathlib import Path

from job_helper.application.build_application_documents import BuildApplicationDocumentsCommand
from job_helper.bootstrap import build_application_documents_service
from job_helper.domain.shortlist import Shortlist
from job_helper.infrastructure.ai.semantic_memory import MemorySettings
from tests.domain.test_application_documents import scored_offer
from tests.infrastructure.test_document_tailor import FakeChat

ROOT = Path(__file__).resolve().parents[1]


def test_bootstrap_wires_application_documents(tmp_path: Path) -> None:
    service = build_application_documents_service(
        cv_path=ROOT / "cv.example.md",
        cover_letter_path=ROOT / "cover-letter.example.md",
        data_dir=tmp_path / "data",
        settings=MemorySettings(base_url="https://api.opencode.test/v1", api_key="clave"),
        client=FakeChat(reply="# Documento adaptado"),
    )
    result = service(
        BuildApplicationDocumentsCommand(shortlist=Shortlist(offers=(scored_offer(),)))
    )
    folder = tmp_path / "data" / "applications" / "4401"
    assert result[0].location == str(folder)
    assert (folder / "cv.md").read_text(encoding="utf-8") == "# Documento adaptado\n"
    assert (folder / "cover-letter.md").is_file()
