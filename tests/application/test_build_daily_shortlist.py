import pytest

from job_helper.application.build_daily_shortlist import (
    BuildDailyShortlistCommand,
    build_daily_shortlist,
)
from job_helper.application.run_brake import build_run_brake
from job_helper.application.semantic_memory import OfferMemory
from job_helper.domain.headcount import HeadcountRange
from job_helper.domain.job_offer import JobOffer
from job_helper.domain.offer_state import OfferState, TrackedOffer
from job_helper.domain.pay import AnnualPay
from job_helper.domain.seniority import Seniority
from job_helper.domain.trust import VisibleTrust
from job_helper.domain.volume_budget import volume_budget
from job_helper.domain.work_mode import WorkMode
from tests.application.test_run_brake import MemoryBlocker, MemoryLog
from tests.domain.conftest import sample_criteria, sample_offer

_PROFILE = """## Caja de herramientas

Python, FastAPI, PostgreSQL

## En curso

Kafka
"""


class FixedProfile:
    def load(self) -> str:
        return _PROFILE


class FixedCriteria:
    def load(self):
        return sample_criteria()


class MemoryStates:
    def __init__(self) -> None:
        self.offers: dict[str, TrackedOffer] = {}
        self.marked: list[tuple[str, OfferState]] = []

    def load_known_ids(self) -> set[str]:
        return set(self.offers)

    def mark_state(self, linkedin_id: str, state: OfferState) -> None:
        previous = self.offers.get(linkedin_id)
        if previous is None:
            self.offers[linkedin_id] = TrackedOffer(linkedin_id=linkedin_id, state=state)
        else:
            self.offers[linkedin_id] = previous.model_copy(update={"state": state})
        self.marked.append((linkedin_id, state))

    def save_offer(self, offer: TrackedOffer) -> None:
        self.offers[offer.linkedin_id] = offer
        self.marked.append((offer.linkedin_id, offer.state))

    def get_offer(self, linkedin_id: str) -> TrackedOffer | None:
        return self.offers.get(linkedin_id)

    def list_offers(self) -> tuple[TrackedOffer, ...]:
        return tuple(self.offers.values())

    def promote_new_to_seen(self) -> None:
        for linkedin_id, offer in list(self.offers.items()):
            if offer.state is OfferState.NEW:
                self.offers[linkedin_id] = offer.model_copy(update={"state": OfferState.SEEN})


class FixedOffers:
    def __init__(self, collected) -> None:
        self.collected = collected

    def collect_offers(self, queries, *, criteria, seen_ids, brake, budget):
        del queries, criteria, seen_ids, brake
        return self.collected, budget


class MemorySink:
    def __init__(self) -> None:
        self.profiles: list[str] = []
        self.offers: list[OfferMemory] = []

    def remember_profile(self, text: str) -> None:
        self.profiles.append(text)

    def remember_offer(self, record: OfferMemory) -> None:
        self.offers.append(record)


class FailingMemory(MemorySink):
    def remember_offer(self, record: OfferMemory) -> None:
        del record
        raise RuntimeError("memoria no disponible")


def _fit() -> JobOffer:
    return sample_offer(
        linkedin_id="1",
        title="Backend Python",
        description="Python FastAPI PostgreSQL",
        work_mode=WorkMode.REMOTE,
        seniority=Seniority.MID,
        location="Murcia",
        pay=AnnualPay(minimum=52000, maximum=52000),
        headcount=HeadcountRange(minimum=40, maximum=80),
        trust=VisibleTrust(page_verified=True, headcount_visible=True, founding_year=2016),
        hiring_contact="Nuria Coll",
    )


def test_shortlist_marks_seen_and_remembers_scored_offers() -> None:
    good = _fit()
    weak = sample_offer(
        linkedin_id="2",
        title="Otra",
        description="Oficina y café",
        work_mode=WorkMode.ONSITE,
        location="Madrid",
    )
    states = MemoryStates()
    log = MemoryLog()
    memory = MemorySink()
    execute = build_daily_shortlist(
        profile=FixedProfile(),
        criteria=FixedCriteria(),
        offers=FixedOffers((good, weak)),
        states=states,
        memory=memory,
        new_brake=lambda: build_run_brake(MemoryBlocker(), log),
    )
    result = execute(BuildDailyShortlistCommand())
    assert [item.linkedin_id for item in result.offers] == ["1"]
    assert {item[0] for item in states.marked} == {"1", "2"}
    assert states.offers["1"].state is OfferState.NEW
    assert states.offers["2"].state is OfferState.NEW
    assert "hiring_contact" not in TrackedOffer.model_fields
    assert log.entries[0].result == "completed"
    assert memory.profiles == [_PROFILE]
    assert {record.linkedin_id for record in memory.offers} == {"1", "2"}
    assert "hiring_contact" not in memory.offers[0].__dataclass_fields__
    assert "Nuria Coll" not in (memory.offers[0].description or "")


def test_new_run_promotes_previous_new_offers_to_seen_and_keeps_rejected() -> None:
    states = MemoryStates()
    states.save_offer(TrackedOffer(linkedin_id="10", state=OfferState.NEW, title="Anterior"))
    states.save_offer(TrackedOffer(linkedin_id="11", state=OfferState.REJECTED, title="Descartada"))
    execute = build_daily_shortlist(
        profile=FixedProfile(),
        criteria=FixedCriteria(),
        offers=FixedOffers((_fit(),)),
        states=states,
        memory=MemorySink(),
        new_brake=lambda: build_run_brake(MemoryBlocker(), MemoryLog()),
    )
    execute(BuildDailyShortlistCommand())
    assert states.offers["10"].state is OfferState.SEEN
    assert states.offers["11"].state is OfferState.REJECTED
    assert states.offers["1"].state is OfferState.NEW


def test_seen_is_marked_only_after_memory_succeeds() -> None:
    states = MemoryStates()
    execute = build_daily_shortlist(
        profile=FixedProfile(),
        criteria=FixedCriteria(),
        offers=FixedOffers((_fit(),)),
        states=states,
        memory=FailingMemory(),
        new_brake=lambda: build_run_brake(MemoryBlocker(), MemoryLog()),
    )
    with pytest.raises(RuntimeError, match="memoria no disponible"):
        execute(BuildDailyShortlistCommand())
    assert states.marked == []


def test_volume_budget_is_created_from_caps() -> None:
    budget = volume_budget(sample_criteria().caps)
    assert budget.max_searches == 2
    assert budget.max_offers_opened == 8


class CountingOffers(FixedOffers):
    def collect_offers(self, queries, *, criteria, seen_ids, brake, budget):
        del queries, criteria, seen_ids, brake
        counted = budget.record_cards_seen(7).record_offer_opened().record_offer_opened()
        return self.collected, counted


def test_shortlist_reports_what_the_run_saw() -> None:
    execute = build_daily_shortlist(
        profile=FixedProfile(),
        criteria=FixedCriteria(),
        offers=CountingOffers((_fit(),)),
        states=MemoryStates(),
        memory=MemorySink(),
        new_brake=lambda: build_run_brake(MemoryBlocker(), MemoryLog()),
    )
    result = execute(BuildDailyShortlistCommand())
    assert result.cards_seen == 7
    assert result.offers_opened == 2
    assert result.offers_evaluated == 1
