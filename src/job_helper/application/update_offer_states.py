from dataclasses import dataclass

from job_helper.application.offer_state_store import OfferStateStore
from job_helper.domain.application_documents import normalize_offer_ids
from job_helper.domain.offer_state import OfferState


@dataclass(frozen=True, slots=True)
class UpdateOfferStatesCommand:
    seen_ids: tuple[str, ...] = ()
    rejected_ids: tuple[str, ...] = ()
    new_ids: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class OfferStateUpdateResult:
    updated: tuple[tuple[str, OfferState], ...] = ()
    unknown_ids: tuple[str, ...] = ()


def update_offer_states(*, states: OfferStateStore):
    def execute(command: UpdateOfferStatesCommand) -> OfferStateUpdateResult:
        batches = (
            (OfferState.SEEN, normalize_offer_ids(command.seen_ids)),
            (OfferState.REJECTED, normalize_offer_ids(command.rejected_ids)),
            (OfferState.NEW, normalize_offer_ids(command.new_ids)),
        )
        _ensure_no_overlap(batches)
        updated: list[tuple[str, OfferState]] = []
        unknown: list[str] = []
        for target_state, ids in batches:
            for linkedin_id in ids:
                if states.get_offer(linkedin_id) is None:
                    unknown.append(linkedin_id)
                    continue
                states.mark_state(linkedin_id, target_state)
                updated.append((linkedin_id, target_state))
        return OfferStateUpdateResult(updated=tuple(updated), unknown_ids=tuple(unknown))

    return execute


def _ensure_no_overlap(batches: tuple[tuple[OfferState, tuple[str, ...]], ...]) -> None:
    seen_targets: dict[str, OfferState] = {}
    conflicts: list[str] = []
    for state, ids in batches:
        for linkedin_id in ids:
            previous = seen_targets.get(linkedin_id)
            if previous is not None and previous is not state:
                conflicts.append(linkedin_id)
            seen_targets[linkedin_id] = state
    if conflicts:
        joined = ", ".join(conflicts)
        raise ValueError(f"Hay IDs repetidos en varios estados a la vez: {joined}")
