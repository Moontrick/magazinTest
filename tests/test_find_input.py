from __future__ import annotations

import logging

import allure
import pytest

from pages.sofa_product_page import SofaProductPage, mm_numeric
from pages.sofas_catalog_page import SofasCatalogPage

logger = logging.getLogger(__name__)

@allure.feature("Каталог")
@allure.story("Поиск")
@pytest.mark.catalog
@pytest.mark.detail
def test_find_input(page) -> None:
    catalog = SofasCatalogPage(page)
    expected_name = "Бостон"
    logger.info("Тест 4: НАЧАЛО")

    with allure.step("Перейти на страницу каталога"):
        catalog.open()
        catalog.wait_for_network_quiet()
        
    logger.info("Тест 4: Вводим запрос и ищем товары")
    with allure.step("Вводим запрос и ищем товары"):
        catalog.search(expected_name)

    logger.info("Тест 4: Ищем совпадения в результатах поиска")
    with allure.step("Ищем совпадения в результатах поиска"):
        products = catalog.get_search_results()
        found = any(expected_name.lower() in p.name.lower() for p in products)

    assert found, f"На странице нет товаров, содержащих '{expected_name}'"

    logger.info("Тест 4: Товар был найден")
    logger.info("Тест 4: ВЫПОЛНЕНО")