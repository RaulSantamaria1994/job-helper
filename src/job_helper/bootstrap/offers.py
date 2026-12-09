from collections.abc import Sequence
from pathlib import Path

from job_helper.application.list_offers import (
    ListedOffers,
    ListOffersCommand,
)
from job_helper.application.list_offers import (
    list_offers as build_list_offers,
)
from job_helper.application.update_offer_states import (
    OfferStateUpdateResult,
    UpdateOfferStatesCommand,
)
from job_helper.application.update_offer_states import (
    update_offer_states as build_update_offer_states,
)
from job_helper.domain.application_documents import normalize_offer_ids
from job_helper.infrastructure.storage.application_documents import FileApplicationStore
from job_helper.infrastructure.storage.offer_state import SqliteOfferStateStore


def build_list_offers_service(*, data_dir: Path):
    return build_list_offers(
        states=SqliteOfferStateStore(data_dir / "offer-state.sqlite"),
        store=FileApplicationStore(data_dir / "applications"),
    )


def list_offers(*, data_dir: Path) -> ListedOffers:
    service = build_list_offers_service(data_dir=data_dir)
    return service(ListOffersCommand())


def build_update_offer_states_service(*, data_dir: Path):
    return build_update_offer_states(
        states=SqliteOfferStateStore(data_dir / "offer-state.sqlite"),
    )


def update_offer_states(
    *,
    seen_ids: Sequence[str | int] = (),
    rejected_ids: Sequence[str | int] = (),
    new_ids: Sequence[str | int] = (),
    data_dir: Path,
) -> OfferStateUpdateResult:
    service = build_update_offer_states_service(data_dir=data_dir)
    return service(
        UpdateOfferStatesCommand(
            seen_ids=normalize_offer_ids(seen_ids),
            rejected_ids=normalize_offer_ids(rejected_ids),
            new_ids=normalize_offer_ids(new_ids),
        )
    )
