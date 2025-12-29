# pages/order_history_page.py

from playwright.sync_api import Page, expect, TimeoutError


class OrderHistoryPage:
    def __init__(self, page: Page, logger):
        self.page = page
        self.logger = logger

        # Header / profile
        # Use text-based locator so it survives minor HTML changes
        self._profile_icon = page.locator("span:has-text('Profile')").first

        # "Orders" entry inside Profile dropdown
        self._orders_link = page.locator("a[href*='my/orders']").first

        # On Orders list page
        self._orders_page_marker = page.locator("text=Orders & Returns").first
        self._first_cancel_button = page.locator("text='Cancel'").first

        # On Cancel page
        self._reason_ordered_by_mistake = page.locator(
            "label:has-text('Ordered By Mistake')"
        ).first
        # Final pink CANCEL button at bottom-right of cancel page
        self._final_cancel_button = page.locator("button:has-text('CANCEL')").last

    # ------------------------------------------------------------------ #
    # Open Profile → Orders (My Orders page)
    # ------------------------------------------------------------------ #
    def go_to_my_orders(self):
        """
        Directly navigates to the 'My Orders' page URL.
        This is faster and more reliable than navigating via UI elements (like the profile dropdown).
        """
        target_url = "https://www.myntra.com/my/orders"
        self.logger.info(f"Directly navigating to 'My Orders' page: {target_url}")

        # Use page.goto() for direct navigation
        # This automatically waits for the page to load
        try:
            self.page.goto(target_url, timeout=30000)
            self.logger.info("Successfully navigated to 'My Orders' page.")
        except Exception as e:
            self.logger.error(f"Failed to navigate directly to My Orders URL. Error: {e}")
            # Re-raise the exception if the navigation itself failed
            raise

        # Wait for the Orders page marker element to confirm the page content is ready
        try:
            # Assuming self._orders_page_marker is an element like "Orders & Returns" text or an order card
            expect(self._orders_page_marker).to_be_visible(timeout=20000)
            self.logger.info("'My Orders' page content loaded and marker found.")
        except TimeoutError:
            self.logger.error(
                "Orders page marker not found after direct navigation. Page may not have loaded correctly.")
            raise

        # Small human-like pause (optional, but sometimes good for visually catching the load)
        self.page.wait_for_timeout(800)
    # ------------------------------------------------------------------ #
    # Cancel latest order (first visible "Cancel" button)
    # order_id is optional, used only for logging
    # ------------------------------------------------------------------ #
    def cancel_latest_order(self, order_id: str | None = None):
        if order_id:
            self.logger.info(f"Starting cancellation flow. Hint order_id={order_id}")
        else:
            self.logger.info("Starting cancellation flow for first visible order.")

        # 1) Click first "Cancel" on the Orders list
        try:
            expect(self._first_cancel_button).to_be_visible(timeout=20000)
        except TimeoutError:
            self.logger.error("No 'Cancel' button visible on My Orders page.")
            raise

        self._first_cancel_button.click()
        self.logger.info("Clicked 'Cancel' for top-most order.")
        self.page.wait_for_timeout(1000)

        # 2) On cancel page, select reason "Ordered By Mistake"
        try:
            expect(self._reason_ordered_by_mistake).to_be_visible(timeout=20000)
        except TimeoutError:
            self.logger.error(
                "Cancel reason 'Ordered By Mistake' not visible on cancel page."
            )
            raise

        self._reason_ordered_by_mistake.click()
        self.logger.info("Selected cancellation reason: Ordered By Mistake.")
        self.page.wait_for_timeout(700)

        # 3) Click final pink CANCEL button (submit cancellation)
        try:
            expect(self._final_cancel_button).to_be_enabled(timeout=20000)
        except TimeoutError:
            self.logger.error("Final 'CANCEL' button not enabled on cancel page.")
            raise

        self._final_cancel_button.click()
        self.logger.info("Clicked final 'CANCEL' button to submit cancellation.")

        # 4) Wait for navigation / confirmation
        self.page.wait_for_timeout(1500)

        # Usually it goes back to /my/orders and shows "Cancelled"
        try:
            self.page.wait_for_url("**/my/orders**", timeout=30000)
        except TimeoutError:
            self.logger.warning(
                "Did not return to /my/orders quickly after cancellation."
            )

        # Try to detect any "Cancelled" label – best-effort only
        try:
            cancelled_label = self.page.locator("text=Cancelled").first
            if cancelled_label.is_visible():
                self.logger.info("Order status shows as 'Cancelled'.")
        except Exception:
            self.logger.warning("Could not verify 'Cancelled' label, but flow finished.")
