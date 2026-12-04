from pathlib import Path

from job_helper.application.build_daily_shortlist import BuildDailyShortlistCommand
from job_helper.bootstrap import build_daily_shortlist_service
from job_helper.domain.headcount import HeadcountRange
from job_helper.domain.pay import AnnualPay
from job_helper.domain.seniority import Seniority
from job_helper.domain.trust import VisibleTrust
from job_helper.domain.work_mode import WorkMode
from job_helper.infrastructure.ai.semantic_memory import MemorySettings
from tests.domain.conftest import sample_offer
from tests.infrastructure.test_linkedin_jobs import FakePage


class SilentMem0:
    def add(self, *args, **kwargs):
        del args, kwargs
        return {"results": [{"id": "recuerdo-prueba"}]}

    def delete_all(self, **kwargs) -> None:
        del kwargs


def test_bootstrap_wires_shortlist(tmp_path: Path, monkeypatch) -> None:
    from job_helper.bootstrap import daily_shortlist as module

    monkeypatch.setattr(
        module,
        "LinkedInJobSearch",
        lambda page: _Offers(),
    )
    monkeypatch.setattr(
        module,
        "build_mem0_memory",
        lambda settings, history_db_path: SilentMem0(),
    )
    profile = tmp_path / "profile.md"
    profile.write_text(Path("profile.example.md").read_text(encoding="utf-8"), encoding="utf-8")
    criteria = tmp_path / "criteria.yaml"
    criteria.write_text(Path("criteria.example.yaml").read_text(encoding="utf-8"), encoding="utf-8")
    daily = build_daily_shortlist_service(
        page=FakePage({"jobs/search": "<html></html>"}),
        profile_path=profile,
        criteria_path=criteria,
        data_dir=tmp_path / "data",
        memory=MemorySettings(base_url="https://api.opencode.test/v1", api_key="clave-ficticia"),
    )
    result = daily(BuildDailyShortlistCommand())
    assert result.offers
    assert result.offers[0].breakdown.total >= 63


class _Offers:
    def collect_offers(self, queries, *, criteria, seen_ids, brake, budget):
        del queries, criteria, seen_ids, brake
        return (
            sample_offer(
                description="Python FastAPI PostgreSQL Redis Docker pytest",
                work_mode=WorkMode.REMOTE,
                seniority=Seniority.MID,
                location="Murcia",
                pay=AnnualPay(minimum=52000, maximum=52000),
                headcount=HeadcountRange(minimum=40, maximum=80),
                trust=VisibleTrust(
                    page_verified=True,
                    headcount_visible=True,
                    founding_year=2016,
                ),
            ),
        ), budget
