from decimal import ROUND_HALF_UP, Decimal

import pytest
from selenium.common.exceptions import TimeoutException

from data import PRODUCTS
from pages.checkout_pages import CompletePage, InformationPage, OverviewPage
from pages.shop_pages import CartPage, InventoryPage

TAX_RATE = Decimal("0.08")
CUSTOMER = ("Ram", "Shyam", "44600")


def start_checkout(shop, *names):
    shop.add(*names)
    shop.open_cart()
    cart = CartPage(shop.driver).wait_until_open()
    cart.click(cart.CHECKOUT)
    return InformationPage(shop.driver).wait_until_open()


def go_to_overview(shop, *names):
    info = start_checkout(shop, *names)
    info.fill(*CUSTOMER)
    info.click(info.CONTINUE)
    return OverviewPage(shop.driver).wait_until_open()


def buy(shop, *names):
    overview = go_to_overview(shop, *names)
    overview.click(overview.FINISH)
    return CompletePage(shop.driver).wait_until_open()


@pytest.mark.smoke
def test_complete_purchase(shop):
    complete = buy(shop, "Sauce Labs Backpack", "Sauce Labs Onesie")
    assert complete.title == "Checkout: Complete!"
    assert complete.text_of(complete.HEADER) == "Thank you for your order!"
    assert complete.cart_count == 0
    complete.click(complete.BACK_HOME)
    InventoryPage(shop.driver).wait_until_open()


# ---------- step 1: your information ----------
@pytest.mark.parametrize(
    "customer, error",
    [
        (("", "", ""), "Error: First Name is required"),
        (("", "Shyam", "44600"), "Error: First Name is required"),
        (("Ram", "", "44600"), "Error: Last Name is required"),
        (("Ram", "Shyam", ""), "Error: Postal Code is required"),
    ],
    ids=["all empty", "no first name", "no last name", "no postal code"],
)
def test_customer_details_are_required(shop, customer, error):
    info = start_checkout(shop, "Sauce Labs Onesie")
    info.fill(*customer)
    info.click(info.CONTINUE)
    assert info.error == error


def test_cancel_information_returns_to_cart(shop):
    info = start_checkout(shop, "Sauce Labs Onesie")
    info.click(info.CANCEL)
    cart = CartPage(shop.driver).wait_until_open()
    assert cart.item_names == ["Sauce Labs Onesie"]


# ---------- step 2: overview ----------
@pytest.mark.parametrize(
    "names",
    [["Sauce Labs Onesie"], ["Sauce Labs Backpack", "Sauce Labs Bike Light"],
     list(PRODUCTS)],
    ids=["one product", "two products", "all products"],
)
def test_order_totals(shop, names):
    overview = go_to_overview(shop, *names)
    subtotal = sum(PRODUCTS[name] for name in names)
    tax = (subtotal * TAX_RATE).quantize(Decimal("0.01"), ROUND_HALF_UP)

    assert overview.item_names == names
    assert overview.amount(overview.SUBTOTAL) == subtotal
    assert overview.amount(overview.TAX) == tax
    assert overview.amount(overview.TOTAL) == subtotal + tax


def test_payment_and_shipping(shop):
    overview = go_to_overview(shop, "Sauce Labs Onesie")
    assert overview.text_of(overview.PAYMENT) == "SauceCard #31337"
    assert overview.text_of(overview.SHIPPING) == "Free Pony Express Delivery!"


def test_cancel_overview_keeps_cart(shop):
    overview = go_to_overview(shop, "Sauce Labs Onesie")
    overview.click(overview.CANCEL)
    assert InventoryPage(shop.driver).wait_until_open().cart_count == 1


# ---------- step 3: complete ----------
def test_download_order_pdf(shop, downloads):
    complete = buy(shop, "Sauce Labs Onesie")

    def finished_pdfs():
        return [f for f in downloads.glob("*.pdf") if f.stat().st_size]

    # The first click also downloads the site's PDF library. On a slow connection
    # that can fail without any message, so click again as a user would.
    for _ in range(3):
        complete.click(complete.PDF)
        try:
            complete.wait.until(lambda _: finished_pdfs())
            break
        except TimeoutException:
            continue
    else:
        pytest.fail("no PDF after 3 clicks (is the connection very slow?)")

    pdf = finished_pdfs()[0]
    assert pdf.name.startswith("swag-labs-order-")
    assert pdf.read_bytes().startswith(b"%PDF")
