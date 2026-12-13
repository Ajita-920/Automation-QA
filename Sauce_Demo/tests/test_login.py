import pytest
from selenium.webdriver.support import expected_conditions as EC

from data import LOGIN_ERRORS
from pages.base_page import BASE_URL
from pages.login_page import LoginPage
from pages.shop_pages import InventoryPage


@pytest.mark.smoke
@pytest.mark.parametrize(
    "username",
    ["standard_user", "problem_user", "performance_glitch_user", "error_user",
     "visual_user"],
)
def test_valid_login(login_page, username):
    login_page.login(username)
    assert InventoryPage(login_page.driver).wait_until_open().title == "Products"


@pytest.mark.parametrize("row", LOGIN_ERRORS, ids=lambda row: row["case"])
def test_login_error(login_page, row):
    login_page.login(row["username"], row["password"])
    assert login_page.error == row["error"]
    assert login_page.driver.current_url == BASE_URL + "/"


def test_login_error_can_be_closed(login_page):
    login_page.click(login_page.LOGIN)
    login_page.click(login_page.ERROR_CLOSE)
    login_page.wait.until(EC.invisibility_of_element_located(login_page.ERROR))


def test_password_is_hidden(login_page):
    assert login_page.find(login_page.PASSWORD).get_attribute("type") == "password"


@pytest.mark.parametrize(
    "path",
    ["/inventory.html", "/cart.html", "/checkout-step-one.html",
     "/checkout-step-two.html", "/checkout-complete.html"],
)
def test_pages_need_login(login_page, path):
    login_page.driver.get(BASE_URL + path)
    assert login_page.error == (
        f"Epic sadface: You can only access '{path}' when you are logged in."
    )


def test_logout(shop):
    shop.open_menu()
    shop.click(shop.MENU_LOGOUT)
    login_page = LoginPage(shop.driver).wait_until_open()
    shop.open()  # the products page must now be locked again
    assert "when you are logged in" in login_page.error
