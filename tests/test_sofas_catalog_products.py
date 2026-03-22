from __future__ import annotations

import logging

import allure
import pytest

from pages.sofas_catalog_page import SofasCatalogPage

logger = logging.getLogger(__name__)


@allure.feature("Каталог")
@allure.story("Диваны в Саратове")
@pytest.mark.catalog
def test_log_all_products_names_prices_and_count(page) -> None:
    catalog = SofasCatalogPage(page)

    with allure.step("Перейти на страницу каталога и дождаться карточек"):
        catalog.open()
        catalog.wait_for_network_quiet()
        catalog.wait_for_product_cards()

    products = catalog.get_all_products()
    total = len(products)

    logger.info("Найдено товаров на странице: %s", total)

    allure.attach(
        "\n".join(f"{p.name} — {p.price_text}" for p in products),
        name="Список товаров (название — цена)",
        attachment_type=allure.attachment_type.TEXT,
    )

    assert total > 0, "На странице не найдено ни одного товара"


@allure.feature("Каталог")
@allure.story("Фильтр по цене")
@pytest.mark.catalog
@pytest.mark.filter
def test_filter_by_price_finds_divan_chb(page) -> None:
    min_rub = 10_000
    max_rub = 15_000
    expected_name_part = "Диван ЧБ"

    catalog = SofasCatalogPage(page)
    logger.info("Тест 1: НАЧАЛО")
    with allure.step(
        f"Открыть каталог с фильтром по цене {min_rub}–{max_rub} ₽ (через URL параметров)"
    ):
        logger.info(
            "Тест 1: Открываем выдачу с фильтром %s–%s",
            min_rub,
            max_rub,
        )
        catalog.open_with_price_filter(min_rub, max_rub)

    product = catalog.find_product_by_name_substring(expected_name_part)
    price_int = (
        catalog.price_to_int_rub(product.price_text) if product else None
    )

    logger.info(
        "Тест 1: После фильтра по цене %s–%s ₽: товар «%s» найден: %s, цена (число): %s",
        min_rub,
        max_rub,
        expected_name_part,
        product is not None,
        price_int,
    )
    logger.info("Тест 1: ВЫПОЛНЕНО")
    assert product is not None, (
        f"В выдаче нет товара с названием, содержащим «{expected_name_part}»"
    )
    assert price_int is not None, "Не удалось разобрать цену товара"
    assert min_rub <= price_int <= max_rub, (
        f"Цена {price_int} ₽ вне диапазона {min_rub}–{max_rub} ₽"
    )

    allure.attach(
        f"{product.name}\n{product.price_text}\n(число: {price_int})",
        name="Найденный товар после фильтра",
        attachment_type=allure.attachment_type.TEXT,
    )
