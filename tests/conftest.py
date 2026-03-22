from __future__ import annotations

import logging
import re
from datetime import datetime

import allure
import pytest
from playwright.sync_api import Page, sync_playwright
import pytest
from core.config import LOG_FILE, SCREENSHOTS_DIR, ensure_log_directories

pytest_plugins = ["pytest_playwright"]

_LOG_FMT = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
_LOG_DATEFMT = "%Y-%m-%d %H:%M:%S"

@pytest.fixture(scope="function")
def page(browser):
    context = browser.new_context()
    page = context.new_page()
    yield page
    context.close()

def _configure_logging() -> None:
    """Логи в консоль и в `logs/autotest.log` (UTF-8)."""
    ensure_log_directories()

    root = logging.getLogger()
    root.setLevel(logging.INFO)

    for h in list(root.handlers):
        root.removeHandler(h)

    formatter = logging.Formatter(_LOG_FMT, datefmt=_LOG_DATEFMT)

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    root.addHandler(file_handler)
    root.addHandler(console_handler)


def pytest_configure(config: pytest.Config) -> None:
    _configure_logging()
    log = logging.getLogger(__name__)


def _safe_filename_part(text: str) -> str:
    return re.sub(r"[^\w\-.]+", "_", text)[:180]


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call) -> None:
    """При падении теста: скриншот в `logs/screenshots/` и вложение в Allure."""
    outcome = yield
    rep = outcome.get_result()
    if rep.when != "call" or not rep.failed:
        return

    page = item.funcargs.get("page")
    if page is None:
        return

    log = logging.getLogger(__name__)
    ensure_log_directories()

    try:
        png = page.screenshot(full_page=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        fname = f"{_safe_filename_part(item.nodeid)}_{stamp}.png"
        path = SCREENSHOTS_DIR / fname
        path.write_bytes(png)
        log.info("Скриншот при падении теста сохранён: %s", path)

        allure.attach(
            png,
            name="Скриншот при падении теста",
            attachment_type=allure.attachment_type.PNG,
        )
    except Exception:
        log.exception("Не удалось сделать или сохранить скриншот при падении теста")
