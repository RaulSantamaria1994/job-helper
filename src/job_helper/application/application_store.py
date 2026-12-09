from typing import Protocol, runtime_checkable


class ApplicationStoreError(Exception):
    """Fallo técnico al guardar los documentos de una oferta."""


@runtime_checkable
class ApplicationStore(Protocol):
    def save(self, linkedin_id: str, *, cv: str, cover_letter: str) -> str:
        """Guarda los dos documentos y devuelve dónde quedaron."""
        ...
