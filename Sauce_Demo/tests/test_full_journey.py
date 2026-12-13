"""One long test that uses the shop the way a customer would."""
import pytest

from conftest import REPORTS
from data import PRODUCTS
from pages.catalog_pages import SliderPage, SpinnerPage
from pages.checkout_pages import CompletePage, InformationPage, OverviewPage
from pages.login_page import LoginPage
from pages.shop_pages import CartPage, InventoryPage
from settings import USERNAME

KEPT = ["Sauce Labs Backpack", "Sauce Labs Onesie"]
REMOVED = "Sauce Labs Bike Light"


@pytest.mark.smoke
def test_full_journey(login_page):
    driver = login_page.driver

    # Log in and sort the products
    login_page.login(USERNAME)
    shop = InventoryPage(driver).wait_until_open()
    shop.sort_by("Price (high to low)")
    assert shop.item_prices == sorted(PRODUCTS.values(), reverse=True)

    # Choose three products, then change our mind about one
    shop.add(*KEPT, REMOVED)
    assert shop.cart_count == 3
    shop.open_cart()
    cart = CartPage(driver).wait_until_open()
    cart.remove(REMOVED)
    assert cart.item_names == KEPT

    # Check out
    cart.click(cart.CHECKOUT)
    info = InformationPage(driver).wait_until_open()
    info.fill("Ajita", "Shrestha", "44600")
    info.click(info.CONTINUE)

    overview = OverviewPage(driver).wait_until_open()
    assert overview.item_names == KEPT
    assert overview.amount(overview.SUBTOTAL) == sum(PRODUCTS[n] for n in KEPT)
    assert overview.save_screenshot(REPORTS / "order_summary.png")
    overview.click(overview.FINISH)

    complete = CompletePage(driver).wait_until_open()
    assert complete.text_of(complete.HEADER) == "Thank you for your order!"
    complete.click(complete.BACK_HOME)
    page = InventoryPage(driver).wait_until_open()

    # Visit the Dynamic Catalog pages from the menu
    for catalog_page in (SliderPage, SpinnerPage):
        page.open_menu()
        page.open_catalog(catalog_page.MENU_LINK)
        page = catalog_page(driver).wait_until_open()

    # Log out
    page.open_menu()
    page.click(page.MENU_LOGOUT)
    LoginPage(driver).wait_until_open()
