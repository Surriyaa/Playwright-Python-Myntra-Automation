# tests/test_myntra_e2e.py
from time import sleep

import pytest
from pages.home_page import HomePage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.order_history_page import OrderHistoryPage


# ------------------------------------------------------------------------------
# FIXTURE: Final product and DDT product list
# ------------------------------------------------------------------------------

@pytest.fixture
def ddt_products():
    """Products that do NOT require size selection."""
    return ["Handkerchief", "Bath Towel"]


@pytest.fixture
def final_product():
    """Cheap product used for checkout."""
    return "Bath Towel"


@pytest.fixture
def address_data():
    return {
        "name": "Surriyaa",
        "mobile": "6374161488",
        "pincode": "603202",
        "house": "155, SRM Nagar",
        "street": "Tech Park, Main Road",
        "locality": "Kanchipuram"
    }


# ------------------------------------------------------------------------------
# TEST 1 : Add multiple products → Remove all
# ------------------------------------------------------------------------------
def test_add_and_remove_ddt_products(page, ddt_products, test_logger):
    home = HomePage(page, test_logger)
    cart = CartPage(page, test_logger)

    test_logger.info("=== TEST 1: Add & Remove Multiple Products ===")

    # ADD ITEMS
    for product in ddt_products:
        home.search_for_product(product)
        home.click_first_product_and_add_to_cart()
        home.navigate_back_to_homepage()

    test_logger.info("All DDT products added successfully.")

    # REMOVE ITEMS
    home.go_to_cart()
    test_logger.info("Removing all products from cart...")

    while True:
        try:
            cart.remove_first_item()
        except Exception:
            test_logger.warning("Cart empty. Removal completed.")
            break

    test_logger.info("=== TEST 1 COMPLETE ===")


# ------------------------------------------------------------------------------
# TEST 2 : Place a COD Order
# ------------------------------------------------------------------------------
def test_place_cod_order(page, final_product, address_data, test_logger):
    home = HomePage(page, test_logger)
    cart = CartPage(page, test_logger)
    checkout = CheckoutPage(page, test_logger)

    test_logger.info("=== TEST 2: Place COD Order ===")

    # Add product
    home.search_for_product(final_product)
    home.click_first_product_and_add_to_cart()
    sleep(2)
    home.go_to_cart()
    sleep(2)

    # Checkout
    cart.proceed_to_checkout()
    sleep(2)

    # Add address
    #checkout.add_new_address(address_data)

    checkout.continue_to_payment()
    sleep(2)
    # Payment
    #checkout.select_cod()
    checkout.complete_payment()


    test_logger.info("=== TEST 2 COMPLETE ===")


# ------------------------------------------------------------------------------
# TEST 3 : Cancel the last order
# ------------------------------------------------------------------------------
def test_cancel_last_order(page, test_logger):
    order_history = OrderHistoryPage(page, test_logger)

    test_logger.info("=== TEST 3: Cancel Last Order ===")

    # OPTIONAL: still read an order_id just for logging
    try:
        with open("last_order_id.txt", "r") as f:
            order_id = f.read().strip()
    except FileNotFoundError:
        order_id = None

    order_history.go_to_my_orders()
    order_history.cancel_latest_order(order_id)

    test_logger.info("=== TEST 3 COMPLETE ===")

