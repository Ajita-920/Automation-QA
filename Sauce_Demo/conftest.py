import os
import shutil
import tempfile
from pathlib import Path

import pytest
import pytest_html
from selenium import webdriver
from selenium.common.exceptions import WebDriverException

from pages.login_page import LoginPage
from pages.shop_pages import InventoryPage
from settings import USERNAME

SNAP_FIREFOX = "/snap/firefox/current/usr/lib/firefox/firefox"
SNAP_GECKODRIVER = "/snap/bin/geckodriver"
REPORTS = Path(__file__).resolve().parent / "reports"


def pytest_addoption(parser):
    parser.addoption("--browser", choices=["chrome", "firefox"], default="chrome")
    parser.addoption("--headed", action="store_true", help="show the browser window")


def start_chrome(headed, download_dir):
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    options.add_experimental_option(
        "prefs",
        {
            "download.default_directory": str(download_dir),
            # Stop Chrome's "change your password" pop-up, which covers the page
            # because secret_sauce is a publicly known password.
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        },
    )
    if not headed:
        options.add_argument("--headless=new")
    return webdriver.Chrome(options=options)


def start_firefox(headed, download_dir):
    options = webdriver.FirefoxOptions()
    options.add_argument("--width=1920")
    options.add_argument("--height=1080")
    options.set_preference("browser.download.folderList", 2)
    options.set_preference("browser.download.dir", str(download_dir))
    options.set_preference("browser.download.open_pdf_attachments_inline", False)
    options.set_preference("browser.helperApps.neverAsk.saveToDisk", "application/pdf")
    options.set_preference("pdfjs.disabled", True)
    if not headed:
        options.add_argument("-headless")
    service = None
    # Ubuntu installs Firefox as a snap, which Selenium cannot start by itself.
    if os.path.exists(SNAP_FIREFOX) and os.path.exists(SNAP_GECKODRIVER):
        options.binary_location = SNAP_FIREFOX
        service = webdriver.FirefoxService(SNAP_GECKODRIVER)
    return webdriver.Firefox(options=options, service=service)


@pytest.fixture(scope="session")
def download_dir():
    """A folder only this run uses, so two runs at once cannot disturb each other."""
    REPORTS.mkdir(exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="downloads-", dir=REPORTS))
    yield folder
    shutil.rmtree(folder, ignore_errors=True)


@pytest.fixture(scope="session")
def driver(request, download_dir):
    """One browser for the whole run; each test starts logged out."""
    start = {"chrome": start_chrome, "firefox": start_firefox}
    browser = start[request.config.getoption("--browser")](
        request.config.getoption("--headed"), download_dir
    )
    browser.set_page_load_timeout(60)
    yield browser
    browser.quit()


@pytest.fixture
def login_page(driver):
    return LoginPage(driver).open_logged_out()


@pytest.fixture
def login_as(login_page):
    """Log in as the given user and return the products page."""

    def login(username):
        login_page.login(username)
        return InventoryPage(login_page.driver).wait_until_open()

    return login


@pytest.fixture
def shop(login_as):
    """The products page, logged in as the normal user with an empty cart."""
    return login_as(USERNAME)


@pytest.fixture
def downloads(download_dir):
    """The download folder, emptied."""
    for file in download_dir.iterdir():
        file.unlink()
    return download_dir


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
