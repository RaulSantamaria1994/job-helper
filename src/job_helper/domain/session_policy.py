from enum import StrEnum

LINKEDIN_SESSION_COOKIE = "li_at"
LOCAL_BIND_HOST = "127.0.0.1"


class SessionVerdict(StrEnum):
    ACCEPTED = "accepted"
    AUTOMATION_DETECTED = "automation_detected"
    LOGIN_REQUIRED = "login_required"


def decide_session(*, automation: bool, cookie_names: tuple[str, ...]) -> SessionVerdict:
    if automation:
        return SessionVerdict.AUTOMATION_DETECTED
    names = {name.casefold() for name in cookie_names}
    if LINKEDIN_SESSION_COOKIE in names:
        return SessionVerdict.ACCEPTED
    return SessionVerdict.LOGIN_REQUIRED
