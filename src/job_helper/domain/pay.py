from job_helper.domain.model import DomainModel


class AnnualPay(DomainModel):
    minimum: int | None = None
    maximum: int | None = None
