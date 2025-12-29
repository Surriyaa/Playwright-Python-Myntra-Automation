# pages/checkout_page.py
import re
from time import sleep

from playwright.sync_api import Page, expect

class CheckoutPage:
    def __init__(self, page: Page, logger):
        self.page = page
        self.logger = logger

        # ---- Correct locator: This selects ONLY "+ Add New Address" ----
        self._add_new_address_button = page.locator(
            "//div[@class='addressList-base-label' and contains(text(), 'Add New Address')]"
        )

        # Form fields
        self._name = page.locator("#name")
        self._mobile = page.locator("#mobile")
        self._pincode = page.locator("#pincode")
        self._house = page.locator("#houseNumber")
        self._street = page.locator("#streetAddress")
        self._locality = page.locator("#locality")

        # Save button
        self._save_btn = page.locator("//div[normalize-space()='Save']")

        # Address card
        self._address_tile = page.locator(".address-addressCard").first

        # Continue button
        self._continue_btn = page.locator("text=CONTINUE")

        # Payment
        self._cod_radio = page.locator("//*[name()='path' and contains(@d,'M8 14.933A')]")
        self._place_order = page.locator("//button[normalize-space()='Place Order']")

        # Order success page
        self._order_id_locator = page.locator(".order-id-display")

    # -----------------------------------------------------------
    def add_new_address(self, data):
        self.logger.info("Opening 'Add New Address' dialog…")

        # Must click unique "+ Add New Address"
        self._add_new_address_button.click()

        self.logger.info("Filling address form…")
        self._name.fill(data["name"])
        self._mobile.fill(data["mobile"])
        self._pincode.fill(data["pincode"])

        expect(self._house).to_be_visible()
        self._house.fill(data["house"])
        self._street.fill(data["street"])
        self._locality.fill(data["locality"])

        self._save_btn.click()

        # Confirm address saved
        self.logger.info("Address saved.")

    # -----------------------------------------------------------
    def continue_to_payment(self):
        sleep(5)
        self._continue_btn.click(delay=5000)
        self.page.wait_for_url("**/checkout/payment", timeout=5000)

    def select_cod(self):
        self.logger.info("Selecting COD")

        self._cod_radio.click()

        # COD text should contain "selected" class
        cod_text = self.page.locator(
            "span.paymentSubOption-base-selected"
        )

        expect(cod_text).to_be_visible(timeout=5000)

        self.logger.info("COD option selected successfully.")

    # -----------------------------------------------------------
    def complete_payment(self):
        self.logger.info("Clicking Place Order")
        sleep(2)
        self._place_order.click(delay=5000)

        self.logger.info("Order placed successfully!")


