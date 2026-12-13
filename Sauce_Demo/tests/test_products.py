"""Products page and product details page."""
import pytest

from data import PRODUCTS
from pages.shop_pages import InventoryPage, ProductPage


def test_all_products_are_listed(shop):
    assert dict(zip(shop.item_names, shop.item_prices)) == PRODUCTS


def test_each_product_has_its_own_image(shop):
    assert len(set(shop.image_files)) == len(PRODUCTS)


# ---------- sorting ----------
def test_products_start_sorted_by_name(shop):
    assert shop.item_names == sorted(PRODUCTS)


@pytest.mark.parametrize(
    "option, reverse", [("Name (A to Z)", False), ("Name (Z to A)", True)]
)
def test_sort_by_name(shop, option, reverse):
    shop.sort_by("Price (low to high)")  # so that A to Z really has to change something
    shop.sort_by(option)
    assert shop.item_names == sorted(PRODUCTS, reverse=reverse)


@pytest.mark.parametrize(
    "option, reverse", [("Price (low to high)", False), ("Price (high to low)", True)]
)
def test_sort_by_price(shop, option, reverse):
    shop.sort_by(option)
    assert shop.item_prices == sorted(PRODUCTS.values(), reverse=reverse)


# ---------- add and remove ----------
def test_add_and_remove_product(shop):
    name = "Sauce Labs Backpack"
    shop.add(name)
    assert shop.cart_count == 1
    assert shop.item_button(name).text == "Remove"
    shop.remove(name)
    assert shop.cart_count == 0
    assert shop.item_button(name).text == "Add to cart"


def test_add_every_product(shop):
    shop.add(*PRODUCTS)
    assert shop.cart_count == len(PRODUCTS)


# ---------- product details ----------
@pytest.mark.parametrize("name", PRODUCTS)
def test_product_details(shop, name):
    shop.open_item(name)
    product = ProductPage(shop.driver).wait_until_open()
    assert product.item_names == [name]
    assert product.item_prices == [PRODUCTS[name]]
    assert product.text_of(product.DESCRIPTION)


def test_add_and_remove_on_details_page(shop):
    shop.open_item("Sauce Labs Onesie")
    product = ProductPage(shop.driver).wait_until_open()
    product.click(product.ADD)
    product.wait_for_cart_count(1)
    product.click(product.REMOVE)
    product.wait_for_cart_count(0)


def test_back_to_products(shop):
    shop.open_item("Sauce Labs Onesie")
    product = ProductPage(shop.driver).wait_until_open()
    product.click(product.BACK)
    InventoryPage(shop.driver).wait_until_open()
