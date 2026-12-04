from typing import Protocol, runtime_checkable


class BrowserSessionError(Exception):
    def __init__(
        self,
        message: str,
        *,
        hint: str | None = None,
        cause: BaseException | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.hint = hint
        if cause is not None:
            self.__cause__ = cause


@runtime_checkable
class BrowserSession(Protocol):
    def connect(self) -> None: ...

    def close(self) -> None: ...

    def new_page(self): ...
