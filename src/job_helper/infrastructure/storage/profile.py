from pathlib import Path


class ProfileLoadError(Exception):
    def __init__(self, path: Path, *, cause: BaseException | None = None) -> None:
        super().__init__("No se pudo leer el perfil.")
        self.path = path
        if cause is not None:
            self.__cause__ = cause


class FileProfileSource:
    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> str:
        try:
            text = self._path.read_text(encoding="utf-8").strip()
        except OSError as error:
            raise ProfileLoadError(self._path, cause=error) from error
        if not text:
            raise ProfileLoadError(self._path)
        return text
