import re
from dataclasses import dataclass

import allure
from playwright.sync_api import Locator, Page, expect

from core.config import CATALOG_SOFAS_URL
from pages.base_page import BasePage


@dataclass
class ProductCardData:
    """Данные одной карточки товара для логирования."""

    name: str
    price_text: str
    width: str
    depth: str
    href: str



class SofasCatalogPage(BasePage):

    _SELECTOR_PRODUCT_GRID = "#w8"
    _SELECTOR_PRODUCT_CARD = "div.product-card"
    _SELECTOR_PRODUCT_NAME = ".product-card__name a"
    _SELECTOR_PRICE_BLOCK = ".product-card__now_price"
    _SELECTOR_DIMENSIONS_WRAP = "div.text-center"
    _SELECTOR_HREF = 'a'
    _SELECTOR_SEARCH_GRID = "#w0"
    
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    @allure.step("Открыть страницу каталога диванов")
    def open(self) -> None:
        self._page.goto(CATALOG_SOFAS_URL, wait_until="domcontentloaded")
        self.wait_for_dom_ready()

    @allure.step("Дождаться появления карточек товаров на странице")
    def wait_for_product_cards(self) -> None:
        first = self._page.locator(self._SELECTOR_PRODUCT_GRID).locator(
            self._SELECTOR_PRODUCT_CARD
        ).first
        self.expect_visible(first)

    def _xpath_card_by_data_key(self, data_key: str) -> str:
        return (
            f'//div[contains(@class,"col-sm-6") and contains(@class,"mb-4")]'
            f'[@data-key="{data_key}"]'
        )

    def _parse_price_from_block(self, price_block: Locator) -> str:
        full = price_block.inner_text()
        matches = re.findall(r"(\d[\d\s]*)\s*₽", full)
        if matches:
            return matches[-1].replace(" ", "") + " ₽"
        return " ".join(full.split())
    
    def _parse_href(self, href_block: Locator) -> str:
        return href_block.get_attribute("href")

    def _read_dimensions_mm(self, card: Locator) -> tuple[str, str]:
        wrap = card.locator(self._SELECTOR_DIMENSIONS_WRAP).filter(
            has_text="Ширина"
        )
        if wrap.count() == 0:
            return "", ""
        text = wrap.first.inner_text()
        w_mm = ""
        d_mm = ""
        m_w = re.search(r"Ширина:\s*([\d\s]+)\s*мм", text)
        m_d = re.search(r"Глубина:\s*([\d\s]+)\s*мм", text)
        if m_w:
            w_mm = m_w.group(1).replace(" ", "").strip() + " мм"
        if m_d:
            d_mm = m_d.group(1).replace(" ", "").strip() + " мм"
        return w_mm, d_mm

    @allure.step(        "Открыть каталог с фильтром по цене"
    )
    def open_with_price_filter(self, min_price: int, max_price: int) -> None:
        url = (
            f"{CATALOG_SOFAS_URL}?filterRange=&price={min_price}-{max_price}"
        )
        self._page.goto(url, wait_until="domcontentloaded")
        self.wait_for_dom_ready()
        self.wait_for_network_quiet()
        self.wait_for_product_cards()

    def find_product_by_name_substring(self, substring: str) -> ProductCardData | None:
        sub = substring.casefold()
        for p in self.get_all_products():
            if sub in p.name.casefold():
                return p
        return None
    
    def click_favorite_by_href(self, product_href: str, timeout: int = 5000) -> None:
        cards = self._page.locator("div.product-card")
        
        for i in range(cards.count()):
            card = cards.nth(i)
            link_el = card.locator('a[href]').first
            href_value = link_el.get_attribute("href")
            if href_value != product_href:
                continue
            
            # Кликаем по избранному
            fav_icon = card.locator('a.favorite-icon')
            if fav_icon.count() == 0:
                raise RuntimeError(f"Элемент избранного для href {product_href} не найден")
            
            fav_icon.click(force=True)
            
            # Ждём, пока у элемента появится класс 'active'
            expect(fav_icon).to_have_class(re.compile(r"\bactive\b"), timeout=timeout)
            return

        raise RuntimeError(f"Карточка с href {product_href} не найдена")
    
    @allure.step("Открыть страницу товара: клик по названию в списке «{substring}»")
    def open_product_by_name_substring(self, substring: str) -> None:
        cards = self._page.locator(self._SELECTOR_PRODUCT_GRID).locator(
            self._SELECTOR_PRODUCT_CARD
        )
        sub = substring.casefold()
        for i in range(cards.count()):
            card = cards.nth(i)
            name_el = card.locator(self._SELECTOR_PRODUCT_NAME).first
            if name_el.count() == 0:
                continue
            name = name_el.inner_text().strip()
            if sub not in name.casefold():
                continue
            with self._page.expect_navigation(
                wait_until="domcontentloaded", timeout=self._timeout_ms
            ):
                name_el.click()
            self.wait_for_dom_ready()
            return
        raise RuntimeError(
            f"В списке нет товара с названием, содержащим «{substring}»"
        )

    @staticmethod
    def price_to_int_rub(price_text: str) -> int | None:
        digits = re.sub(r"\D", "", price_text)
        return int(digits) if digits else None

    @allure.step("Собрать данные всех товаров на странице")
    def get_all_products(self) -> list[ProductCardData]:
        cards = self._page.locator(self._SELECTOR_PRODUCT_GRID).locator(
            self._SELECTOR_PRODUCT_CARD
        )
        count = cards.count()
        result: list[ProductCardData] = []

        for i in range(count):
            card = cards.nth(i)

            name_el = card.locator(self._SELECTOR_PRODUCT_NAME).first
            name = name_el.inner_text().strip() if name_el.count() else ""

            price_block = card.locator(self._SELECTOR_PRICE_BLOCK).first
            price_text = (
                self._parse_price_from_block(price_block)
                if price_block.count()
                else ""
            )
            href = self._parse_href(card.locator(self._SELECTOR_HREF).first)
            width_mm, depth_mm = self._read_dimensions_mm(card)

            result.append(
                ProductCardData(
                    name=name,
                    price_text=price_text,
                    width=width_mm,
                    depth=depth_mm,
                    href=href
                )
            )

        return result

    @allure.step("Проверить карточку с data-key через XPath")
    def get_product_name_by_data_key_xpath(self, data_key: str) -> str:
        xpath = self._xpath_card_by_data_key(data_key)
        name = self._page.locator(f"xpath={xpath}").locator(self._SELECTOR_PRODUCT_NAME).first
        return name.inner_text().strip()

    def open_favorites_and_check(self, expected_href: str) -> bool:

        fav_header = self._page.locator('div.header-laptop__favorite a.favorite-informer')
        if fav_header.count() == 0:
            raise RuntimeError("Кнопка избранного в шапке не найдена")

        with self._page.expect_navigation(wait_until="domcontentloaded"):
            fav_header.click()
        fav_cards = self._page.locator("div.product-card")
        fav_cards.first.wait_for(state="visible", timeout=5000)

        hrefs_on_page = []
        for i in range(fav_cards.count()):
            card = fav_cards.nth(i)
            link_el = card.locator('a[href]').first
            hrefs_on_page.append(link_el.get_attribute("href"))

        return expected_href in hrefs_on_page
    
    @allure.step("Собрать данные всех товаров со страницы поиска")
    def get_search_results(self) -> list[ProductCardData]:
        cards = self._page.locator(self._SELECTOR_SEARCH_GRID).locator(
            self._SELECTOR_PRODUCT_CARD
        )
        cards.first.wait_for(state="visible", timeout=self._timeout_ms)
        
        count = cards.count()
        result: list[ProductCardData] = []

        for i in range(count):
            card = cards.nth(i)

            name_el = card.locator(self._SELECTOR_PRODUCT_NAME).first
            name = name_el.inner_text().strip() if name_el.count() else ""

            price_block = card.locator(self._SELECTOR_PRICE_BLOCK).first
            price_text = (
                self._parse_price_from_block(price_block)
                if price_block.count()
                else ""
            )
            href = self._parse_href(card.locator(self._SELECTOR_HREF).first)
            width_mm, depth_mm = self._read_dimensions_mm(card)

            result.append(
                ProductCardData(
                    name=name,
                    price_text=price_text,
                    width=width_mm,
                    depth=depth_mm,
                    href=href,
                )
            )

        return result

    def search(self, query: str) -> None:
        search_form = self._page.locator('form.search.position-relative').last
        search_input = search_form.locator('input.searchInput')
        search_input.fill(query)
        
        with self._page.expect_navigation(wait_until="domcontentloaded"):
            search_input.press("Enter")
            
        cards = self._page.locator("div.product-card")
        cards.first.wait_for(state="visible", timeout=5000)

    def get_product_price(self) -> int:
        price_el = self._page.locator('span.productPrice')
        price_el.wait_for(state="visible", timeout=self._timeout_ms)
        price_text = price_el.inner_text().strip()
        return int(price_text.replace(" ", "").replace("\xa0", ""))

    def get_cart_total(self) -> int:
        total_el = self._page.locator('div.my-4.text-right h2')
        total_el.wait_for(state="visible", timeout=self._timeout_ms)
        total_text = total_el.inner_text().strip()
        digits = re.sub(r"\D", "", total_text)
        return int(digits)


    def click_add_by_href(self, product_href: str, timeout: int = 5000) -> None:
        cards = self._page.locator("div.product-card")
        card_count = cards.count()

        for i in range(card_count):
            card = cards.nth(i)
            link_el = card.locator('a[href]').first
            href_value = link_el.get_attribute("href")
            if href_value != product_href:
                continue

            buy_btn = card.locator('a.btn.btn-primary.btn-block')
            if buy_btn.count() == 0:
                raise RuntimeError(f"Кнопка 'Купить' для href {product_href} не найдена")

            with self._page.expect_navigation(wait_until="domcontentloaded"):
                buy_btn.click(force=True)

            add_to_cart_btn = self._page.locator('a.btnToCart.w-100')
            add_to_cart_btn.wait_for(state="visible", timeout=timeout)


            self._page.once("dialog", lambda dialog: dialog.accept())
            add_to_cart_btn.click(force=True)

            self._page.wait_for_timeout(500)
            return

        raise RuntimeError(f"Карточка с href {product_href} не найдена")