import random

from job_helper.domain.human_pacer import (
    MAX_READING_SECONDS,
    between_steps_delay,
    reading_delay,
    startup_delay,
)
from job_helper.domain.keystroke import keystroke_delays
from job_helper.domain.volume_budget import (
    HARD_MAX_COMPANY_PAGES,
    HARD_MAX_OFFERS_OPENED,
    HARD_MAX_SEARCHES,
    volume_budget,
)
from tests.domain.conftest import sample_criteria


def test_hard_caps_cannot_be_raised_from_yaml() -> None:
    criteria = sample_criteria()
    loose = criteria.model_copy(
        update={
            "caps": criteria.caps.model_copy(
                update={"searches": 99, "offers_opened": 99, "company_pages": 99}
            )
        }
    )
    budget = volume_budget(loose.caps)
    assert budget.max_searches == HARD_MAX_SEARCHES == 2
    assert budget.max_offers_opened == HARD_MAX_OFFERS_OPENED == 12
    assert budget.max_company_pages == HARD_MAX_COMPANY_PAGES == 2


def test_recording_search_hits_limit() -> None:
    budget = volume_budget(sample_criteria().caps)
    budget = budget.record_search().record_search()
    assert budget.search_limit_reached()
    assert not budget.offer_limit_reached()


def test_reading_delay_has_an_upper_limit() -> None:
    assert reading_delay("a" * 100_000, random.Random(1)) == MAX_READING_SECONDS


def test_pacer_and_keystroke_are_deterministic_with_seed() -> None:
    rng = random.Random(7)
    other = random.Random(7)
    assert startup_delay(rng) == startup_delay(other)
    rng = random.Random(3)
    other = random.Random(3)
    assert between_steps_delay(rng) == between_steps_delay(other)
    rng = random.Random(11)
    other = random.Random(11)
    assert reading_delay("hola", rng) == reading_delay("hola", other)
    rng = random.Random(19)
    other = random.Random(19)
    assert keystroke_delays("python", rng) == keystroke_delays("python", other)
    assert len(keystroke_delays("ab", random.Random(1))) == 2
