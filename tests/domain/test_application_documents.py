import pytest

from job_helper.domain.application_documents import (
    OfferBrief,
    brief_from,
    terms_not_in_template,
)
from job_helper.domain.fit_score import FitBreakdown
from job_helper.domain.shortlist import ScoredOffer
from job_helper.shared.errors import DomainError


def scored_offer(linkedin_id: str = "4401", **changes) -> ScoredOffer:
    values = dict(
        linkedin_id=linkedin_id,
        title="Backend Python",
        company="Almazara Norte",
        url=f"https://www.linkedin.com/jobs/view/{linkedin_id}",
        location="Murcia",
        breakdown=FitBreakdown(
            stack=80, seniority=100, work_mode=100, salary=50, trust=70, headcount=100, total=82
        ),
        trust_labels=(),
        description="Buscamos Python, FastAPI y Kafka.",
    )
    values.update(changes)
    return ScoredOffer(**values)


def test_brief_keeps_what_the_tailoring_needs() -> None:
    brief = brief_from(scored_offer())
    assert brief == OfferBrief(
        linkedin_id="4401",
        title="Backend Python",
        company="Almazara Norte",
        location="Murcia",
        description="Buscamos Python, FastAPI y Kafka.",
    )


@pytest.mark.parametrize("unsafe", ["../4401", "44/01", "", "abc"])
def test_brief_rejects_ids_that_are_not_digits(unsafe: str) -> None:
    with pytest.raises(DomainError) as raised:
        brief_from(scored_offer(linkedin_id=unsafe))
    assert raised.value.code == "offer_brief.linkedin_id.not_digits"


def test_flags_offer_names_added_to_the_document() -> None:
    brief = brief_from(scored_offer(description="Stack: Python, FastAPI, Kafka y C++."))
    template = "Python y FastAPI."
    tailored = "Python, FastAPI, Kafka y C++ en Almazara Norte."
    assert terms_not_in_template(template=template, tailored=tailored, offer=brief) == (
        "Kafka",
        "C++",
    )


def test_does_not_flag_company_or_terms_already_in_the_template() -> None:
    brief = brief_from(scored_offer())
    tailored = "Me interesa Almazara Norte. Python y FastAPI."
    assert terms_not_in_template(template="Python, FastAPI", tailored=tailored, offer=brief) == ()
