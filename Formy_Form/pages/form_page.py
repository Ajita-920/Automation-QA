"""Page object for https://formy-project.herokuapp.com/form"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage, DatePickerMixin


class FormPage(DatePickerMixin, BasePage):
    PATH = "/form"

    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    JOB_TITLE = (By.ID, "job-title")
    EXPERIENCE = (By.ID, "select-menu")
    SUBMIT = (By.CSS_SELECTOR, "a.btn[href='/thanks']")

 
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

    def selected(self, options):
        """Names of the ticked options in EDUCATION or SEX."""
        return [name for name, loc in options.items() if self.find(loc).is_selected()]

    def select_education(self, level):
        self.click(self.EDUCATION[level])

    def toggle_sex(self, option):
        self.click(self.SEX[option])

    @property
    def experience(self):
        return Select(self.find(self.EXPERIENCE))

    def select_experience(self, years):
        self.experience.select_by_visible_text(years)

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
