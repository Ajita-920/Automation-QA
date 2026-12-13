"""Every component page listed on the Formy home page."""
from datetime import date
from pathlib import Path

import pytest
from selenium.common.exceptions import ElementNotInteractableException, TimeoutException
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC

from pages import components as c
from pages.base_page import BASE_URL

# Kept in the project because Ubuntu's snap Firefox cannot read files in /tmp.
SAMPLE_FILE = Path(__file__).resolve().parent.parent / "data" / "sample.txt"

# Name on the home page, address, heading (the Buttons page has no heading)
COMPONENTS = [
    ("Autocomplete", "/autocomplete", "Autocomplete"),
    ("Buttons", "/buttons", None),
    ("Checkbox", "/checkbox", "Checkboxes"),
    ("Datepicker", "/datepicker", "Datepicker"),
    ("Drag and Drop", "/dragdrop", "Drag the image into the box"),
    ("Dropdown", "/dropdown", "Dropdown"),
    ("Enabled and disabled elements", "/enabled", "Enabled and Disabled elements"),
    ("File Upload", "/fileupload", "File upload"),
    ("Key and Mouse Press", "/keypress", "Keyboard and Mouse Input"),
    ("Modal", "/modal", "Modal"),
    ("Page Scroll", "/scroll", "Large page content"),
    ("Radio Button", "/radiobutton", "Radio buttons"),
    ("Switch Window", "/switch-window", "Switch Window"),
    ("Complete Web Form", "/form", "Complete Web Form"),
]


# ---------- home page ----------
@pytest.mark.smoke
@pytest.mark.parametrize("name, path, heading", COMPONENTS, ids=[x[0] for x in COMPONENTS])
def test_home_page_link(driver, name, path, heading):
    page = c.HomePage(driver).open()
    page.open_component(name)
    page.wait.until(EC.url_to_be(BASE_URL + path))
    if heading:
        page.wait.until(EC.text_to_be_present_in_element(page.HEADING, heading))


# ---------- autocomplete ----------
def test_address_can_be_typed_by_hand(driver):
    page = c.AutocompletePage(driver).open()
    address = {
        "Street address": "1600",
        "Street address 2": "Amphitheatre Parkway",
        "City": "Mountain View",
        "State": "CA",
        "Zip code": "94043",
        "Country": "United States",
    }
    for name, text in address.items():
        page.type_text(page.DETAILS[name], text)
    assert {name: page.value_of(loc) for name, loc in page.DETAILS.items()} == address


@pytest.mark.xfail(
    strict=True,
    raises=TimeoutException,
    reason="Site bug: its Google Maps account has no billing, so no suggestions load",
)
def test_address_suggestions_appear(driver):
    page = c.AutocompletePage(driver, timeout=10).open()
    page.type_text(page.ADDRESS, "1600 Amphitheatre Parkway")
    page.find(page.SUGGESTION)


# ---------- buttons ----------
@pytest.mark.parametrize(
    "name",
    ["Primary", "Success", "Info", "Warning", "Danger", "Link",
     "Left", "Middle", "Right", "1", "2"],
)
def test_button_click(driver, name):
    page = c.ButtonsPage(driver).open()
    page.record_clicks()
    page.click(page.button(name))
    assert page.clicked == [name]


def test_button_dropdown(driver):
    page = c.ButtonsPage(driver).open()
    page.click(page.DROPDOWN)
    assert page.find(page.DROPDOWN_MENU).text.splitlines() == [
        "Dropdown link 1", "Dropdown link 2",
    ]


# ---------- checkbox ----------
def test_checkboxes_are_independent(driver):
    page = c.CheckboxPage(driver).open()
    assert page.states == [False, False, False]
    page.click(page.CHECKBOXES[0])
    page.click(page.CHECKBOXES[2])
    assert page.states == [True, False, True]
    page.click(page.CHECKBOXES[0])
    assert page.states == [False, False, True]


# ---------- datepicker ----------
def test_datepicker_type_date(driver):
    page = c.DatepickerPage(driver).open()
    page.enter_date("11/25/2026")
    assert page.value_of(page.DATE) == "11/25/2026"


def test_datepicker_pick_today(driver):
    page = c.DatepickerPage(driver).open()
    before = date.today()
    page.pick_today()
    # Two possible answers only if midnight passes during the test.
    assert page.value_of(page.DATE) in {
        day.strftime("%m/%d/%Y") for day in (before, date.today())
    }


# ---------- drag and drop ----------
def test_drop_image_in_box(driver):
    page = c.DragDropPage(driver).open()
    assert page.find(page.BOX).text == "Drop here"
    page.drag_image_to_box()
    assert page.find(page.BOX).text == "Dropped!"


def test_drop_image_outside_box(driver):
    page = c.DragDropPage(driver).open()
    start = page.find(page.IMAGE).location
    page.drag_image_by(0, 30)
    assert page.find(page.IMAGE).location != start
    assert page.find(page.BOX).text == "Drop here"


