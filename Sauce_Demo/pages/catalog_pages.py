"""The Dynamic Catalog pages, where products appear after a delay."""
from selenium.webdriver.common.by import By

from pages.base_page import ShopPage, data_test


class LazyLoadPage(ShopPage):
    PATH = "/dynamic-catalog-lazy-load.html"
    READY = data_test("dynamic-catalog-lazy-load-container")
    MENU_LINK = data_test("dynamic-catalog-lazy-load-link")
    NAMES = (By.CSS_SELECTOR, "[data-test^='lazy-load-item-'][data-test$='-name']")

    @property
    def count(self):
        return len(self.driver.find_elements(*self.NAMES))

    def scroll_to_bottom(self):
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")


class SpinnerPage(ShopPage):
    PATH = "/dynamic-catalog-spinner.html"
    READY = data_test("dynamic-catalog-spinner-container")
    MENU_LINK = data_test("dynamic-catalog-spinner-link")
    SPINNER = data_test("dynamic-catalog-spinner")
    GRID = data_test("dynamic-catalog-spinner-grid")
    NAMES = (By.CSS_SELECTOR, "[data-test^='spinner-item-'][data-test$='-name']")

    @property
    def names(self):
        return [e.text for e in self.driver.find_elements(*self.NAMES)]


class SliderPage(ShopPage):
    PATH = "/dynamic-catalog-slider.html"
    READY = data_test("dynamic-catalog-slider-container")
    MENU_LINK = data_test("dynamic-catalog-slider-link")
    NAME = data_test("dynamic-catalog-slider-item-name")

    @staticmethod
    def dot(name):
        return (By.CSS_SELECTOR, f"button[aria-label='Show {name}']")
