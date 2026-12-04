from job_helper.domain.exclusion import exclude_offer
from job_helper.domain.pay import AnnualPay
from job_helper.domain.seniority import Seniority
from job_helper.domain.work_mode import WorkMode
from tests.domain.conftest import sample_criteria, sample_offer


def test_title_word_discards_before_other_rules() -> None:
    offer = sample_offer(title="Backend ninja Python")
    decision = exclude_offer(offer, sample_criteria())
    assert decision.discarded
    assert decision.rule == "title"


def test_tech_in_description_discards() -> None:
    offer = sample_offer(description="El stack es PHP y MySQL")
    decision = exclude_offer(offer, sample_criteria())
    assert decision.discarded
    assert decision.rule == "techs"


def test_unaccepted_language_discards() -> None:
    offer = sample_offer(description="Se requiere alemán nativo")
    decision = exclude_offer(offer, sample_criteria())
    assert decision.discarded
    assert decision.rule == "language"


def test_matching_offer_passes() -> None:
    decision = exclude_offer(sample_offer(), sample_criteria())
    assert not decision.discarded
    assert decision.rule == ""


def test_intern_seniority_discards() -> None:
    offer = sample_offer(seniority=Seniority.INTERN)
    decision = exclude_offer(offer, sample_criteria())
    assert decision.discarded
    assert decision.rule == "seniority"


def test_onsite_in_madrid_discards_when_wanted_locations_are_elsewhere() -> None:
    offer = sample_offer(work_mode=WorkMode.ONSITE, location="Madrid")
    decision = exclude_offer(offer, sample_criteria())
    assert decision.discarded
    assert decision.rule == "work_mode"


def test_pay_ceiling_below_wanted_minimum_discards() -> None:
    offer = sample_offer(pay=AnnualPay(minimum=30000, maximum=30000))
    decision = exclude_offer(offer, sample_criteria())
    assert decision.discarded
    assert decision.rule == "salary"


def test_staff_in_title_discards_even_if_enum_is_unknown() -> None:
    offer = sample_offer(title="Staff Engineer Python", seniority=Seniority.UNKNOWN)
    decision = exclude_offer(offer, sample_criteria())
    assert decision.discarded
    assert decision.rule == "seniority"
