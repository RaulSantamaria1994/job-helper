from dataclasses import dataclass

from job_helper.application._tailoring import TailoredDocument, run_tailoring_for_offers
from job_helper.application.application_store import ApplicationStore
from job_helper.application.document_tailor import DocumentTailor
from job_helper.application.offer_state_store import OfferStateStore
from job_helper.application.template_source import TemplateSource
from job_helper.domain.application_documents import OfferBrief, terms_not_in_template
from job_helper.domain.shortlist import Shortlist


@dataclass(frozen=True, slots=True)
class TailorCvCommand:
    offer_ids: tuple[str, ...]
    shortlist: Shortlist | None = None


def tailor_cv(
    *,
    cv_template: TemplateSource,
    tailor: DocumentTailor,
    store: ApplicationStore,
    states: OfferStateStore,
):
    def execute(command: TailorCvCommand) -> tuple[TailoredDocument, ...]:
        cv_model = ""

        def prepare() -> None:
            nonlocal cv_model
            cv_model = cv_template.load()

        def process(brief: OfferBrief) -> tuple[str, tuple[str, ...]]:
            adapted = tailor.tailor_cv(cv_model, brief)
            location = store.save_cv(brief.linkedin_id, adapted)
            review = terms_not_in_template(template=cv_model, tailored=adapted, offer=brief)
            return location, review

        return run_tailoring_for_offers(
            offer_ids=command.offer_ids,
            shortlist=command.shortlist,
            states=states,
            prepare=prepare,
            tailor_one=process,
        )

    return execute
