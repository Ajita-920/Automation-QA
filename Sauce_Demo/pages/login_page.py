from pages.base_page import BasePage, data_test
from settings import PASSWORD as DEFAULT_PASSWORD


class LoginPage(BasePage):
    PATH = "/"
    USERNAME = data_test("username")
    PASSWORD = data_test("password")
    LOGIN = data_test("login-button")
    READY = LOGIN
    ERROR = data_test("error")
    ERROR_CLOSE = data_test("error-button")

    def open_logged_out(self):
        """Open with no login and an empty cart, whatever the last test did."""
        self.open()
        self.driver.delete_all_cookies()
        self.driver.execute_script("localStorage.clear(); sessionStorage.clear();")
        return self.open()

    def login(self, username, password=DEFAULT_PASSWORD):
        self.type_text(self.USERNAME, username)
        self.type_text(self.PASSWORD, password)
        self.click(self.LOGIN)

    @property
    def error(self):
        return self.text_of(self.ERROR)
