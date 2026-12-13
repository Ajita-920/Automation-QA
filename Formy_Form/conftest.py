import os

import pytest
import pytest_html
from selenium import webdriver
from selenium.common.exceptions import WebDriverException

from pages.form_page import FormPage

SNAP_FIREFOX = "/snap/firefox/current/usr/lib/firefox/firefox"
SNAP_GECKODRIVER = "/snap/bin/geckodriver"


def pytest_addoption(parser):
    parser.addoption("--browser", choices=["chrome", "firefox"], default="chrome")
    parser.addoption("--headed", action="store_true", help="show the browser window")


def start_chrome(headed):
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    if not headed:
        options.add_argument("--headless=new")
    return webdriver.Chrome(options=options)


def start_firefox(headed):
    options = webdriver.FirefoxOptions()
    options.add_argument("--width=1920")
    options.add_argument("--height=1080")
    if not headed:
        options.add_argument("-headless")
    service = None
    # Ubuntu installs Firefox as a snap, which Selenium cannot start by itself.
    if os.path.exists(SNAP_FIREFOX) and os.path.exists(SNAP_GECKODRIVER):
        options.binary_location = SNAP_FIREFOX
        service = webdriver.FirefoxService(SNAP_GECKODRIVER)
    return webdriver.Firefox(options=options, service=service)


@pytest.fixture(scope="session")
def driver(request):
    """One browser for the whole run; each test opens its page again."""
    start = {"chrome": start_chrome, "firefox": start_firefox}
    browser = start[request.config.getoption("--browser")](
        request.config.getoption("--headed")
    )
    browser.set_page_load_timeout(60)  # the Heroku app can be slow to wake up
    yield browser
    browser.quit()


@pytest.fixture
def form(driver):
    return FormPage(driver).open()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach a screenshot to the HTML report when a test fails."""
    outcome = yield
    report = outcome.get_result()
    browser = item.funcargs.get("driver")
    if report.when == "call" and report.failed and browser:
        try:
            image = browser.get_screenshot_as_base64()
        except WebDriverException:  # e.g. an alert is open or the browser crashed
            return
        report.extras = getattr(report, "extras", []) + [pytest_html.extras.png(image)]
