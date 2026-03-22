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
def test_log_width_of_divan(page) -> None:
    """
    Открыть «Диваны», найти модель в списке, перейти по ссылке,
    на странице товара сравнить ширину и глубину с теми, что были в списке.
    """
    name_part = "Диван ЧБ"

    catalog = SofasCatalogPage(page)
    logger.info("Тест 2: НАЧАЛО")
    with allure.step("Открыть каталог диванов и прочитать карточку в списке"):
        logger.info("Тест 2: Открываем каталог диванов")
        catalog.open()
        catalog.wait_for_network_quiet()
        catalog.wait_for_product_cards()

        product = catalog.find_product_by_name_substring(name_part)
        assert product is not None, (
            f"В выдаче нет товара с названием, содержащим «{name_part}»"
        )
        logger.info("Тест 2: Найден товар: %s", product.name)
        width_list = mm_numeric(product.width)
        depth_list = mm_numeric(product.depth)
        assert width_list is not None, (
            "В карточке в списке не удалось определить ширину (должно быть «Ширина: … мм»)"
        )

        logger.info(
            "В списке: «%s», ширина: %s, глубина: %s",
            product.name,
            product.width,
            product.depth,
        )
        allure.attach(
            f"Название: {product.name}\n"
            f"Ширина (список): {product.width}\n"
            f"Глубина (список): {product.depth}",
            name="Данные из списка каталога",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("Перейти на страницу товара по клику на название"):
        catalog.open_product_by_name_substring(name_part)
        logger.info("Тест 2: Переходим на страницу товара: %s", name_part)
    pdp = SofaProductPage(page)

    with allure.step("Считать ширину и глубину из таблицы характеристик"):
        logger.info("Тест 2: Считаем ширину и глубину из таблицы характеристик")
        width_pdp_raw = pdp.get_table_param_value("Ширина")
        depth_pdp_raw = pdp.get_table_param_value("Глубина")
        width_pdp = mm_numeric(width_pdp_raw)
        depth_pdp = mm_numeric(depth_pdp_raw)

        logger.info(
            "Тест 2: На странице товара: ширина %s мм, глубина %s мм",
            width_pdp,
            depth_pdp,
        )
        allure.attach(
            f"Ширина (таблица): {width_pdp_raw}\nГлубина (таблица): {depth_pdp_raw}",
            name="Данные со страницы товара (#singleProdParam)",
            attachment_type=allure.attachment_type.TEXT,
        )
    logger.info("Тест 2: ВЫПОЛНЕНО")
    assert width_pdp is not None
    assert width_list == width_pdp, (
        f"Ширина в списке ({width_list} мм) не совпадает с карточкой товара ({width_pdp} мм)"
    )
    if depth_list is not None and depth_pdp is not None:
        assert depth_list == depth_pdp, (
            f"Глубина в списке ({depth_list} мм) не совпадает с карточкой товара ({depth_pdp} мм)"
        )
