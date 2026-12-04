from pathlib import Path

import yaml

from job_helper.domain.criteria import (
    Caps,
    Criteria,
    HardFilters,
    Query,
    Rules,
    SalaryWanted,
    Scoring,
    Wants,
)
from job_helper.domain.headcount import HeadcountRange
from job_helper.domain.posted import PostedWindow
from job_helper.domain.seniority import Seniority
from job_helper.domain.trust import TrustCue
from job_helper.domain.work_mode import WorkMode


class CriteriaLoadError(Exception):
    def __init__(self, path: Path, *, field: str, cause: BaseException | None = None) -> None:
        super().__init__(f"No se pudieron cargar los criterios ({field}).")
        self.path = path
        self.field = field
        if cause is not None:
            self.__cause__ = cause


def load_criteria(path: Path | None = None) -> Criteria:
    target = path or Path("criteria.yaml")
    try:
        raw_text = target.read_text(encoding="utf-8")
    except OSError as error:
        raise CriteriaLoadError(target, field="path", cause=error) from error
    try:
        payload = yaml.safe_load(raw_text)
    except yaml.YAMLError as error:
        raise CriteriaLoadError(target, field="yaml", cause=error) from error
    if not isinstance(payload, dict):
        raise CriteriaLoadError(target, field="root")
    try:
        return _to_criteria(payload)
    except (KeyError, TypeError, ValueError) as error:
        field = getattr(error, "args", ["unknown"])[0] if error.args else "unknown"
        raise CriteriaLoadError(target, field=str(field), cause=error) from error


class FileCriteriaSource:
    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> Criteria:
        return load_criteria(self._path)


def _to_criteria(payload: dict) -> Criteria:
    queries = tuple(_to_query(item) for item in payload["queries"])
    wants_raw = payload["wants"]
    scoring_raw = payload["scoring"]
    caps_raw = payload["caps"]
    filters_raw = payload["hard_filters"]
    rules_raw = payload.get("rules", {})
    return Criteria(
        queries=queries,
        languages_ok=tuple(payload["languages_ok"]),
        hard_filters=HardFilters(
            title=tuple(filters_raw.get("title", ())),
            description=tuple(filters_raw.get("description", ())),
            techs=tuple(filters_raw.get("techs", ())),
            seniority=tuple(Seniority(item) for item in filters_raw.get("seniority", ())),
            employers=tuple(filters_raw.get("employers", ())),
            industries=tuple(filters_raw.get("industries", ())),
            contracts=tuple(filters_raw.get("contracts", ())),
            required_language=tuple(filters_raw.get("required_language", ())),
        ),
        wants=Wants(
            seniority=Seniority(wants_raw["seniority"]),
            locations=tuple(wants_raw["locations"]),
            work_mode=WorkMode(wants_raw["work_mode"]),
            salary=SalaryWanted(
                minimum=int(wants_raw["salary"]["minimum"]),
                desired=int(wants_raw["salary"]["desired"]),
            ),
            company_headcount=tuple(
                HeadcountRange(minimum=int(item["min"]), maximum=int(item["max"]))
                for item in wants_raw.get("company_headcount", ())
            ),
            trust_cues=tuple(TrustCue(item) for item in wants_raw.get("trust_cues", ())),
        ),
        scoring=Scoring(
            stack=int(scoring_raw["stack"]),
            seniority=int(scoring_raw["seniority"]),
            work_mode=int(scoring_raw["work_mode"]),
            salary=int(scoring_raw["salary"]),
            trust=int(scoring_raw["trust"]),
            headcount=int(scoring_raw["headcount"]),
        ),
        caps=Caps(
            searches=int(caps_raw["searches"]),
            offers_opened=int(caps_raw["offers_opened"]),
            company_pages=int(caps_raw["company_pages"]),
            min_fit=int(caps_raw["min_fit"]),
        ),
        rules=Rules(
            missing_salary_is_neutral=bool(rules_raw.get("missing_salary_is_neutral", True)),
            missing_headcount_is_neutral=bool(rules_raw.get("missing_headcount_is_neutral", True)),
            skip_company_page_if_signals_present=bool(
                rules_raw.get("skip_company_page_if_signals_present", True)
            ),
        ),
    )


def _to_query(item: dict) -> Query:
    modes = item.get("work_modes", ("remote",))
    if isinstance(modes, str):
        modes = (modes,)
    return Query(
        keywords=str(item["keywords"]),
        locations=tuple(item.get("locations", ())),
        work_modes=tuple(WorkMode(mode) for mode in modes),
        posted=PostedWindow(item.get("posted", PostedWindow.LAST_24H)),
    )
