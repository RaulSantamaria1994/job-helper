from pathlib import Path

import pytest

from job_helper.domain.company_peek import CompanyPeek
from job_helper.domain.criteria import Scoring
from job_helper.domain.fit_score import (
    FitBreakdown,
    apply_fit_rules,
    score_offer,
    weighted_total,
)
from job_helper.domain.headcount import HeadcountRange
from job_helper.domain.pay import AnnualPay
from job_helper.domain.profile_terms import ProfileTerms, parse_profile_terms
from job_helper.domain.seniority import Seniority
from job_helper.domain.shortlist import ScoredOffer, select_shortlist
from job_helper.domain.trust import VisibleTrust
from job_helper.domain.work_mode import WorkMode
from job_helper.shared.errors import DomainError
from tests.domain.conftest import sample_criteria, sample_offer

_TERMS = ProfileTerms(dominated=("fastapi", "python"), learning=("kafka",))
_CLARA = parse_profile_terms(Path("profile.example.md").read_text(encoding="utf-8"))


def _raw(**changes) -> FitBreakdown:
    base = FitBreakdown(
        stack=80,
        seniority=70,
        work_mode=90,
        salary=40,
        trust=60,
        headcount=50,
        total=0,
        why="encaja el stack",
    )
    return base.model_copy(update=changes) if changes else base


def test_weights_must_sum_100() -> None:
    with pytest.raises(DomainError) as raised:
        Scoring(stack=10, seniority=10, work_mode=10, salary=10, trust=10, headcount=10)
    assert raised.value.code == "scoring.weights_sum"


def test_missing_salary_does_not_penalize() -> None:
    offer = sample_offer(pay=None)
    result = apply_fit_rules(_raw(salary=12), offer, sample_criteria())
    assert result.salary == 100


def test_published_salary_keeps_model_score() -> None:
    offer = sample_offer(pay=AnnualPay(minimum=38000, maximum=42000))
    result = apply_fit_rules(_raw(salary=40), offer, sample_criteria())
    assert result.salary == 40


def test_trust_is_zero_after_company_page_without_signals() -> None:
    offer = sample_offer(company_peek=CompanyPeek.OPENED)
    result = apply_fit_rules(_raw(trust=80), offer, sample_criteria())
    assert result.trust == 0


def test_trust_is_neutral_when_company_budget_is_gone() -> None:
    offer = sample_offer(company_peek=CompanyPeek.SKIPPED_NO_BUDGET)
    result = apply_fit_rules(_raw(trust=80), offer, sample_criteria())
    assert result.trust == 50


def test_weighted_total_uses_invented_weights() -> None:
    breakdown = FitBreakdown(
        stack=100,
        seniority=100,
        work_mode=100,
        salary=100,
        trust=100,
        headcount=100,
        total=0,
        why="",
    )
    assert weighted_total(breakdown, sample_criteria().scoring) == 100


def test_weighted_total_rounds_halves_up() -> None:
    scoring = Scoring(stack=50, seniority=1, work_mode=49, salary=0, trust=0, headcount=0)
    breakdown = _raw(stack=100, seniority=50, work_mode=0, salary=0, trust=0, headcount=0)
    assert weighted_total(breakdown, scoring) == 51


def test_shortlist_keeps_at_most_five_above_threshold() -> None:
    offers = tuple(
        ScoredOffer(
            linkedin_id=str(index),
            title="Backend",
            company="Norte",
            url=f"https://www.linkedin.com/jobs/view/{index}",
            location="Murcia",
            breakdown=_raw(total=score),
            trust_labels=(),
        )
        for index, score in enumerate((90, 80, 70, 65, 64, 63, 50), start=1)
    )
    shortlist = select_shortlist(offers, min_fit=63)
    assert [item.linkedin_id for item in shortlist.offers] == [
        "1",
        "2",
        "3",
        "4",
        "5",
    ]


