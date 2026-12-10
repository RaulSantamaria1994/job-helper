from pathlib import Path


class TemplateLoadError(Exception):
    def __init__(self, label: str, path: Path, *, cause: BaseException | None = None) -> None:
        super().__init__(f"No se pudo leer {label}.")
        self.path = path
        if cause is not None:
            self.__cause__ = cause


class FileTemplateSource:
    def __init__(self, path: Path, *, label: str) -> None:
        self._path = path
        self._label = label

    def load(self) -> str:
        try:
            text = self._path.read_text(encoding="utf-8").strip()
        except OSError as error:
            raise TemplateLoadError(self._label, self._path, cause=error) from error
        if not text:
            raise TemplateLoadError(self._label, self._path)
        return text
