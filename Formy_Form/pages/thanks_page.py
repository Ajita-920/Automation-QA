"""Page object for the confirmation page shown after submitting the form."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class ThanksPage:
    HEADING = (By.TAG_NAME, "h1")
    ALERT = (By.CSS_SELECTOR, ".alert-success")

    def __init__(self, driver, timeout=15):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def wait_until_loaded(self):
        self.wait.until(EC.url_contains("/thanks"))
        self.wait.until(EC.visibility_of_element_located(self.ALERT))
        return self

    @property
    def heading(self):
        return self.driver.find_element(*self.HEADING).text

    @property
    def alert(self):
        return self.driver.find_element(*self.ALERT).text
