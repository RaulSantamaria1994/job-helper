from enum import StrEnum
from urllib.parse import urlsplit


class RiskSignal(StrEnum):
    CAPTCHA = "captcha"
    UNUSUAL_ACTIVITY = "unusual_activity"
    SESSION_CLOSED = "session_closed"


def detect_risk(*, url: str, title: str) -> RiskSignal | None:
    path = urlsplit(url).path.casefold()
    heading = title.casefold()
    if "/checkpoint" in path or "captcha" in heading or "checkpoint" in heading:
        return RiskSignal.CAPTCHA
    if "unusual activity" in heading or "restricted" in heading or "suspicious activity" in heading:
        return RiskSignal.UNUSUAL_ACTIVITY
    if (
        "/login" in path
        or "/authwall" in path
        or "sign in" in heading
        or "inicia sesión" in heading
    ):
        return RiskSignal.SESSION_CLOSED
    return None
