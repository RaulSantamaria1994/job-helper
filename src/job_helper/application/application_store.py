from typing import Protocol, runtime_checkable


class ApplicationStoreError(Exception):
    """Fallo técnico al guardar o leer los documentos de una oferta."""


@runtime_checkable
class ApplicationStore(Protocol):
    def save_cv(self, linkedin_id: str, cv: str) -> str:
        """Guarda el CV adaptado y devuelve la ruta donde quedó."""
        ...

    def save_cover_letter(self, linkedin_id: str, cover_letter: str) -> str:
        """Guarda la cover letter adaptada y devuelve la ruta donde quedó."""
        ...

    def load_cv(self, linkedin_id: str) -> str | None:
        """Lee el CV adaptado si ya existe para la oferta."""
        ...

    def has_cv(self, linkedin_id: str) -> bool:
        """Indica si ya existe un CV adaptado para la oferta."""
        ...

    def has_cover_letter(self, linkedin_id: str) -> bool:
        """Indica si ya existe una cover letter adaptada para la oferta."""
        ...
