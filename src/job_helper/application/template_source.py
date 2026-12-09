from typing import Protocol, runtime_checkable


@runtime_checkable
class TemplateSource(Protocol):
    def load(self) -> str: ...
