import re
from pathlib import Path

from job_helper.application.application_store import ApplicationStoreError

CV_FILE = "cv.md"
COVER_LETTER_FILE = "cover-letter.md"
_DIGITS = re.compile(r"\d+")


class FileApplicationStore:
    def __init__(self, root: Path) -> None:
        self._root = root

    def save_cv(self, linkedin_id: str, cv: str) -> str:
        return self._save_document(linkedin_id, CV_FILE, cv, label="el CV")

    def save_cover_letter(self, linkedin_id: str, cover_letter: str) -> str:
        return self._save_document(
            linkedin_id, COVER_LETTER_FILE, cover_letter, label="la cover letter"
        )

    def load_cv(self, linkedin_id: str) -> str | None:
        path = self._offer_folder(linkedin_id) / CV_FILE
        try:
            if not path.is_file():
                return None
            return path.read_text(encoding="utf-8").strip() or None
        except OSError as error:
            raise ApplicationStoreError(
                f"No se pudo leer el CV ({type(error).__name__})."
            ) from None

    def has_cv(self, linkedin_id: str) -> bool:
        return self._has_file(linkedin_id, CV_FILE)

    def has_cover_letter(self, linkedin_id: str) -> bool:
        return self._has_file(linkedin_id, COVER_LETTER_FILE)

    def _has_file(self, linkedin_id: str, filename: str) -> bool:
        if not _DIGITS.fullmatch(linkedin_id):
            return False
        return (self._root / linkedin_id / filename).is_file()

    def _offer_folder(self, linkedin_id: str) -> Path:
        if not _DIGITS.fullmatch(linkedin_id):
            raise ApplicationStoreError("El identificador de la oferta no es válido.")
        return self._root / linkedin_id

    def _save_document(self, linkedin_id: str, filename: str, content: str, *, label: str) -> str:
        folder = self._offer_folder(linkedin_id)
        target = folder / filename
        try:
            folder.mkdir(parents=True, exist_ok=True)
            target.write_text(content.strip() + "\n", encoding="utf-8")
        except OSError as error:
            raise ApplicationStoreError(
                f"No se pudo guardar {label} ({type(error).__name__})."
            ) from None
        return str(target)
