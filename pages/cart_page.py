# pages/cart_page.py

import random
from playwright.sync_api import Page, expect, TimeoutError


def human_delay(min_ms=120, max_ms=260):
    return random.randint(min_ms, max_ms)


def human_hover(locator):
    locator.hover()
    box = locator.bounding_box()
    if box:
        locator.page.mouse.move(
            box["x"] + random.randint(2, 10),
            box["y"] + random.randint(2, 10),
            steps=random.randint(10, 20)
        )
    locator.page.wait_for_timeout(human_delay())


class CartPage:
    def __init__(self, page: Page, logger):
        self.page = page
        self.logger = logger

        self._remove_item_button = page.locator('text="REMOVE"').first
        self._remove_confirm_button = page.locator('text="REMOVE"').nth(1)
        self._place_order_button = page.locator("//div[contains(text(),'PLACE ORDER')]")
        self._cart_item_count = page.locator(".itemCount")
        self._bag_icon = page.locator("//span[@class='myntraweb-sprite desktop-iconBag sprites-headerBag']")

    # ----------------------------------------------------------------------
    def go_to_cart(self):
        self.logger.info("Opening cart (human-like)…")

        self.page.mouse.wheel(0, random.randint(-100, 100))
        self.page.wait_for_timeout(human_delay())

        human_hover(self._bag_icon)
        self._bag_icon.click(delay=human_delay())

        try:
            self.page.wait_for_url("**/checkout/cart", timeout=15000)
        except TimeoutError:
            self.page.wait_for_url("**/bag", timeout=8000)

        self.logger.info("Cart opened.")

    # ----------------------------------------------------------------------
    def remove_first_item(self):
        self.logger.info("Removing 1 item (human-like)…")

        try:
            expect(self._remove_item_button).to_be_visible(timeout=5000)
        except TimeoutError:
            self.logger.warning("Cart empty.")
            return

        human_hover(self._remove_item_button)
        self._remove_item_button.click(delay=human_delay())

        try:
            expect(self._remove_confirm_button).to_be_visible(timeout=5000)
            human_hover(self._remove_confirm_button)
            self._remove_confirm_button.click(delay=human_delay())
        except TimeoutError:
            self.logger.warning("No confirmation modal found.")

        self.page.wait_for_timeout(random.randint(200, 400))

    # ----------------------------------------------------------------------
    def proceed_to_checkout(self):
        self.logger.info("Proceeding to checkout (humanized)…")

        btn = self._place_order_button

        btn.scroll_into_view_if_needed()
        self.page.wait_for_timeout(human_delay())

        human_hover(btn)

        btn.click(delay=human_delay(120, 200))

        try:
            self.page.wait_for_url("**/checkout/address", timeout=20000)
            self.logger.info("Checkout address loaded.")
        except TimeoutError:
            self.logger.warning("Address page didn’t load, retrying scroll + click…")
            self.page.mouse.wheel(0, random.randint(200, 400))
            btn.click(delay=human_delay())
            self.page.wait_for_url("**/checkout/address", timeout=8000)
