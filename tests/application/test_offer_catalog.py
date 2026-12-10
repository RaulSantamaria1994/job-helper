import pytest

from job_helper.application.list_offers import ListOffersCommand, list_offers
from job_helper.application.update_offer_states import (
    UpdateOfferStatesCommand,
    update_offer_states,
)
from job_helper.domain.offer_state import OfferState, TrackedOffer
from tests.application.test_build_daily_shortlist import MemoryStates
from tests.application.test_tailor_documents import MemoryStore


def test_list_offers_groups_by_state_and_reports_documents() -> None:
    states = MemoryStates()
    states.save_offer(
        TrackedOffer(
            linkedin_id="10",
            state=OfferState.NEW,
            title="AI Engineer",
            company="BCNC",
            url="https://www.linkedin.com/jobs/view/10",
            fit_score=79,
        )
    )
    states.save_offer(TrackedOffer(linkedin_id="20", state=OfferState.SEEN))
    states.save_offer(
        TrackedOffer(
            linkedin_id="30",
            state=OfferState.REJECTED,
            title="Data Scientist",
            company="IT Partner",
            fit_score=56,
        )
    )
    store = MemoryStore()
    store.save_cv("10", "# CV")
    store.save_cover_letter("30", "Hola")

    catalog = list_offers(states=states, store=store)(ListOffersCommand())

    assert [item.linkedin_id for item in catalog.new] == ["10"]
    assert catalog.new[0].has_cv is True
    assert catalog.new[0].has_cover_letter is False
    assert [item.linkedin_id for item in catalog.seen] == ["20"]
    assert catalog.seen[0].url == "https://www.linkedin.com/jobs/view/20"
    assert [item.linkedin_id for item in catalog.rejected] == ["30"]
    assert catalog.rejected[0].has_cover_letter is True


def test_update_offer_states_marks_known_offers_and_reports_unknown() -> None:
    states = MemoryStates()
    states.save_offer(TrackedOffer(linkedin_id="10", state=OfferState.NEW, title="AI"))
    states.save_offer(TrackedOffer(linkedin_id="20", state=OfferState.NEW, title="Data"))

    result = update_offer_states(states=states)(
        UpdateOfferStatesCommand(
            seen_ids=("10",),
            rejected_ids=("20", "999"),
        )
    )

    assert result.updated == (("10", OfferState.SEEN), ("20", OfferState.REJECTED))
    assert result.unknown_ids == ("999",)
    assert states.get_offer("10").state is OfferState.SEEN
    assert states.get_offer("20").state is OfferState.REJECTED
    assert states.get_offer("10").title == "AI"


def test_update_offer_states_rejects_conflicting_ids() -> None:
    states = MemoryStates()
    with pytest.raises(ValueError, match="10"):
        update_offer_states(states=states)(
            UpdateOfferStatesCommand(seen_ids=("10",), rejected_ids=("10",))
        )
