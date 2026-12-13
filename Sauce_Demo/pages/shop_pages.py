"""Products, product details and cart."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from pages.base_page import ShopPage, data_test


class InventoryPage(ShopPage):
    PATH = "/inventory.html"
    READY = ShopPage.ITEM
    SORT = data_test("product-sort-container")
    IMAGES = (By.CSS_SELECTOR, "img.inventory_item_img")

    def add(self, *names):
        for name in names:
            self.item_button(name).click()

    def remove(self, name):
        self.item_button(name).click()

    def sort_by(self, option):
        Select(self.find(self.SORT)).select_by_visible_text(option)

    @property
    def image_files(self):
        return [i.get_attribute("src") for i in self.driver.find_elements(*self.IMAGES)]


class ProductPage(ShopPage):
    PATH = "/inventory-item.html"
    ADD = data_test("add-to-cart")
    REMOVE = data_test("remove")
    DESCRIPTION = data_test("inventory-item-desc")
    BACK = data_test("back-to-products")
    READY = BACK

    def wait_until_open(self):
        self.wait.until(EC.url_contains(self.PATH))  # the address ends with ?id=...
        self.find(self.READY)
        return self


class CartPage(ShopPage):
    PATH = "/cart.html"
    CHECKOUT = data_test("checkout")
    READY = CHECKOUT
    CONTINUE = data_test("continue-shopping")
    QUANTITY = data_test("item-quantity")

    @property
    def quantities(self):
        return [e.text for e in self.driver.find_elements(*self.QUANTITY)]

    def remove(self, name):
        self.item_button(name).click()
