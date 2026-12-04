from enum import StrEnum


class CompanyPeek(StrEnum):
    NOT_NEEDED = "not_needed"
    OPENED = "opened"
    SKIPPED_NO_BUDGET = "skipped_no_budget"
    NO_COMPANY_URL = "no_company_url"
