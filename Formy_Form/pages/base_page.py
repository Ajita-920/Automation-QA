"""Helpers shared by every page object."""
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = "https://formy-project.herokuapp.com"


class BasePage:
    PATH = "/"
    HEADING = (By.TAG_NAME, "h1")

    def __init__(self, driver, timeout=15):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(BASE_URL + self.PATH)
        return self

    @property
    def heading(self):
        return self.find(self.HEADING).text

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        element = self.wait.until(EC.element_to_be_clickable(locator))
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", element
        )
        element.click()

    def type_text(self, locator, text):
        field = self.find(locator)
        field.clear()
        field.send_keys(text)

    def value_of(self, locator):
        return self.find(locator).get_attribute("value")


class DatePickerMixin:
    """The calendar field, used by the Datepicker page and the web form."""

    DATE = (By.ID, "datepicker")
    CALENDAR = (By.CSS_SELECTOR, ".datepicker-dropdown")
    CALENDAR_TODAY = (By.CSS_SELECTOR, ".datepicker-days td.today")

    def enter_date(self, date):
        """Type a date (mm/dd/yyyy), then leave the field to close the calendar."""
        self.type_text(self.DATE, date)
        self.find(self.DATE).send_keys(Keys.TAB)
        self.wait_calendar_closed()

    def pick_today(self):
        self.click(self.DATE)
        self.click(self.CALENDAR_TODAY)
        self.wait_calendar_closed()

    def wait_calendar_closed(self):
        self.wait.until(EC.invisibility_of_element_located(self.CALENDAR))
