from job_helper.domain.risk_signal import RiskSignal, detect_risk
from job_helper.domain.session_policy import SessionVerdict, decide_session


def test_webdriver_wins_over_session_cookie() -> None:
    verdict = decide_session(automation=True, cookie_names=("li_at",))
    assert verdict is SessionVerdict.AUTOMATION_DETECTED


def test_missing_cookie_asks_for_manual_login() -> None:
    verdict = decide_session(automation=False, cookie_names=("other",))
    assert verdict is SessionVerdict.LOGIN_REQUIRED


def test_captcha_beats_other_signals() -> None:
    signal = detect_risk(
        url="https://www.linkedin.com/checkpoint/challenge",
        title="Sign in",
    )
    assert signal is RiskSignal.CAPTCHA


def test_closed_session_from_authwall() -> None:
    signal = detect_risk(url="https://www.linkedin.com/authwall", title="Bienvenido")
    assert signal is RiskSignal.SESSION_CLOSED
