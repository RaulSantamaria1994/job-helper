from job_helper.domain.criteria import Caps
from job_helper.domain.model import DomainModel

HARD_MAX_SEARCHES = 2
HARD_MAX_OFFERS_OPENED = 12
HARD_MAX_COMPANY_PAGES = 2


class VolumeBudget(DomainModel):
    searches_used: int = 0
    offers_opened: int = 0
    company_pages: int = 0
    cards_seen: int = 0
    max_searches: int
    max_offers_opened: int
    max_company_pages: int

    def search_limit_reached(self) -> bool:
        return self.searches_used >= self.max_searches

    def offer_limit_reached(self) -> bool:
        return self.offers_opened >= self.max_offers_opened

    def company_limit_reached(self) -> bool:
        return self.company_pages >= self.max_company_pages

    def record_search(self) -> "VolumeBudget":
        return self.model_copy(update={"searches_used": self.searches_used + 1})

    def record_offer_opened(self) -> "VolumeBudget":
        return self.model_copy(update={"offers_opened": self.offers_opened + 1})

    def record_cards_seen(self, count: int) -> "VolumeBudget":
        return self.model_copy(update={"cards_seen": self.cards_seen + max(count, 0)})

    def record_company_page(self) -> "VolumeBudget":
        return self.model_copy(update={"company_pages": self.company_pages + 1})


def volume_budget(caps: Caps) -> VolumeBudget:
    return VolumeBudget(
        max_searches=clip_cap(caps.searches, HARD_MAX_SEARCHES),
        max_offers_opened=clip_cap(caps.offers_opened, HARD_MAX_OFFERS_OPENED),
        max_company_pages=clip_cap(caps.company_pages, HARD_MAX_COMPANY_PAGES),
    )


def clip_budget(budget: VolumeBudget) -> VolumeBudget:
    return VolumeBudget(
        searches_used=max(budget.searches_used, 0),
        offers_opened=max(budget.offers_opened, 0),
        company_pages=max(budget.company_pages, 0),
        cards_seen=max(budget.cards_seen, 0),
        max_searches=clip_cap(budget.max_searches, HARD_MAX_SEARCHES),
        max_offers_opened=clip_cap(budget.max_offers_opened, HARD_MAX_OFFERS_OPENED),
        max_company_pages=clip_cap(budget.max_company_pages, HARD_MAX_COMPANY_PAGES),
    )


def clip_cap(value: int, hard_max: int) -> int:
    if value < 0:
        return 0
    return min(value, hard_max)
