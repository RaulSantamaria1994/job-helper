from job_helper.bootstrap import chrome_is_reachable


def test_chrome_reachable_is_false_when_nothing_listens() -> None:
    assert chrome_is_reachable("http://127.0.0.1:1") is False


def test_run_daily_shortlist_leaves_the_asyncio_loop(monkeypatch, tmp_path) -> None:
    import asyncio

    from job_helper.bootstrap import daily_shortlist as module
    from job_helper.bootstrap import run_daily_shortlist

    seen: list[bool] = []

    def fake_run(**kwargs):
        del kwargs
        try:
            asyncio.get_running_loop()
            seen.append(True)
        except RuntimeError:
            seen.append(False)
        return "shortlist"

    monkeypatch.setattr(module, "_run_daily_shortlist", fake_run)

    async def inside_loop():
        return run_daily_shortlist(
            profile_path=tmp_path / "p.md",
            criteria_path=tmp_path / "c.yaml",
            data_dir=tmp_path,
        )

    assert asyncio.run(inside_loop()) == "shortlist"
    assert seen == [False]
