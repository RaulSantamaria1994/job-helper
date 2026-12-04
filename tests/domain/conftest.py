from job_helper.domain.criteria import (
    Caps,
    Criteria,
    HardFilters,
    Query,
    Rules,
    SalaryWanted,
    Scoring,
    Wants,
)
from job_helper.domain.headcount import HeadcountRange
from job_helper.domain.job_offer import JobOffer
from job_helper.domain.posted import PostedWindow
from job_helper.domain.seniority import Seniority
from job_helper.domain.trust import TrustCue
from job_helper.domain.work_mode import WorkMode


def sample_criteria(**changes) -> Criteria:
    base = Criteria(
        queries=(
            Query(
                keywords="python fastapi",
                locations=("Murcia", "Spain"),
                work_modes=(WorkMode.REMOTE,),
                posted=PostedWindow.LAST_24H,
            ),
        ),
        languages_ok=("spanish", "english"),
        hard_filters=HardFilters(
            title=("ninja", "becario"),
            description=("sin remuneración",),
            techs=("php", "wordpress"),
            seniority=(Seniority.INTERN, Seniority.PRINCIPAL, Seniority.STAFF),
            employers=("Cesionados Levante SL",),
            industries=("igaming",),
            contracts=("internship",),
        ),
        wants=Wants(
            seniority=Seniority.MID,
            locations=("Murcia", "Spain", "Europe"),
            work_mode=WorkMode.REMOTE,
            salary=SalaryWanted(minimum=40000, desired=52000),
            company_headcount=(HeadcountRange(minimum=15, maximum=400),),
            trust_cues=(
                TrustCue.PAGE_VERIFIED,
                TrustCue.HEADCOUNT_VISIBLE,
                TrustCue.FOUNDING_YEAR,
            ),
        ),
        scoring=Scoring(
            stack=34,
            seniority=16,
            work_mode=18,
            salary=10,
            trust=14,
            headcount=8,
        ),
        caps=Caps(searches=2, offers_opened=8, company_pages=2, min_fit=63),
        rules=Rules(),
    )
    return base.model_copy(update=changes) if changes else base


def sample_offer(**changes) -> JobOffer:
    base = JobOffer(
        linkedin_id="111",
        title="Backend Python",
        company="Norte Producto",
        url="https://www.linkedin.com/jobs/view/111",
        location="Murcia",
        description="Python FastAPI PostgreSQL",
    )
    return base.model_copy(update=changes) if changes else base
