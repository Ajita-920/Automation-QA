"""Side menu, footer and the Dynamic Catalog pages."""
import pytest
from selenium.webdriver.support import expected_conditions as EC

from data import PRODUCTS
from pages.base_page import data_test
from pages.catalog_pages import LazyLoadPage, SliderPage, SpinnerPage
from pages.shop_pages import CartPage, InventoryPage


def test_menu_opens_and_closes(shop):
    shop.open_menu()
    for link in (shop.MENU_ALL_ITEMS, shop.MENU_CATALOG, shop.MENU_ABOUT,
                 shop.MENU_LOGOUT, shop.MENU_RESET):
        assert shop.find(link).is_displayed()
    shop.close_menu()


def test_all_items_link(shop):
    shop.open_cart()
    cart = CartPage(shop.driver).wait_until_open()
    cart.open_menu()
    cart.click(cart.MENU_ALL_ITEMS)
    InventoryPage(shop.driver).wait_until_open()


def test_about_link(shop):
    shop.open_menu()
    assert shop.find(shop.MENU_ABOUT).get_attribute("href") == "https://saucelabs.com/"


def test_reset_empties_cart(shop):
    shop.add("Sauce Labs Backpack")
    shop.open_menu()
    shop.click(shop.MENU_RESET)
    shop.wait_for_cart_count(0)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Site bug: after Reset App State the product button still says Remove",
)
def test_reset_restores_add_button(shop):
    shop.add("Sauce Labs Backpack")
    shop.open_menu()
    shop.click(shop.MENU_RESET)
    shop.wait_for_cart_count(0)
    shop.close_menu()
    assert shop.item_button("Sauce Labs Backpack").text == "Add to cart"


@pytest.mark.parametrize(
    "name, address",
    [
        ("social-x", "https://x.com/saucelabs"),
        ("social-facebook", "https://www.facebook.com/saucelabs"),
        ("social-linkedin", "https://www.linkedin.com/company/sauce-labs/"),
    ],
)
def test_footer_link(shop, name, address):
    link = shop.find(data_test(name))
    assert link.get_attribute("href") == address
    assert link.get_attribute("target") == "_blank"  # opens in a new tab


# ---------- dynamic catalog ----------
@pytest.mark.parametrize(
    "page_class, title",
    [
        (LazyLoadPage, "Dynamic Catalog - Lazy Load"),
        (SpinnerPage, "Dynamic Catalog - Spinner"),
        (SliderPage, "Dynamic Catalog - Slider"),
    ],
    ids=["lazy load", "spinner", "slider"],
)
def test_catalog_menu_link(shop, page_class, title):
    shop.open_menu()
    shop.click(shop.MENU_CATALOG)
    shop.click(page_class.MENU_LINK)
    assert page_class(shop.driver).wait_until_open().title == title


def test_lazy_load_adds_products_on_scroll(shop):
    page = LazyLoadPage(shop.driver).open()
    page.wait.until(lambda _: page.count > 0)
    before = page.count
    page.scroll_to_bottom()
    page.wait.until(lambda _: page.count > before)


def test_spinner_is_replaced_by_products(shop):
    page = SpinnerPage(shop.driver).open()
    page.find(page.SPINNER)
    page.find(page.GRID)
    assert not page.driver.find_elements(*page.SPINNER)
    assert sorted(page.names) == sorted(PRODUCTS)


def test_slider_moves_by_itself(shop):
    page = SliderPage(shop.driver).open()
    first = page.text_of(page.NAME)
    page.wait.until(lambda _: page.text_of(page.NAME) != first)


def test_slider_dot_shows_its_product(shop):
    page = SliderPage(shop.driver).open()
    page.click(page.dot("Sauce Labs Backpack"))
    page.wait.until(
        EC.text_to_be_present_in_element(page.NAME, "Sauce Labs Backpack")
    )