# ---------- dropdown ----------
@pytest.mark.parametrize("name, path, heading", COMPONENTS, ids=[x[0] for x in COMPONENTS])
def test_dropdown_link(driver, name, path, heading):
    page = c.DropdownPage(driver).open()
    page.choose(name)
    page.wait.until(EC.url_to_be(BASE_URL + path))
    if heading:
        page.wait.until(EC.text_to_be_present_in_element(page.HEADING, heading))


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Site bug: the File Download page is missing (404)",
)
def test_dropdown_file_download_link(driver):
    page = c.DropdownPage(driver).open()
    page.choose("File Download")
    page.wait.until(EC.url_to_be(BASE_URL + "/filedownload"))
    assert "doesn't exist" not in page.heading


# ---------- enabled and disabled ----------
def test_enabled_input(driver):
    page = c.EnabledPage(driver).open()
    page.type_text(page.ENABLED, "Hello")
    assert page.value_of(page.ENABLED) == "Hello"


def test_disabled_input(driver):
    page = c.EnabledPage(driver).open()
    field = page.find(page.DISABLED)
    assert not field.is_enabled()
    with pytest.raises(ElementNotInteractableException):
        field.send_keys("Hello")


# ---------- file upload ----------
def test_choose_and_reset_file(driver):
    page = c.FileUploadPage(driver).open()
    page.choose_file(SAMPLE_FILE)
    assert page.value_of(page.FILE_NAME) == "sample.txt"
    page.click(page.RESET)
    assert page.value_of(page.FILE_NAME) == ""


# ---------- key and mouse press ----------
def test_keyboard_input(driver):
    page = c.KeypressPage(driver).open()
    page.click(page.NAME)
    ActionChains(driver).key_down(Keys.SHIFT).send_keys("r").key_up(
        Keys.SHIFT
    ).send_keys("amm", Keys.BACKSPACE).perform()
    assert page.value_of(page.NAME) == "Ram"


def test_tab_moves_to_button(driver):
    page = c.KeypressPage(driver).open()
    page.find(page.NAME).send_keys(Keys.TAB)
    assert driver.switch_to.active_element == page.find(page.BUTTON)


def test_mouse_click_focuses_button(driver):
    page = c.KeypressPage(driver).open()
    button = page.find(page.BUTTON)
    ActionChains(driver).move_to_element(button).click().perform()
    assert driver.switch_to.active_element == button


# ---------- modal ----------
@pytest.mark.parametrize(
    "closer", [c.ModalPage.CLOSE, c.ModalPage.CROSS], ids=["close-button", "cross"]
)
def test_modal_opens_and_closes(driver, closer):
    page = c.ModalPage(driver).open()
    page.open_modal()
    assert page.find(page.TITLE).text == "Modal title"
    assert page.find(page.BODY).text == "Some text here"
    page.click(closer)
    page.wait_closed()


@pytest.mark.xfail(
    strict=True,
    raises=TimeoutException,
    reason="Site bug: the OK button does nothing, so the modal stays open",
)
def test_modal_ok_button_closes_it(driver):
    page = c.ModalPage(driver, timeout=5).open()
    page.open_modal()
    page.click(page.OK)
    page.wait_closed()


# ---------- page scroll ----------
def test_scroll_to_fields(driver):
    size = driver.get_window_size()
    driver.set_window_size(1200, 600)  # small enough that the fields start off screen
    try:
        page = c.ScrollPage(driver).open()
        assert not page.in_view(page.NAME)
        page.scroll_down(5000)
        page.wait.until(lambda _: page.in_view(page.NAME))
        page.type_text(page.NAME, "Ram Shyam")
        page.type_text(page.DATE, "11/25/2026")
        assert page.value_of(page.NAME) == "Ram Shyam"
        assert page.value_of(page.DATE) == "11/25/2026"
    finally:
        driver.set_window_size(size["width"], size["height"])


# ---------- radio button ----------
def test_only_one_radio_button_selected(driver):
    page = c.RadioButtonPage(driver).open()
    assert page.selected == [1]
    for number in (2, 3, 1):
        page.click(page.radio(number))
        assert page.selected == [number]


@pytest.mark.xfail(
    strict=True, reason="Site bug: labels 2 and 3 are not linked to their radio buttons"
)
@pytest.mark.parametrize("number", [2, 3])
def test_radio_label_selects_button(driver, number):
    page = c.RadioButtonPage(driver).open()
    page.click(page.label(number))
    assert page.selected == [number]


# ---------- switch window ----------
def test_new_tab(driver):
    page = c.SwitchWindowPage(driver).open()
    original = driver.current_window_handle
    try:
        page.open_new_tab()
        page.wait.until(
            EC.text_to_be_present_in_element(page.HEADING, "Welcome to Formy")
        )
    finally:
        if driver.current_window_handle != original:
            driver.close()
            driver.switch_to.window(original)
    assert page.heading == "Switch Window"


def test_alert(driver):
    page = c.SwitchWindowPage(driver).open()
    alert = page.open_alert()
    text = alert.text
    alert.accept()
    assert text == "This is a test alert!"
