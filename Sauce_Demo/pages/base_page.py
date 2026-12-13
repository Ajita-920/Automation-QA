"""Helpers shared by every page object."""
from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from settings import BASE_URL


def data_test(name):
    """Locator for the data-test attribute the site provides for testing."""
    return (By.CSS_SELECTOR, f"[data-test='{name}']")


def money(text):
    """'Item total: $29.99' -> Decimal('29.99')"""
    return Decimal(text.split("$")[1])


class BasePage:
    PATH = "/"
    READY = None  # each page sets this to an element that only it has

    def __init__(self, driver, timeout=15):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(BASE_URL + self.PATH)
        return self

    def wait_until_open(self):
        """Wait for the address and for the content, which appears slightly later."""
        self.wait.until(EC.url_to_be(BASE_URL + self.PATH))
        self.find(self.READY)
        return self

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type_text(self, locator, text):
        field = self.find(locator)
        field.clear()
        field.send_keys(text)

    def text_of(self, locator):
        return self.find(locator).text


class ShopPage(BasePage):
    """Any page seen after logging in: they share a header, menu and footer."""

    TITLE = data_test("title")
    CART = data_test("shopping-cart-link")
    BADGE = data_test("shopping-cart-badge")
    ITEM = data_test("inventory-item")
    ITEM_NAME = data_test("inventory-item-name")
    ITEM_PRICE = data_test("inventory-item-price")
    ITEM_BUTTON = (By.TAG_NAME, "button")

    MENU_OPEN = (By.ID, "react-burger-menu-btn")
    MENU_CLOSE = (By.ID, "react-burger-cross-btn")
    MENU = (By.CSS_SELECTOR, ".bm-menu-wrap")
    MENU_CLOSED = (By.CSS_SELECTOR, ".bm-menu-wrap[hidden]")
    MENU_ALL_ITEMS = data_test("inventory-sidebar-link")
    MENU_CATALOG = data_test("dynamic-catalog-sidebar-link")
    MENU_ABOUT = data_test("about-sidebar-link")
    MENU_LOGOUT = data_test("logout-sidebar-link")
    MENU_RESET = data_test("reset-sidebar-link")

    @property
    def title(self):
        return self.text_of(self.TITLE)

    @property
    def cart_count(self):
        """Number on the cart icon. The site shows no badge when it is empty."""
        badges = self.driver.find_elements(*self.BADGE)
        return int(badges[0].text) if badges else 0

    def wait_for_cart_count(self, count):
        self.wait.until(
            lambda _: self.cart_count == count, f"cart count never became {count}"
        )

    def open_cart(self):
        self.click(self.CART)

    def open_menu(self):
        # Just after a page loads, the site marks the closed menu as hidden. Opening
        # it before that moment would make the site hide the open menu.
        self.wait.until(EC.presence_of_element_located(self.MENU_CLOSED))
        self.click(self.MENU_OPEN)
        # The menu slides in: wait until it has stopped at the left edge.
        self.wait.until(lambda _: self.find(self.MENU).rect["x"] == 0)

    def open_catalog(self, link):
        """Choose a Dynamic Catalog page. The menu must already be open."""
        if self.find(self.MENU_CATALOG).get_attribute("aria-expanded") == "false":
            self.click(self.MENU_CATALOG)
        self.click(link)

    def close_menu(self):
        self.click(self.MENU_CLOSE)
        self.wait.until(EC.invisibility_of_element_located(self.MENU))

    # ---------- products listed on the page ----------
    @property
    def item_names(self):
        return [e.text for e in self.driver.find_elements(*self.ITEM_NAME)]

    @property
    def item_prices(self):
        return [money(e.text) for e in self.driver.find_elements(*self.ITEM_PRICE)]

    def item(self, name):
        """The box on the page that holds one product."""
        for item in self.driver.find_elements(*self.ITEM):
            if item.find_element(*self.ITEM_NAME).text == name:
                return item
        raise LookupError(f"{name!r} is not on the page")

    def item_button(self, name):
        return self.item(name).find_element(*self.ITEM_BUTTON)

    def open_item(self, name):
        self.item(name).find_element(*self.ITEM_NAME).click()