def test_stack_is_high_when_offer_names_fastapi() -> None:
    terms = ProfileTerms(dominated=("fastapi", "python"), learning=())
    offer = sample_offer(title="Backend", description="Buscamos FastAPI y Python")
    result = score_offer(offer, terms, sample_criteria())
    assert result.stack == 100
    assert "fastapi" in result.why


def test_stack_is_low_when_only_learning_term_or_none() -> None:
    kafka = score_offer(
        sample_offer(title="Backend", description="Solo Kafka en el pipeline"),
        _TERMS,
        sample_criteria(),
    )
    empty = score_offer(
        sample_offer(title="Backend", description="Oficina y café"),
        _TERMS,
        sample_criteria(),
    )
    assert kafka.stack < 50
    assert empty.stack == 0
    assert empty.why == "sin coincidencias de stack"


def test_missing_salary_scores_one_hundred() -> None:
    result = score_offer(sample_offer(pay=None), _TERMS, sample_criteria())
    assert result.salary == 100


def test_salary_below_minimum_is_zero_desired_is_full() -> None:
    low = score_offer(
        sample_offer(pay=AnnualPay(minimum=30000, maximum=30000)),
        _TERMS,
        sample_criteria(),
    )
    high = score_offer(
        sample_offer(pay=AnnualPay(minimum=52000, maximum=52000)),
        _TERMS,
        sample_criteria(),
    )
    assert low.salary == 0
    assert high.salary == 100


def test_remote_with_preferred_city_beats_onsite_elsewhere() -> None:
    remote = score_offer(
        sample_offer(work_mode=WorkMode.REMOTE, location="Murcia"),
        _TERMS,
        sample_criteria(),
    )
    onsite = score_offer(
        sample_offer(work_mode=WorkMode.ONSITE, location="Madrid"),
        _TERMS,
        sample_criteria(),
    )
    assert remote.work_mode == 100
    assert onsite.work_mode == 0


def test_mid_seniority_matches_and_staff_title_does_not() -> None:
    mid = score_offer(
        sample_offer(seniority=Seniority.MID, title="Backend Python"),
        _TERMS,
        sample_criteria(),
    )
    staff = score_offer(
        sample_offer(seniority=Seniority.UNKNOWN, title="Staff Engineer Python"),
        _TERMS,
        sample_criteria(),
    )
    assert mid.seniority == 100
    assert staff.seniority == 0


def test_headcount_inside_wanted_range_or_missing() -> None:
    inside = score_offer(
        sample_offer(headcount=HeadcountRange(minimum=40, maximum=80)),
        _TERMS,
        sample_criteria(),
    )
    outside = score_offer(
        sample_offer(headcount=HeadcountRange(minimum=800, maximum=1200)),
        _TERMS,
        sample_criteria(),
    )
    missing = score_offer(sample_offer(headcount=None), _TERMS, sample_criteria())
    assert inside.headcount == 100
    assert outside.headcount == 0
    assert missing.headcount == 100


def test_peek_without_signals_zero_or_fifty() -> None:
    opened = score_offer(
        sample_offer(company_peek=CompanyPeek.OPENED, trust=VisibleTrust()),
        _TERMS,
        sample_criteria(),
    )
    skipped = score_offer(
        sample_offer(company_peek=CompanyPeek.SKIPPED_NO_BUDGET, trust=VisibleTrust()),
        _TERMS,
        sample_criteria(),
    )
    assert opened.trust == 0
    assert skipped.trust == 50


def test_clara_profile_terms_score_fastapi_offer() -> None:
    result = score_offer(
        sample_offer(description="Python FastAPI PostgreSQL Redis Docker pytest"),
        _CLARA,
        sample_criteria(),
    )
    assert result.stack > 50
    assert "fastapi" in result.why


def test_shortlist_can_be_shorter_than_five() -> None:
    offers = (
        ScoredOffer(
            linkedin_id="9",
            title="Backend",
            company="Norte",
            url="https://www.linkedin.com/jobs/view/9",
            location=None,
            breakdown=_raw(total=70),
            trust_labels=(),
        ),
    )
    shortlist = select_shortlist(offers, min_fit=63)
    assert len(shortlist.offers) == 1
