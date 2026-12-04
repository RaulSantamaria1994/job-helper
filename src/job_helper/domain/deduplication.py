from job_helper.domain.job_offer import JobOffer


def deduplicate_offers(
    offers: tuple[JobOffer, ...],
    seen_ids: frozenset[str] | set[str],
) -> tuple[JobOffer, ...]:
    kept: list[JobOffer] = []
    known = set(seen_ids)
    for offer in offers:
        if offer.linkedin_id in known:
            continue
        known.add(offer.linkedin_id)
        kept.append(offer)
    return tuple(kept)
