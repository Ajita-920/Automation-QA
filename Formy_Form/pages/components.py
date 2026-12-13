"""Page objects for the single-component pages listed on the Formy home page."""
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage, DatePickerMixin


class HomePage(BasePage):
    PATH = "/"

    def open_component(self, name):
        self.click((By.XPATH, f"//li/a[contains(@class, 'btn') and text()='{name}']"))


class AutocompletePage(BasePage):
    PATH = "/autocomplete"
    ADDRESS = (By.ID, "autocomplete")
    SUGGESTION = (By.CSS_SELECTOR, ".pac-item")
    DETAILS = {
        "Street address": (By.ID, "street_number"),
        "Street address 2": (By.ID, "route"),
        "City": (By.ID, "locality"),
        "State": (By.ID, "administrative_area_level_1"),
        "Zip code": (By.ID, "postal_code"),
        "Country": (By.ID, "country"),
    }


class ButtonsPage(BasePage):
    PATH = "/buttons"
    DROPDOWN = (By.ID, "btnGroupDrop1")
    DROPDOWN_MENU = (By.CSS_SELECTOR, "[aria-labelledby='btnGroupDrop1']")

    @staticmethod
    def button(name):
        return (By.XPATH, f"//form//button[normalize-space()='{name}']")

    def record_clicks(self):
        """The buttons do nothing visible, so have the page note each click."""
        self.driver.execute_script(
            "window.clicked = [];"
            "document.addEventListener('click',"
            " e => window.clicked.push(e.target.textContent.trim()), true);"
        )

    @property
    def clicked(self):
        return self.driver.execute_script("return window.clicked;")


class CheckboxPage(BasePage):
    PATH = "/checkbox"
    CHECKBOXES = [(By.ID, f"checkbox-{n}") for n in (1, 2, 3)]

    @property
    def states(self):
        return [self.find(box).is_selected() for box in self.CHECKBOXES]


class DatepickerPage(DatePickerMixin, BasePage):
    PATH = "/datepicker"


class DragDropPage(BasePage):
    PATH = "/dragdrop"
    IMAGE = (By.CSS_SELECTOR, "#image.ui-draggable")
    BOX = (By.CSS_SELECTOR, "#box.ui-droppable")

    def drag_image_to_box(self):
        ActionChains(self.driver).drag_and_drop(
            self.find(self.IMAGE), self.find(self.BOX)
        ).perform()

    def drag_image_by(self, x, y):
        ActionChains(self.driver).drag_and_drop_by_offset(
            self.find(self.IMAGE), x, y
        ).perform()


class DropdownPage(BasePage):
    PATH = "/dropdown"
    BUTTON = (By.ID, "dropdownMenuButton")
    MENU = (By.CSS_SELECTOR, "[aria-labelledby='dropdownMenuButton']")

    def choose(self, name):
        """Follow a link in the menu and wait until the old page is gone."""
        button = self.find(self.BUTTON)
        button.click()
        self.find(self.MENU).find_element(By.LINK_TEXT, name).click()
        self.wait.until(EC.staleness_of(button))


class EnabledPage(BasePage):
    PATH = "/enabled"
    DISABLED = (By.ID, "disabledInput")
    ENABLED = (By.ID, "input")


class FileUploadPage(BasePage):
    PATH = "/fileupload"
    FILE_INPUT = (By.CSS_SELECTOR, "input[type='file']")  # hidden by the page
    FILE_NAME = (By.ID, "file-upload-field")
    RESET = (By.CSS_SELECTOR, ".btn-reset")

    def choose_file(self, path):
        # Send the path straight to the hidden input: Selenium cannot use the
        # operating system's file window that the Choose button opens.
        self.wait.until(EC.presence_of_element_located(self.FILE_INPUT)).send_keys(
            str(path)
        )


class KeypressPage(BasePage):
    PATH = "/keypress"
    NAME = (By.ID, "name")
    BUTTON = (By.ID, "button")


class ModalPage(BasePage):
    PATH = "/modal"
    OPEN = (By.ID, "modal-button")
    MODAL = (By.ID, "exampleModal")
    TITLE = (By.ID, "exampleModalLabel")
    BODY = (By.CSS_SELECTOR, ".modal-body")
    CLOSE = (By.ID, "close-button")
    CROSS = (By.CSS_SELECTOR, ".modal-header .close")
    OK = (By.ID, "ok-button")

    def open_modal(self):
        self.click(self.OPEN)
        # Bootstrap ignores clicks on Close until the fade-in has finished.
        self.wait.until(
            lambda d: d.execute_script(
                "const m = $('#exampleModal').data('bs.modal');"
                "return !!m && m._isShown && !m._isTransitioning"
                " && getComputedStyle(m._element).opacity === '1';"
            )
        )

    def wait_closed(self):
        self.wait.until(EC.invisibility_of_element_located(self.MODAL))


class ScrollPage(BasePage):
    PATH = "/scroll"
    NAME = (By.ID, "name")
    DATE = (By.ID, "date")

    def scroll_down(self, pixels):
        """Turn the mouse wheel. (Firefox cannot wheel directly to an element.)"""
        ActionChains(self.driver).scroll_by_amount(0, pixels).perform()

    def in_view(self, locator):
        return self.driver.execute_script(
            "const r = arguments[0].getBoundingClientRect();"
            "return r.top >= 0 && r.bottom <= window.innerHeight;",
            self.find(locator),
        )


class RadioButtonPage(BasePage):
    PATH = "/radiobutton"

    @staticmethod
    def radio(number):
        return (By.CSS_SELECTOR, f"input[value='option{number}']")

    @staticmethod
    def label(number):
        return (By.CSS_SELECTOR, f"label[for='radio-button-{number}']")

    @property
    def selected(self):
        """Numbers of the selected radio buttons."""
        return [n for n in (1, 2, 3) if self.find(self.radio(n)).is_selected()]


class SwitchWindowPage(BasePage):
    PATH = "/switch-window"
    NEW_TAB = (By.ID, "new-tab-button")
    ALERT = (By.ID, "alert-button")

    def open_alert(self):
        self.click(self.ALERT)
        return self.wait.until(EC.alert_is_present())

    def open_new_tab(self):
        """Open the new tab and switch to it."""
        before = set(self.driver.window_handles)
        self.click(self.NEW_TAB)
        self.wait.until(EC.new_window_is_opened(before))
        (new_tab,) = set(self.driver.window_handles) - before
        self.driver.switch_to.window(new_tab)
