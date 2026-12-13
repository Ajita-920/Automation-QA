"""The three checkout steps: your information, overview and complete."""
from pages.base_page import ShopPage, data_test, money


class InformationPage(ShopPage):
    PATH = "/checkout-step-one.html"
    FIRST_NAME = data_test("firstName")
    READY = FIRST_NAME
    LAST_NAME = data_test("lastName")
    POSTAL_CODE = data_test("postalCode")
    CONTINUE = data_test("continue")
    CANCEL = data_test("cancel")
    ERROR = data_test("error")

    def fill(self, first_name, last_name, postal_code):
        self.type_text(self.FIRST_NAME, first_name)
        self.type_text(self.LAST_NAME, last_name)
        self.type_text(self.POSTAL_CODE, postal_code)

    @property
    def values(self):
        fields = (self.FIRST_NAME, self.LAST_NAME, self.POSTAL_CODE)
        return [self.find(field).get_attribute("value") for field in fields]

    @property
    def error(self):
        return self.text_of(self.ERROR)


class OverviewPage(ShopPage):
    PATH = "/checkout-step-two.html"
    PAYMENT = data_test("payment-info-value")
    SHIPPING = data_test("shipping-info-value")
    SUBTOTAL = data_test("subtotal-label")
    TAX = data_test("tax-label")
    TOTAL = data_test("total-label")
    SUMMARY = data_test("checkout-summary-container")
    FINISH = data_test("finish")
    READY = FINISH
    CANCEL = data_test("cancel")

    def amount(self, locator):
        return money(self.text_of(locator))

    def save_screenshot(self, path):
        """Save a picture of the order summary only, not the whole page."""
        return self.find(self.SUMMARY).screenshot(str(path))


class CompletePage(ShopPage):
    PATH = "/checkout-complete.html"
    HEADER = data_test("complete-header")
    READY = HEADER
    BACK_HOME = data_test("back-to-products")
    PDF = data_test("generate-pdf-order")
