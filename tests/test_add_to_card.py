from __future__ import annotations

import logging
import re

import allure
import pytest

from pages.sofa_product_page import SofaProductPage, mm_numeric
from pages.sofas_catalog_page import SofasCatalogPage

logger = logging.getLogger(__name__)


@allure.feature("Каталог")
@allure.story("Карточка товара и характеристики")
@pytest.mark.catalog
@pytest.mark.detail
def test_add_to_card(page) -> None:
    catalog = SofasCatalogPage(page)
    logger.info("Тест 5: НАЧАЛО")
    
    with allure.step("Перейти на страницу каталога и дождаться карточек"):
        catalog.open()
        catalog.wait_for_network_quiet()
        catalog.wait_for_product_cards()

    products = catalog.get_all_products()
    logger.info(products[0])
    
    logger.info('ТЕСТ 5: Запоминаем цену товара')    
    product_price = catalog.price_to_int_rub(products[0].price_text)
 
    logger.info('ТЕСТ 5: Добавляем товар в корзину')
    with allure.step("Добавляем товар в корзину"):
        catalog.click_add_by_href(products[0].href)

    logger.info('ТЕСТ 5: Проверяем цену в корзине')  
    with allure.step("Проверяем цену в корзине"):
        cart_total = catalog.get_cart_total()
        logger.info(f"ТЕСТ 5: Итого в корзине: {cart_total} ₽")
        assert product_price == cart_total, (
            f"ТЕСТ 5: Цена товара ({product_price} ₽) не совпадает с итогом в корзине ({cart_total} ₽)"
        )
    logger.info('ТЕСТ 5: Цена совпала!')  
    logger.info('ТЕСТ 5: клик прошел')
