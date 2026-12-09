import pytest

from job_helper.application._tailoring import TailoredDocument
from job_helper.application.application_store import ApplicationStoreError
from job_helper.application.document_tailor import DocumentTailoringError
from job_helper.application.tailor_cover_letter import (
    TailorCoverLetterCommand,
    tailor_cover_letter,
)
from job_helper.application.tailor_cv import TailorCvCommand, tailor_cv
from job_helper.domain.offer_state import OfferState, TrackedOffer
from job_helper.domain.shortlist import Shortlist
from tests.application.test_build_daily_shortlist import MemoryStates
from tests.domain.test_application_documents import scored_offer

CV_MODEL = "# Clara\n\nPython y FastAPI."
LETTER_MODEL = "Hola, equipo de {empresa}."


class FixedTemplate:
    def __init__(self, text: str) -> None:
        self.text = text
        self.loads = 0

    def load(self) -> str:
        self.loads += 1
        return self.text


class EchoTailor:
    def __init__(self, failing_ids: tuple[str, ...] = ()) -> None:
        self.failing_ids = failing_ids
        self.calls: list[tuple[str, str]] = []
        self.cover_cv_inputs: list[str] = []

    def tailor_cv(self, template, offer):
        self.calls.append(("cv", offer.linkedin_id))
        if offer.linkedin_id in self.failing_ids:
            raise DocumentTailoringError("OpenCode no pudo adaptar el CV (APITimeoutError).")
        return f"{template}\nKafka"

    def tailor_cover_letter(self, template, *, cv, offer):
        self.calls.append(("letter", offer.linkedin_id))
        self.cover_cv_inputs.append(cv)
        if offer.linkedin_id in self.failing_ids:
            raise DocumentTailoringError(
                "OpenCode no pudo adaptar la cover letter (APITimeoutError)."
            )
        return template.replace("{empresa}", offer.company)


class MemoryStore:
    def __init__(self, failing: bool = False) -> None:
        self.cvs: dict[str, str] = {}
        self.letters: dict[str, str] = {}
        self.failing = failing

    def save_cv(self, linkedin_id: str, cv: str) -> str:
        if self.failing:
            raise ApplicationStoreError("No se pudo guardar el CV (OSError).")
        self.cvs[linkedin_id] = cv
        return f"data/applications/{linkedin_id}/cv.md"

    def save_cover_letter(self, linkedin_id: str, cover_letter: str) -> str:
        if self.failing:
            raise ApplicationStoreError("No se pudo guardar la cover letter (OSError).")
        self.letters[linkedin_id] = cover_letter
        return f"data/applications/{linkedin_id}/cover-letter.md"

    def load_cv(self, linkedin_id: str) -> str | None:
        return self.cvs.get(linkedin_id)

    def has_cv(self, linkedin_id: str) -> bool:
        return linkedin_id in self.cvs

    def has_cover_letter(self, linkedin_id: str) -> bool:
        return linkedin_id in self.letters


def _cv_service(tailor=None, store=None, cv=None, states=None):
    return tailor_cv(
        cv_template=cv or FixedTemplate(CV_MODEL),
        tailor=tailor or EchoTailor(),
        store=store or MemoryStore(),
        states=states or MemoryStates(),
    )


def _letter_service(tailor=None, store=None, cv=None, letter=None, states=None):
    return tailor_cover_letter(
        cover_letter_template=letter or FixedTemplate(LETTER_MODEL),
        cv_template=cv or FixedTemplate(CV_MODEL),
        tailor=tailor or EchoTailor(),
        store=store or MemoryStore(),
        states=states or MemoryStates(),
    )


def test_tailor_cv_only_generates_for_selected_offers() -> None:
    store = MemoryStore()
    tailor = EchoTailor()
    shortlist = Shortlist(offers=(scored_offer("1"), scored_offer("2", company="Huerta Datos")))
    result = _cv_service(tailor=tailor, store=store)(
        TailorCvCommand(offer_ids=("2",), shortlist=shortlist)
    )
    assert [item.location for item in result] == ["data/applications/2/cv.md"]
    assert tailor.calls == [("cv", "2")]
    assert "1" not in store.cvs
    assert store.letters == {}
    assert result[0].terms_to_review == ("Kafka",)


