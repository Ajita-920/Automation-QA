"""Page object for https://formy-project.herokuapp.com/form"""
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class FormPage:
    URL = "https://formy-project.herokuapp.com/form"

    HEADING = (By.TAG_NAME, "h1")
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    JOB_TITLE = (By.ID, "job-title")
    EXPERIENCE = (By.ID, "select-menu")
    DATE = (By.ID, "datepicker")
    SUBMIT = (By.CSS_SELECTOR, "a.btn[href='/thanks']")

    CALENDAR = (By.CSS_SELECTOR, ".datepicker-dropdown")
    CALENDAR_TODAY = (By.CSS_SELECTOR, ".datepicker-days td.today")

    # Text shown on the page -> locator
    EDUCATION = {
        "High School": (By.ID, "radio-button-1"),
        "College": (By.ID, "radio-button-2"),
        "Grad School": (By.ID, "radio-button-3"),
    }
    SEX = {
        "Male": (By.ID, "checkbox-1"),
        "Female": (By.ID, "checkbox-2"),
        "Prefer not to say": (By.ID, "checkbox-3"),
    }

    def __init__(self, driver, timeout=15):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self):
        self.driver.get(self.URL)
        self.wait.until(EC.element_to_be_clickable(self.SUBMIT))
        return self

    # ---------- helpers ----------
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

    def selected(self, options):
        """Names of the ticked options in EDUCATION or SEX."""
        return [name for name, loc in options.items() if self.find(loc).is_selected()]

    # ---------- form actions ----------
    def select_education(self, level):
        self.click(self.EDUCATION[level])

    def toggle_sex(self, option):
        self.click(self.SEX[option])

    @property
    def experience(self):
        return Select(self.find(self.EXPERIENCE))

    def select_experience(self, years):
        self.experience.select_by_visible_text(years)

    def enter_date(self, date):
        """Type a date (mm/dd/yyyy), then leave the field to close the calendar."""
        self.type_text(self.DATE, date)
        self.find(self.DATE).send_keys(Keys.TAB)
        self.wait_calendar_closed()

    def open_calendar(self):
        self.click(self.DATE)
        return self.find(self.CALENDAR)

    def pick_today(self):
        self.open_calendar()
        self.click(self.CALENDAR_TODAY)
        self.wait_calendar_closed()

    def wait_calendar_closed(self):
        self.wait.until(EC.invisibility_of_element_located(self.CALENDAR))

    def fill(self, first_name, last_name, job_title, education, sex, experience, date):
        self.type_text(self.FIRST_NAME, first_name)
        self.type_text(self.LAST_NAME, last_name)
        self.type_text(self.JOB_TITLE, job_title)
        self.select_education(education)
        self.toggle_sex(sex)
        self.select_experience(experience)
        self.enter_date(date)

    def submit(self):
        self.click(self.SUBMIT)
