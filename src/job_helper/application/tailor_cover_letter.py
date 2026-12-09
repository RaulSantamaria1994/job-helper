from dataclasses import dataclass

from job_helper.application._tailoring import TailoredDocument, run_tailoring_for_offers
from job_helper.application.application_store import ApplicationStore
from job_helper.application.document_tailor import DocumentTailor
from job_helper.application.offer_state_store import OfferStateStore
from job_helper.application.template_source import TemplateSource
from job_helper.domain.application_documents import OfferBrief, terms_not_in_template
from job_helper.domain.shortlist import Shortlist


@dataclass(frozen=True, slots=True)
class TailorCoverLetterCommand:
    offer_ids: tuple[str, ...]
    shortlist: Shortlist | None = None


def tailor_cover_letter(
    *,
    cover_letter_template: TemplateSource,
    cv_template: TemplateSource,
    tailor: DocumentTailor,
    store: ApplicationStore,
    states: OfferStateStore,
):
    def execute(command: TailorCoverLetterCommand) -> tuple[TailoredDocument, ...]:
        letter_model = ""
        fallback_cv: str | None = None

        def prepare() -> None:
            nonlocal letter_model
            letter_model = cover_letter_template.load()

        def cv_reference_for(linkedin_id: str) -> str:
            nonlocal fallback_cv
            saved_cv = store.load_cv(linkedin_id)
            if saved_cv is not None:
                return saved_cv
            if fallback_cv is None:
                fallback_cv = cv_template.load()
            return fallback_cv

        def process(brief: OfferBrief) -> tuple[str, tuple[str, ...]]:
            cv_reference = cv_reference_for(brief.linkedin_id)
            adapted = tailor.tailor_cover_letter(letter_model, cv=cv_reference, offer=brief)
            location = store.save_cover_letter(brief.linkedin_id, adapted)
            review = terms_not_in_template(
                template=f"{cv_reference}\n{letter_model}",
                tailored=adapted,
                offer=brief,
                ignore_title=True,
            )
            return location, review

        return run_tailoring_for_offers(
            offer_ids=command.offer_ids,
            shortlist=command.shortlist,
            states=states,
            prepare=prepare,
            tailor_one=process,
        )

    return execute