def test_tailor_cover_letter_uses_saved_cv_or_falls_back_to_template() -> None:
    store = MemoryStore()
    store.cvs["1"] = "# Clara adaptado\nKafka"
    tailor = EchoTailor()
    states = MemoryStates()
    states.save_offer(
        TrackedOffer(
            linkedin_id="2",
            state=OfferState.SEEN,
            title="Python",
            company="Huerta Datos",
            description="Python y Kafka.",
        )
    )
    shortlist = Shortlist(offers=(scored_offer("1"),))
    result = _letter_service(tailor=tailor, store=store, states=states)(
        TailorCoverLetterCommand(offer_ids=("1", "2"), shortlist=shortlist)
    )
    assert [item.location for item in result] == [
        "data/applications/1/cover-letter.md",
        "data/applications/2/cover-letter.md",
    ]
    assert tailor.calls == [("letter", "1"), ("letter", "2")]
    assert tailor.cover_cv_inputs == ["# Clara adaptado\nKafka", CV_MODEL]
    assert store.letters["2"] == "Hola, equipo de Huerta Datos."


def test_empty_selection_reads_no_template_and_calls_no_model() -> None:
    cv = FixedTemplate(CV_MODEL)
    letter = FixedTemplate(LETTER_MODEL)
    tailor = EchoTailor()
    assert _cv_service(tailor=tailor, cv=cv)(TailorCvCommand(offer_ids=())) == ()
    assert (
        _letter_service(tailor=tailor, cv=cv, letter=letter)(
            TailorCoverLetterCommand(offer_ids=("  ",))
        )
        == ()
    )
    assert cv.loads == 0
    assert letter.loads == 0
    assert tailor.calls == []


def test_one_failing_offer_does_not_stop_the_rest() -> None:
    shortlist = Shortlist(offers=(scored_offer("1"), scored_offer("2")))
    result = _cv_service(tailor=EchoTailor(failing_ids=("1",)))(
        TailorCvCommand(offer_ids=("1", "2"), shortlist=shortlist)
    )
    assert result[0] == TailoredDocument(
        linkedin_id="1",
        title="Backend Python",
        company="Almazara Norte",
        error="OpenCode no pudo adaptar el CV (APITimeoutError).",
    )
    assert result[1].location == "data/applications/2/cv.md"


def test_unknown_invalid_and_legacy_offers_report_clear_errors() -> None:
    states = MemoryStates()
    states.save_offer(TrackedOffer(linkedin_id="3", state=OfferState.SEEN))
    shortlist = Shortlist(offers=(scored_offer("1"),))
    result = _cv_service(states=states)(
        TailorCvCommand(offer_ids=("abc", "999", "3", "1"), shortlist=shortlist)
    )
    assert result[0].error == "El identificador de la oferta no es válido."
    assert result[1].error == "No encuentro la oferta en la shortlist ni en el histórico local."
    assert "no tiene detalle guardado" in (result[2].error or "")
    assert result[3].location == "data/applications/1/cv.md"


def test_store_failure_is_reported_per_offer() -> None:
    shortlist = Shortlist(offers=(scored_offer("1"),))
    result = _cv_service(store=MemoryStore(failing=True))(
        TailorCvCommand(offer_ids=("1",), shortlist=shortlist)
    )
    assert result[0].error == "No se pudo guardar el CV (OSError)."


def test_unexpected_errors_are_not_swallowed() -> None:
    class BrokenTailor(EchoTailor):
        def tailor_cv(self, template, offer):
            raise RuntimeError("fallo de programación")

    shortlist = Shortlist(offers=(scored_offer("1"),))
    with pytest.raises(RuntimeError):
        _cv_service(tailor=BrokenTailor())(TailorCvCommand(offer_ids=("1",), shortlist=shortlist))


def test_letter_terms_already_in_the_letter_model_are_not_flagged() -> None:
    class LetterTailor(EchoTailor):
        def tailor_cover_letter(self, template, *, cv, offer):
            return "Me interesa Python y Docker."

    shortlist = Shortlist(offers=(scored_offer("1", description="Python, Docker y Kafka."),))
    result = _letter_service(
        tailor=LetterTailor(), letter=FixedTemplate("Trabajo con Docker en {empresa}.")
    )(TailorCoverLetterCommand(offer_ids=("1",), shortlist=shortlist))
    assert result[0].terms_to_review == ()
