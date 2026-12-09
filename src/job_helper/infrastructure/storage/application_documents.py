import re
from pathlib import Path

from job_helper.application.application_store import ApplicationStoreError

CV_FILE = "cv.md"
COVER_LETTER_FILE = "cover-letter.md"
_DIGITS = re.compile(r"\d+")


class FileApplicationStore:
    def __init__(self, root: Path) -> None:
        self._root = root

    def save(self, linkedin_id: str, *, cv: str, cover_letter: str) -> str:
        if not _DIGITS.fullmatch(linkedin_id):
            raise ApplicationStoreError("El identificador de la oferta no es válido.")
        folder = self._root / linkedin_id
        try:
            folder.mkdir(parents=True, exist_ok=True)
            (folder / CV_FILE).write_text(cv.strip() + "\n", encoding="utf-8")
            (folder / COVER_LETTER_FILE).write_text(cover_letter.strip() + "\n", encoding="utf-8")
        except OSError as error:
            raise ApplicationStoreError(
                f"No se pudieron guardar los documentos ({type(error).__name__})."
            ) from None
        return str(folder)
