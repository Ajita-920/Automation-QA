"""Sauce Demo has special users whose shop is broken on purpose.

Every check below passes for standard_user. Each one is marked xfail for the users
it is broken for, so this file is a record of the bugs that the tests can detect.
"""
import pytest
from selenium.common.exceptions import TimeoutException, UnexpectedAlertPresentException

from data import PRODUCTS
from pages.checkout_pages import CompletePage, InformationPage, OverviewPage
from pages.shop_pages import ProductPage

ALL_USERS = [
    "standard_user", "problem_user", "performance_glitch_user", "error_user",
    "visual_user",
]


def users(**bugs):
    """All users; those named in `bugs` are expected to fail for that reason."""
    return pytest.mark.parametrize(
        "username",
        [
            pytest.param(
                user,
                marks=pytest.mark.xfail(
                    strict=True,
                    raises=(
                        AssertionError,
                        TimeoutException,
                        UnexpectedAlertPresentException,
                    ),
                    reason=bugs[user],
                ),
            )
            if user in bugs
            else user
            for user in ALL_USERS
        ],
    )


@users(problem_user="every product shows the same wrong image")
def test_images(login_as, username):
    assert len(set(login_as(username).image_files)) == len(PRODUCTS)


@users(visual_user="prices are wrong")
def test_prices(login_as, username):
    shop = login_as(username)
    assert dict(zip(shop.item_names, shop.item_prices)) == PRODUCTS


@users(
    problem_user="sorting does nothing",
    error_user="sorting shows an error message",
)
def test_sorting(login_as, username):
    shop = login_as(username)
    shop.sort_by("Name (Z to A)")
    assert shop.item_names == sorted(PRODUCTS, reverse=True)


@users(
    problem_user="some products cannot be added",
    error_user="some products cannot be added",
)
def test_add_every_product(login_as, username):
    shop = login_as(username)
    shop.add(*PRODUCTS)
    assert shop.cart_count == len(PRODUCTS)


@users(
    problem_user="products cannot be removed",
    error_user="products cannot be removed",
)
def test_remove_product(login_as, username):
    shop = login_as(username)
    shop.add("Sauce Labs Backpack")
    assert shop.cart_count == 1
    shop.remove("Sauce Labs Backpack")
    assert shop.cart_count == 0


@users(problem_user="the link opens a different product")
def test_product_link(login_as, username):
    shop = login_as(username)
    shop.open_item("Sauce Labs Backpack")
    product = ProductPage(shop.driver).wait_until_open()
    assert product.item_names == ["Sauce Labs Backpack"]


@users(
    problem_user="typing a last name changes the first name instead",
    error_user="the last name cannot be typed",
)
def test_customer_details(login_as, username):
    shop = login_as(username)
    info = InformationPage(shop.driver).open()
    info.fill("Ram", "Shyam", "44600")
    assert info.values == ["Ram", "Shyam", "44600"]


@users(
    problem_user="the last name is lost, so checkout cannot continue",
    error_user="the Finish button does nothing",
)
def test_purchase(login_as, username):
    shop = login_as(username)
    shop.add("Sauce Labs Backpack")
    info = InformationPage(shop.driver, timeout=5).open()
    info.fill("Ram", "Shyam", "44600")
    info.click(info.CONTINUE)
    overview = OverviewPage(shop.driver, timeout=5).wait_until_open()
    overview.click(overview.FINISH)
    CompletePage(shop.driver, timeout=5).wait_until_open()
