from typing import Protocol, runtime_checkable


@runtime_checkable
class ProfileSource(Protocol):
    def load(self) -> str: ...
