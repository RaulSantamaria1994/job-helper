from pydantic import model_validator

from job_helper.domain.headcount import HeadcountRange
from job_helper.domain.model import DomainModel
from job_helper.domain.posted import PostedWindow
from job_helper.domain.seniority import Seniority
from job_helper.domain.trust import TrustCue
from job_helper.domain.work_mode import WorkMode
from job_helper.shared.errors import fail


class Query(DomainModel):
    keywords: str
    locations: tuple[str, ...]
    work_modes: tuple[WorkMode, ...]
    posted: PostedWindow = PostedWindow.LAST_24H


class HardFilters(DomainModel):
    title: tuple[str, ...] = ()
    description: tuple[str, ...] = ()
    techs: tuple[str, ...] = ()
    seniority: tuple[Seniority, ...] = ()
    employers: tuple[str, ...] = ()
    industries: tuple[str, ...] = ()
    contracts: tuple[str, ...] = ()
    required_language: tuple[str, ...] = ()


class SalaryWanted(DomainModel):
    minimum: int
    desired: int


class Wants(DomainModel):
    seniority: Seniority
    locations: tuple[str, ...]
    work_mode: WorkMode
    salary: SalaryWanted
    company_headcount: tuple[HeadcountRange, ...]
    trust_cues: tuple[TrustCue, ...]


class Scoring(DomainModel):
    stack: int
    seniority: int
    work_mode: int
    salary: int
    trust: int
    headcount: int

    @model_validator(mode="after")
    def weights_add_up(self) -> "Scoring":
        total = (
            self.stack + self.seniority + self.work_mode + self.salary + self.trust + self.headcount
        )
        if total != 100:
            fail("scoring", "weights_sum")
        return self


class Caps(DomainModel):
    searches: int
    offers_opened: int
    company_pages: int
    min_fit: int


class Rules(DomainModel):
    missing_salary_is_neutral: bool = True
    missing_headcount_is_neutral: bool = True
    skip_company_page_if_signals_present: bool = True


class Criteria(DomainModel):
    queries: tuple[Query, ...]
    languages_ok: tuple[str, ...]
    hard_filters: HardFilters
    wants: Wants
    scoring: Scoring
    caps: Caps
    rules: Rules
