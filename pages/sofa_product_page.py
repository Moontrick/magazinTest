from __future__ import annotations

import re

import allure
from playwright.sync_api import Page

from pages.base_page import BasePage


def mm_numeric(value: str) -> int | None:
    if not value or not value.strip():
        return None
    digits = re.sub(r"\D", "", value)
    return int(digits) if digits else None


class SofaProductPage(BasePage):

    _BLOCK_PARAMS = "#singleProdParam"
    _TAB_PARAMS = "#singleProdParamTab"

    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @allure.step("Дождаться блока характеристик и при необходимости открыть вкладку")
    def ensure_params_block_visible(self) -> None:
        block = self._page.locator(self._BLOCK_PARAMS)
        if block.is_visible():
            self.expect_visible(block)
            return
        tab = self._page.locator(self._TAB_PARAMS)
        if tab.count():
            tab.first.click()
        self.expect_visible(self._page.locator(self._BLOCK_PARAMS))

    @allure.step("Прочитать значение из таблицы характеристик по подписи строки")
    def get_table_param_value(self, label_part: str) -> str:
        self.ensure_params_block_visible()
        rows = self._page.locator(f"{self._BLOCK_PARAMS} table tbody tr")
        for i in range(rows.count()):
            row = rows.nth(i)
            tds = row.locator("td")
            if tds.count() < 2:
                continue
            key = tds.nth(0).inner_text().strip()
            if label_part.casefold() in key.casefold():
                return tds.nth(1).inner_text().strip()
        raise AssertionError(
            f"В таблице характеристик нет строки с подписью, содержащей «{label_part}»"
        )

    @allure.step("Проверить заголовок страницы / название товара")
    def expect_product_title_contains(self, substring: str) -> None:
        """На странице товара название обычно в h1."""
        h1 = self._page.locator("h1").first
        self.expect_visible(h1)
        text = h1.inner_text()
        assert substring.casefold() in text.casefold(), (
            f"В заголовке страницы нет «{substring}»: {text!r}"
        )
