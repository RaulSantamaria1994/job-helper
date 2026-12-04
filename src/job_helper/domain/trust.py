from enum import StrEnum

from job_helper.domain.model import DomainModel


class TrustCue(StrEnum):
    PAGE_VERIFIED = "page_verified"
    HEADCOUNT_VISIBLE = "headcount_visible"
    FOUNDING_YEAR = "founding_year"
    STAFFING_AGENCY = "staffing_agency"
    REPOSTED = "reposted"
    NOT_STAFFING_AGENCY = "not_staffing_agency"
    NOT_REPOSTED = "not_reposted"


class VisibleTrust(DomainModel):
    page_verified: bool = False
    headcount_visible: bool = False
    founding_year: int | None = None
    staffing_agency: bool = False
    reposted: bool = False

    def any_visible(self) -> bool:
        return (
            self.page_verified
            or self.headcount_visible
            or self.founding_year is not None
            or self.staffing_agency
            or self.reposted
        )

    def labels(self) -> tuple[str, ...]:
        found: list[str] = []
        if self.page_verified:
            found.append(TrustCue.PAGE_VERIFIED.value)
        if self.headcount_visible:
            found.append(TrustCue.HEADCOUNT_VISIBLE.value)
        if self.founding_year is not None:
            found.append(TrustCue.FOUNDING_YEAR.value)
        if self.staffing_agency:
            found.append(TrustCue.STAFFING_AGENCY.value)
        if self.reposted:
            found.append(TrustCue.REPOSTED.value)
        return tuple(found)
