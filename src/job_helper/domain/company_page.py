from job_helper.domain.headcount import HeadcountRange
from job_helper.domain.model import DomainModel
from job_helper.domain.offer_detail import detect_headcount, detect_visible_trust
from job_helper.domain.trust import VisibleTrust
from job_helper.domain.visible_html import parse_tree, visible_text


class CompanyPage(DomainModel):
    trust: VisibleTrust
    headcount: HeadcountRange | None = None


def extract_company_page(html: str) -> CompanyPage:
    text = visible_text(parse_tree(html))
    return CompanyPage(trust=detect_visible_trust(text), headcount=detect_headcount(text))
