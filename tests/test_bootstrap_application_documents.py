import json
from pathlib import Path

from job_helper.application.tailor_cover_letter import TailorCoverLetterCommand
from job_helper.application.tailor_cv import TailorCvCommand
from job_helper.bootstrap import (
    build_tailor_cover_letter_service,
    build_tailor_cv_service,
    list_offers,
    update_offer_states,
)
from job_helper.domain.offer_state import OfferState, TrackedOffer
from job_helper.domain.shortlist import Shortlist
from job_helper.infrastructure.ai.semantic_memory import MemorySettings
from job_helper.infrastructure.storage.offer_state import SqliteOfferStateStore
from tests.domain.test_application_documents import scored_offer
from tests.infrastructure.test_document_tailor import FakeChat

ROOT = Path(__file__).resolve().parents[1]


def test_bootstrap_wires_separate_cv_and_cover_letter_services(tmp_path: Path) -> None:
    settings = MemorySettings(base_url="https://api.opencode.test/v1", api_key="clave")
    data_dir = tmp_path / "data"
    cv_service = build_tailor_cv_service(
        cv_path=ROOT / "cv.example.md",
        data_dir=data_dir,
        settings=settings,
        client=FakeChat(reply="# CV adaptado"),
    )
    letter_service = build_tailor_cover_letter_service(
        cover_letter_path=ROOT / "cover-letter.example.md",
        cv_path=ROOT / "cv.example.md",
        data_dir=data_dir,
        settings=settings,
        client=FakeChat(reply="Carta adaptada"),
    )
    shortlist = Shortlist(offers=(scored_offer("4401"), scored_offer("4402")))

    cv_result = cv_service(TailorCvCommand(offer_ids=("4401",), shortlist=shortlist))
    letter_result = letter_service(
        TailorCoverLetterCommand(offer_ids=("4402",), shortlist=shortlist)
    )

    folder_4401 = data_dir / "applications" / "4401"
    folder_4402 = data_dir / "applications" / "4402"
    assert cv_result[0].location == str(folder_4401 / "cv.md")
    assert (folder_4401 / "cv.md").read_text(encoding="utf-8") == "# CV adaptado\n"
    assert not (folder_4401 / "cover-letter.md").exists()
    assert letter_result[0].location == str(folder_4402 / "cover-letter.md")
    assert (folder_4402 / "cover-letter.md").read_text(encoding="utf-8") == "Carta adaptada\n"
    assert not (folder_4402 / "cv.md").exists()


def test_bootstrap_list_and_update_offer_states(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    store = SqliteOfferStateStore(data_dir / "offer-state.sqlite")
    store.save_offer(
        TrackedOffer(linkedin_id="101", state=OfferState.NEW, title="AI", company="Acme")
    )
    store.save_offer(
        TrackedOffer(linkedin_id="102", state=OfferState.NEW, title="ML", company="Beta")
    )

    update_offer_states(rejected_ids=("102",), data_dir=data_dir)
    catalog = list_offers(data_dir=data_dir)

    assert [item.linkedin_id for item in catalog.new] == ["101"]
    assert [item.linkedin_id for item in catalog.rejected] == ["102"]


def test_daily_notebook_separates_listing_cv_and_cover_letter_cells() -> None:
    notebook = json.loads((ROOT / "notebooks" / "daily.ipynb").read_text(encoding="utf-8"))
    code_sources = [
        "".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code"
    ]
    joined = "\n".join(code_sources)
    assert "job_helper.domain" not in joined
    assert "job_helper.infrastructure" not in joined
    assert any("list_offers(" in src for src in code_sources)
    assert any("update_offer_states(" in src for src in code_sources)
    cv_cells = [src for src in code_sources if "generate_tailored_cvs(" in src]
    letter_cells = [src for src in code_sources if "generate_tailored_cover_letters(" in src]
    assert len(cv_cells) == 1
    assert len(letter_cells) == 1
    assert cv_cells[0] != letter_cells[0]
    assert "generate_tailored_cover_letters(" not in cv_cells[0]
    assert "generate_tailored_cvs(" not in letter_cells[0]
