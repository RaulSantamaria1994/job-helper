from job_helper.bootstrap import chrome_is_reachable


def test_chrome_reachable_is_false_when_nothing_listens() -> None:
    assert chrome_is_reachable("http://127.0.0.1:1") is False
