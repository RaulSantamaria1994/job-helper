from typing import Protocol, runtime_checkable

from job_helper.domain.criteria import Criteria


@runtime_checkable
class CriteriaSource(Protocol):
    def load(self) -> Criteria: ...
