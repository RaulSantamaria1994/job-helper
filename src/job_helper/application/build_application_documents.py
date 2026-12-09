from dataclasses import dataclass

from job_helper.application.application_store import ApplicationStore, ApplicationStoreError
from job_helper.application.document_tailor import DocumentTailor, DocumentTailoringError
from job_helper.application.template_source import TemplateSource
from job_helper.domain.application_documents import brief_from, terms_not_in_template
from job_helper.domain.shortlist import Shortlist


@dataclass(frozen=True, slots=True)
class BuildApplicationDocumentsCommand:
    shortlist: Shortlist


@dataclass(frozen=True, slots=True)
class ApplicationDocuments:
    linkedin_id: str
    title: str
    company: str
    location: str | None = None
    terms_to_review: tuple[str, ...] = ()
    error: str | None = None


def build_application_documents(
    *,
    cv_template: TemplateSource,
    cover_letter_template: TemplateSource,
    tailor: DocumentTailor,
    store: ApplicationStore,
):
    def execute(command: BuildApplicationDocumentsCommand) -> tuple[ApplicationDocuments, ...]:
        if not command.shortlist.offers:
            return ()
        cv_model = cv_template.load()
        letter_model = cover_letter_template.load()
        results: list[ApplicationDocuments] = []
        for offer in command.shortlist.offers:
            brief = brief_from(offer)
            try:
                cv = tailor.tailor_cv(cv_model, brief)
                letter = tailor.tailor_cover_letter(letter_model, cv=cv, offer=brief)
                location = store.save(brief.linkedin_id, cv=cv, cover_letter=letter)
            except (DocumentTailoringError, ApplicationStoreError) as error:
                results.append(
                    ApplicationDocuments(
                        linkedin_id=brief.linkedin_id,
                        title=brief.title,
                        company=brief.company,
                        error=str(error),
                    )
                )
                continue
            review = terms_not_in_template(template=cv_model, tailored=cv, offer=brief)
            review += tuple(
                term
                for term in terms_not_in_template(
                    template=f"{cv}\n{letter_model}",
                    tailored=letter,
                    offer=brief,
                    ignore_title=True,
                )
                if term not in review
            )
            results.append(
                ApplicationDocuments(
                    linkedin_id=brief.linkedin_id,
                    title=brief.title,
                    company=brief.company,
                    location=location,
                    terms_to_review=review,
                )
            )
        return tuple(results)

    return execute
