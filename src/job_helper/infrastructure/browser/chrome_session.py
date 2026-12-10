from collections.abc import Callable
from typing import Any

from job_helper.application.browser_session import BrowserSessionError
from job_helper.domain.session_policy import SessionVerdict, decide_session

DEFAULT_CDP_URL = "http://127.0.0.1:9222"


class ChromeSession:
    def __init__(
        self,
        cdp_url: str = DEFAULT_CDP_URL,
        playwright_factory: Callable[[], Any] | None = None,
    ) -> None:
        self._cdp_url = cdp_url
        self._playwright_factory = playwright_factory or _default_playwright
        self._playwright: Any = None
        self._browser: Any = None
        self._context: Any = None

    def connect(self) -> None:
        try:
            self._playwright = self._playwright_factory()
        except Exception as error:
            raise BrowserSessionError(
                f"No se pudo arrancar Playwright: {_first_line(error)}",
                cause=error,
            ) from error
        try:
            self._browser = self._playwright.chromium.connect_over_cdp(self._cdp_url)
        except Exception as error:
            self.close()
            raise BrowserSessionError(
                f"No se pudo conectar con Chrome en {self._cdp_url}: {_first_line(error)}",
                hint=(
                    "Abre Chrome con --remote-debugging-port=9222 "
                    "e inicia sesión en LinkedIn a mano."
                ),
                cause=error,
            ) from error
        context = (
            self._browser.contexts[0] if self._browser.contexts else self._browser.new_context()
        )
        self._context = context
        page = context.pages[0] if context.pages else context.new_page()
        automation = bool(page.evaluate("() => navigator.webdriver"))
        cookies = tuple(cookie["name"] for cookie in context.cookies())
        verdict = decide_session(automation=automation, cookie_names=cookies)
        if verdict is SessionVerdict.AUTOMATION_DETECTED:
            self.close()
            raise BrowserSessionError("Chrome está en modo automatización.")
        if verdict is SessionVerdict.LOGIN_REQUIRED:
            self.close()
            raise BrowserSessionError(
                "No hay sesión de LinkedIn.",
                hint="Inicia sesión a mano en esa ventana de Chrome y reintenta.",
            )

    def new_page(self):
        if self._context is None:
            raise BrowserSessionError("La sesión de Chrome no está conectada.")
        return self._context.new_page()

    def close(self) -> None:
        playwright = self._playwright
        self._browser = None
        self._context = None
        self._playwright = None
        if playwright is not None:
            try:
                playwright.stop()
            except Exception:
                pass


def _first_line(error: BaseException) -> str:
    text = str(error).strip()
    return text.splitlines()[0] if text else type(error).__name__


def _default_playwright():
    from playwright.sync_api import sync_playwright

    return sync_playwright().start()
