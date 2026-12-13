import pytest

from data import PRODUCTS
from pages.checkout_pages import InformationPage
from pages.shop_pages import CartPage, InventoryPage

TWO_ITEMS = ["Sauce Labs Backpack", "Sauce Labs Bike Light"]


@pytest.fixture
def cart(shop):
    """The cart page with two products in it."""
    shop.add(*TWO_ITEMS)
    shop.open_cart()
    return CartPage(shop.driver).wait_until_open()


def test_cart_shows_added_products(cart):
    assert cart.title == "Your Cart"
    assert cart.item_names == TWO_ITEMS
    assert cart.item_prices == [PRODUCTS[name] for name in TWO_ITEMS]
    assert cart.quantities == ["1", "1"]


def test_remove_from_cart(cart):
    cart.remove(TWO_ITEMS[0])
    assert cart.item_names == [TWO_ITEMS[1]]
    assert cart.cart_count == 1


def test_cart_survives_refresh(cart):
    cart.driver.refresh()
    cart.wait_for_cart_count(2)
    assert cart.item_names == TWO_ITEMS


def test_continue_shopping_keeps_cart(cart):
    cart.click(cart.CONTINUE)
    shop = InventoryPage(cart.driver).wait_until_open()
    assert shop.cart_count == 2


def test_checkout_button(cart):
    cart.click(cart.CHECKOUT)
    assert InformationPage(cart.driver).wait_until_open().title == (
        "Checkout: Your Information"
    )


@pytest.mark.xfail(strict=True, reason="Site bug: an empty cart can be checked out")
def test_empty_cart_cannot_be_checked_out(shop):
    shop.open_cart()
    cart = CartPage(shop.driver).wait_until_open()
    assert cart.item_names == []
    button = cart.find(cart.CHECKOUT)
    if button.is_enabled():
        button.click()
    assert cart.driver.current_url.endswith(cart.PATH)
