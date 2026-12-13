"""Page object for the confirmation page shown after submitting the form."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class ThanksPage(BasePage):
    PATH = "/thanks"
    ALERT = (By.CSS_SELECTOR, ".alert-success")

    def wait_until_loaded(self):
        self.wait.until(EC.url_contains(self.PATH))
        self.find(self.ALERT)
        return self

    @property
    def alert(self):
        return self.find(self.ALERT).text
