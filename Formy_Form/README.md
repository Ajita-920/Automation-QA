# Formy tests

Selenium + pytest tests for every component on
<https://formy-project.herokuapp.com>, using the Page Object Model.

**Covered:** home page links, autocomplete, buttons, checkbox, datepicker, drag and
drop, dropdown, enabled/disabled inputs, file upload, key and mouse press, modal,
page scroll, radio button, switch window/alert, and the complete web form.

## Setup

```bash
cd Formy_Form
pip install -r requirements.txt
```

You need Chrome or Firefox. If Chrome is missing, Selenium downloads it on the
first run, which can take several minutes.

## Run

```bash
pytest                              # all tests, Chrome, no visible window
pytest --headed                     # watch the browser
pytest --browser firefox            # use Firefox
pytest -m smoke                     # every page opens, the form submits
pytest tests/test_components.py     # only the component pages
pytest -k modal                     # only tests with "modal" in the name
```

The report is saved to `reports/report.html`, with a screenshot for each failure.

## Layout

| Path | Contents |
| --- | --- |
| `pages/base_page.py` | Helpers shared by all page objects |
| `pages/components.py` | Page objects for the component pages |
| `pages/form_page.py`, `pages/thanks_page.py` | Complete web form and its confirmation page |
| `tests/test_components.py` | Every component page |
| `tests/test_form_fields.py` | Each field of the web form |
| `tests/test_form_submit.py` | Full form submission |
| `data/form_data.csv` | People used in the submission tests; add a row to add a test |
| `data/sample.txt` | File used in the upload test |
| `conftest.py` | Browser setup and failure screenshots |

## Known bugs in the site

These tests are marked `xfail` (expected to fail). If the site is fixed, the run
fails to tell you to remove the marker.

1. Web form: several education radio buttons can be selected at the same time.
2. Web form: an empty form is accepted. Submit is only a link to `/thanks`. The data
   is never sent, so the tests cannot check that it was saved.
3. Autocomplete: no address suggestions appear (Google Maps billing is not enabled).
4. Dropdown: the File Download link leads to a 404 page.
5. Modal: the OK button does nothing.
6. Radio button: clicking the text of buttons 2 and 3 does not select them.
