import pytest

from job_helper.application.application_store import ApplicationStoreError
from job_helper.application.build_application_documents import (
    ApplicationDocuments,
    BuildApplicationDocumentsCommand,
    build_application_documents,
)
from job_helper.application.document_tailor import DocumentTailoringError
from job_helper.domain.shortlist import Shortlist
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

    def tailor_cv(self, template, offer):
        self.calls.append(("cv", offer.linkedin_id))
        if offer.linkedin_id in self.failing_ids:
            raise DocumentTailoringError("OpenCode no pudo adaptar el CV (APITimeoutError).")
        return f"{template}\nKafka"

    def tailor_cover_letter(self, template, *, cv, offer):
        self.calls.append(("letter", offer.linkedin_id))
        assert "Kafka" in cv
        return template.replace("{empresa}", offer.company)


class MemoryStore:
    def __init__(self, failing: bool = False) -> None:
        self.saved: dict[str, tuple[str, str]] = {}
        self.failing = failing

    def save(self, linkedin_id, *, cv, cover_letter):
        if self.failing:
            raise ApplicationStoreError("No se pudieron guardar los documentos (OSError).")
        self.saved[linkedin_id] = (cv, cover_letter)
        return f"data/applications/{linkedin_id}"


def _service(tailor=None, store=None, cv=None, letter=None):
    return build_application_documents(
        cv_template=cv or FixedTemplate(CV_MODEL),
        cover_letter_template=letter or FixedTemplate(LETTER_MODEL),
        tailor=tailor or EchoTailor(),
        store=store or MemoryStore(),
    )


def test_writes_cv_and_letter_for_each_shortlisted_offer() -> None:
    store = MemoryStore()
    shortlist = Shortlist(offers=(scored_offer("1"), scored_offer("2", company="Huerta Datos")))
    result = _service(store=store)(BuildApplicationDocumentsCommand(shortlist=shortlist))
    assert [item.location for item in result] == ["data/applications/1", "data/applications/2"]
    assert store.saved["2"][1] == "Hola, equipo de Huerta Datos."
    assert result[0].terms_to_review == ("Kafka",)


def test_one_failing_offer_does_not_stop_the_rest() -> None:
    shortlist = Shortlist(offers=(scored_offer("1"), scored_offer("2")))
    result = _service(tailor=EchoTailor(failing_ids=("1",)))(
        BuildApplicationDocumentsCommand(shortlist=shortlist)
    )
    assert result[0] == ApplicationDocuments(
        linkedin_id="1",
        title="Backend Python",
        company="Almazara Norte",
        error="OpenCode no pudo adaptar el CV (APITimeoutError).",
    )
    assert result[1].location == "data/applications/2"


def test_store_failure_is_reported_per_offer() -> None:
    shortlist = Shortlist(offers=(scored_offer("1"),))
    result = _service(store=MemoryStore(failing=True))(
        BuildApplicationDocumentsCommand(shortlist=shortlist)
    )
    assert result[0].error == "No se pudieron guardar los documentos (OSError)."


def test_empty_shortlist_reads_no_template_and_calls_no_model() -> None:
    cv = FixedTemplate(CV_MODEL)
    tailor = EchoTailor()
    result = _service(tailor=tailor, cv=cv)(
        BuildApplicationDocumentsCommand(shortlist=Shortlist(offers=()))
    )
    assert result == ()
    assert cv.loads == 0
    assert tailor.calls == []


def test_unexpected_errors_are_not_swallowed() -> None:
    class BrokenTailor(EchoTailor):
        def tailor_cv(self, template, offer):
            raise RuntimeError("fallo de programación")

    shortlist = Shortlist(offers=(scored_offer("1"),))
    with pytest.raises(RuntimeError):
        _service(tailor=BrokenTailor())(BuildApplicationDocumentsCommand(shortlist=shortlist))


def test_letter_terms_already_in_the_letter_model_are_not_flagged() -> None:
    class LetterTailor(EchoTailor):
        def tailor_cv(self, template, offer):
            return template

        def tailor_cover_letter(self, template, *, cv, offer):
            return "Me interesa Python y Docker."

    shortlist = Shortlist(offers=(scored_offer("1", description="Python, Docker y Kafka."),))
    result = _service(
        tailor=LetterTailor(), letter=FixedTemplate("Trabajo con Docker en {empresa}.")
    )(BuildApplicationDocumentsCommand(shortlist=shortlist))
    assert result[0].terms_to_review == ()
