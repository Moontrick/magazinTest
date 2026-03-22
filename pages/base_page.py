from playwright.sync_api import Page, expect

from core.config import DEFAULT_TIMEOUT_MS


class BasePage:
    def __init__(self, page: Page) -> None:
        self._page = page
        self._timeout_ms = DEFAULT_TIMEOUT_MS

    @property
    def page(self) -> Page:
        return self._page

    def wait_for_dom_ready(self) -> None:
        """Явное ожидание загрузки DOM."""
        self._page.wait_for_load_state("domcontentloaded")

    def wait_for_network_quiet(self) -> None:
        """Ожидание завершения сетевой активности."""
        try:
            self._page.wait_for_load_state("networkidle", timeout=self._timeout_ms)
        except Exception:
            self._page.wait_for_load_state("domcontentloaded")

    def expect_visible(self, locator) -> None:
        expect(locator).to_be_visible(timeout=self._timeout_ms)
