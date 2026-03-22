from __future__ import annotations

import logging

import allure
import pytest

from pages.sofa_product_page import SofaProductPage, mm_numeric
from pages.sofas_catalog_page import SofasCatalogPage

logger = logging.getLogger(__name__)


@allure.feature("Каталог")
@allure.story("Карточка товара и характеристики")
@pytest.mark.catalog
@pytest.mark.detail
def test_add_to_favorites(page) -> None:
    catalog = SofasCatalogPage(page)
    logger.info("Тест 3: НАЧАЛО")
    
    with allure.step("Перейти на страницу каталога и дождаться карточек"):
        catalog.open()
        catalog.wait_for_network_quiet()
        catalog.wait_for_product_cards()

    products = catalog.get_all_products()
    logger.info(products[0])
    
    logger.info('ТЕСТ 3: Кликаем на избранное для первой карточки')
    with allure.step("Добавить в избранное первую карточку"):
        catalog.click_favorite_by_href(products[0].href)
    
    logger.info('ТЕСТ 3: клик прошел, статус поменялся')

    logger.info('ТЕСТ 3: Переходим на страницу избранного')
    assert catalog.open_favorites_and_check(products[0].href), "Товар не появился в избранном"
    logger.info('ТЕСТ 3: Товар найден в избранном')
    logger.info('ТЕСТ 3: ВЫПОЛНЕНО')