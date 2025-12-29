# pages/home_page.py

import random
from playwright.sync_api import Page, expect, TimeoutError


def human_delay(min_ms=120, max_ms=260):
    """Tiny human-like random delay."""
    return random.randint(min_ms, max_ms)


def human_hover(locator):
    """Hover with subtle pointer drift."""
    locator.hover()
    box = locator.bounding_box()
    if box:
        drift_x = box["x"] + random.randint(3, 12)
        drift_y = box["y"] + random.randint(3, 12)
        locator.page.mouse.move(drift_x, drift_y, steps=random.randint(8, 20))
    locator.page.wait_for_timeout(human_delay())


class HomePage:
    def __init__(self, page: Page, logger):
        self.page = page
        self.logger = logger

        # Locators
        self._search_input = page.locator(".desktop-searchBar")
        self._search_results_container = page.locator(".results-base")
        self._first_product_link = page.locator(".product-base a").first

        # Cart icon
        self._bag_icon = page.locator(
            "//span[@class='myntraweb-sprite desktop-iconBag sprites-headerBag']"
        )

    # ----------------------------------------------------------------------
    # SEARCH (humanized)
    # ----------------------------------------------------------------------
    def search_for_product(self, product_name: str):
        self.logger.info(f"Searching: {product_name}")

        human_hover(self._search_input)

        self._search_input.click(delay=human_delay())
        self.page.wait_for_timeout(human_delay())

        # Type LIKE A HUMAN
        for ch in product_name:
            self._search_input.type(ch, delay=random.randint(80, 140))
        self._search_input.press("Enter")

        expect(self._search_results_container).to_be_visible(timeout=20000)
        self.logger.info("Search results visible.")

    # ----------------------------------------------------------------------
    # CLICK FIRST PRODUCT (new tab) + ADD TO BAG (humanized)
    # ----------------------------------------------------------------------
    def click_first_product_and_add_to_cart(self):
        self.logger.info("Opening first product (new tab)…")

        human_hover(self._first_product_link)

        with self.page.expect_popup() as popup:
            self._first_product_link.click(delay=human_delay())

        product_page = popup.value
        self.logger.info(f"New tab opened: {product_page.url}")

        product_page.wait_for_load_state("domcontentloaded")

        try:
            product_page.wait_for_selector(".pdp-title", timeout=10000)
            self.logger.info("Product page loaded.")
        except TimeoutError:
            self.logger.warning("Product title not detected.")

        # SIZE SELECT (if exists)
        try:
            size_btn = product_page.locator(".size-buttons-sizeButton").first
            if size_btn.is_visible():
                human_hover(size_btn)
                size_btn.click(delay=human_delay())
                self.logger.info("Size selected.")
        except Exception:
            self.logger.info("Item has no size.")

        # ADD TO BAG (humanish)
        add_btn = product_page.locator(".pdp-add-to-bag")

        human_hover(add_btn)
        add_btn.click(delay=human_delay(90, 200))

        # Close product tab
        product_page.wait_for_timeout(300)
        product_page.close()
        self.logger.info("Product tab closed → back to main tab.")

    # ----------------------------------------------------------------------
    # NAVIGATE HOME (humanized)
    # ----------------------------------------------------------------------
    def navigate_back_to_homepage(self):
        self.page.wait_for_timeout(random.randint(200, 500))
        self.page.goto("https://www.myntra.com", wait_until="domcontentloaded")
        self.logger.info("Returned to homepage.")

    # ----------------------------------------------------------------------
    # GO TO CART (humanized)
    # ----------------------------------------------------------------------
    def go_to_cart(self):
        self.logger.info("Going to Cart (human-like)…")

        # Subtle scroll like a person adjusting view
        self.page.mouse.wheel(0, random.randint(-150, 150))
        self.page.wait_for_timeout(human_delay())

        human_hover(self._bag_icon)

        self._bag_icon.click(delay=human_delay())

        # Accept both possible URLs
        try:
            self.page.wait_for_url("**/checkout/cart", timeout=15000)
        except TimeoutError:
            try:
                self.page.wait_for_url("**/bag", timeout=8000)
            except TimeoutError:
                self.logger.warning("Cart URL not detected, but proceeding.")

        self.logger.info("Cart page loaded (or forced).")
