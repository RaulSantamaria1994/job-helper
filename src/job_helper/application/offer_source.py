from typing import Protocol, runtime_checkable

from job_helper.application.run_brake import RunBrake
from job_helper.domain.criteria import Criteria
from job_helper.domain.job_offer import JobOffer
from job_helper.domain.volume_budget import VolumeBudget


@runtime_checkable
class OfferSource(Protocol):
    def collect_offers(
        self,
        queries: tuple,
        *,
        criteria: Criteria,
        seen_ids: set[str],
        brake: RunBrake,
        budget: VolumeBudget,
    ) -> tuple[tuple[JobOffer, ...], VolumeBudget]: ...
