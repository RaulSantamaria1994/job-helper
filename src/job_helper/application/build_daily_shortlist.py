from collections.abc import Callable
from dataclasses import dataclass

from job_helper.application.criteria_source import CriteriaSource
from job_helper.application.offer_source import OfferSource
from job_helper.application.offer_state_store import OfferStateStore
from job_helper.application.profile_source import ProfileSource
from job_helper.application.run_brake import RunBrake
from job_helper.application.semantic_memory import OfferMemory, SemanticMemory
from job_helper.domain.fit_score import score_offer
from job_helper.domain.offer_state import OfferState, TrackedOffer
from job_helper.domain.profile_terms import parse_profile_terms
from job_helper.domain.shortlist import Shortlist, select_shortlist, to_scored_offer
from job_helper.domain.volume_budget import volume_budget


@dataclass(frozen=True, slots=True)
class BuildDailyShortlistCommand:
    pass


def build_daily_shortlist(
    *,
    profile: ProfileSource,
    criteria: CriteriaSource,
    offers: OfferSource,
    states: OfferStateStore,
    memory: SemanticMemory,
    new_brake: Callable[[], RunBrake],
):
    def execute(command: BuildDailyShortlistCommand) -> Shortlist:
        del command
        profile_text = profile.load()
        loaded = criteria.load()
        brake = new_brake()
        brake.start(limits=loaded.caps)
        budget = volume_budget(loaded.caps)
        seen = states.load_known_ids()
        collected, used = offers.collect_offers(
            loaded.queries,
            criteria=loaded,
            seen_ids=seen,
            brake=brake,
            budget=budget,
        )
        terms = parse_profile_terms(profile_text)
        scored = []
        remembered: list[OfferMemory] = []
        for offer in collected:
            breakdown = score_offer(offer, terms, loaded)
            entry = to_scored_offer(offer, breakdown)
            scored.append(entry)
            remembered.append(
                OfferMemory(
                    linkedin_id=offer.linkedin_id,
                    title=offer.title,
                    company=offer.company,
                    url=offer.url,
                    description=offer.description,
                    total=entry.breakdown.total,
                )
            )
        memory.remember_profile(profile_text)
        for record in remembered:
            memory.remember_offer(record)
        shortlist = select_shortlist(tuple(scored), min_fit=loaded.caps.min_fit).model_copy(
            update={
                "cards_seen": used.cards_seen,
                "offers_opened": used.offers_opened,
                "offers_evaluated": len(scored),
            }
        )
        brake.finish(result="completed")
        if scored:
            states.promote_new_to_seen()
        for entry in scored:
            states.save_offer(
                TrackedOffer(
                    linkedin_id=entry.linkedin_id,
                    state=OfferState.NEW,
                    title=entry.title,
                    company=entry.company,
                    url=entry.url,
                    location=entry.location,
                    description=entry.description,
                    fit_score=entry.breakdown.total,
                )
            )
        return shortlist

    return execute
