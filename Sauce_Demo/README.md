# Sauce Demo tests

Selenium + pytest tests for the online shop <https://www.saucedemo.com>, using the
Page Object Model.

## What is tested

| File | Covers |
| --- | --- |
| `tests/test_login.py` | Valid users, error messages, locked pages, logout |
| `tests/test_products.py` | Product list, sorting, add/remove, product details |
| `tests/test_cart.py` | Cart contents, removing, refresh, continue shopping |
| `tests/test_checkout.py` | Full purchase, required fields, totals and tax, PDF download |
| `tests/test_menu.py` | Side menu, reset, footer links, Dynamic Catalog pages |
| `tests/test_full_journey.py` | One long test: login, sort, buy, catalog pages, logout |
| `tests/test_problem_users.py` | The same checks for each special user, see below |

## Setup

```bash
cd Sauce_Demo
pip install -r requirements.txt
```

You need Chrome or Firefox. If Chrome is missing, Selenium downloads it on the
first run, which can take several minutes.

## Run

```bash
pytest                       # all tests, Chrome, no visible window
pytest --headed              # watch the browser
pytest --browser firefox     # use Firefox
pytest -m smoke              # login and one complete purchase
pytest tests/test_cart.py    # one file
```

The report is saved to `reports/report.html`, with a screenshot for each failure.
The full journey test also saves a picture of the order to `reports/order_summary.png`.

The tests log in with Sauce Demo's public test account. To use another address or
account, copy `.env.example` to `.env` and edit it. `.env` is ignored by Git.

## Other folders

| Path | Contents |
| --- | --- |
| `pages/` | Page objects: locators and actions |
| `data/login_errors.csv` | Failed logins; add a row to add a test |
| `data/products.csv` | Expected product names and prices |
| `settings.py`, `.env.example` | Site address and login |
| `conftest.py` | Browser setup, login and failure screenshots |

## Known bugs in the site

These tests are marked `xfail` (expected to fail). If the site is fixed, the run
fails to tell you to remove the marker.

Bugs for the normal user (`standard_user`):

1. An empty cart can be checked out.
2. After *Reset App State*, the product button still says *Remove*.
3. The item total is not always rounded: the jacket and the onesie together show
   `$57.980000000000004`.

Sauce Demo also has users that are broken on purpose, to practise finding bugs:

| User | Bugs found by these tests |
| --- | --- |
| `problem_user` | Same image for every product; sorting does nothing; some products cannot be added; products cannot be removed; a link opens the wrong product; the last name cannot be typed, so checkout is impossible |
| `error_user` | Sorting shows an error; some products cannot be added; products cannot be removed; the last name cannot be typed; *Finish* does nothing |
| `visual_user` | Prices are wrong |

`performance_glitch_user` is only slow, so all its tests pass.
