from job_helper.domain.model import DomainModel


class HeadcountRange(DomainModel):
    minimum: int
    maximum: int
