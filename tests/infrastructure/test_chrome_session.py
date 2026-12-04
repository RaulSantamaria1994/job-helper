from job_helper.application.browser_session import BrowserSessionError
from job_helper.infrastructure.browser.chrome_session import ChromeSession


class FakeCookies:
    def __init__(self, names: tuple[str, ...]) -> None:
        self.names = names

    def cookies(self):
        return [{"name": name} for name in self.names]


class FakePage:
    def __init__(self, webdriver: bool) -> None:
        self.webdriver = webdriver

    def evaluate(self, script: str):
        del script
        return self.webdriver


class FakeContext:
    def __init__(self, names: tuple[str, ...], webdriver: bool) -> None:
        self._cookies = FakeCookies(names)
        self.pages = [FakePage(webdriver)]

    def cookies(self):
        return self._cookies.cookies()

    def new_page(self):
        return FakePage(False)


class FakeBrowser:
    def __init__(self, context: FakeContext) -> None:
        self.contexts = [context]


class FakePlaywright:
    def __init__(self, browser: FakeBrowser) -> None:
        self.chromium = self
        self.browser = browser
        self.stopped = False

    def connect_over_cdp(self, url: str):
        del url
        return self.browser

    def stop(self) -> None:
        self.stopped = True


def test_connect_accepts_session_cookie_without_launching() -> None:
    playwright = FakePlaywright(FakeBrowser(FakeContext(("li_at",), False)))
    session = ChromeSession(playwright_factory=lambda: playwright)
    session.connect()
    page = session.new_page()
    assert page is not None
    session.close()
    assert playwright.stopped


def test_connect_asks_for_manual_login() -> None:
    playwright = FakePlaywright(FakeBrowser(FakeContext(("other",), False)))
    session = ChromeSession(playwright_factory=lambda: playwright)
    try:
        session.connect()
        raise AssertionError("expected BrowserSessionError")
    except BrowserSessionError as error:
        assert error.hint is not None
        assert "mano" in error.hint
