from typing import Protocol, runtime_checkable

from job_helper.domain.application_documents import OfferBrief


class DocumentTailoringError(Exception):
    """Fallo técnico al adaptar un documento. El mensaje no lleva secretos ni textos."""


@runtime_checkable
class DocumentTailor(Protocol):
    def tailor_cv(self, template: str, offer: OfferBrief) -> str: ...

    def tailor_cover_letter(self, template: str, *, cv: str, offer: OfferBrief) -> str: ...
