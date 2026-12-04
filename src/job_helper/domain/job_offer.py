from job_helper.domain.company_peek import CompanyPeek
from job_helper.domain.headcount import HeadcountRange
from job_helper.domain.model import DomainModel
from job_helper.domain.pay import AnnualPay
from job_helper.domain.seniority import Seniority
from job_helper.domain.trust import VisibleTrust
from job_helper.domain.work_mode import WorkMode


class JobOffer(DomainModel):
    linkedin_id: str
    title: str
    company: str
    url: str
    work_mode: WorkMode = WorkMode.UNKNOWN
    location: str | None = None
    description: str | None = None
    hiring_contact: str | None = None
    seniority: Seniority = Seniority.UNKNOWN
    contract_type: str | None = None
    industry: str | None = None
    pay: AnnualPay | None = None
    trust: VisibleTrust = VisibleTrust()
    headcount: HeadcountRange | None = None
    company_url: str | None = None
    company_peek: CompanyPeek = CompanyPeek.NOT_NEEDED
