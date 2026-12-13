# Formy "Complete Web Form" tests

Selenium + pytest tests for <https://formy-project.herokuapp.com/form>, using the
Page Object Model.

## Setup

```bash
cd Formy_Form
pip install -r requirements.txt
```

You need Chrome or Firefox. If Chrome is missing, Selenium downloads it on the
first run, which can take several minutes.

## Run

```bash
pytest                      # all tests, Chrome, no visible window
pytest --headed             # watch the browser
pytest --browser firefox    # use Firefox
pytest -m smoke             # only the full fill-and-submit tests
```

The report is saved to `reports/report.html`, with a screenshot for each failure.

## Layout

| Path | Contents |
| --- | --- |
| `pages/` | Page objects: locators and actions |
| `tests/test_form_fields.py` | Each field on its own |
| `tests/test_form_submit.py` | Full form submission |
| `data/form_data.csv` | People used in the submission tests; add a row to add a test |
| `conftest.py` | Browser setup and failure screenshots |

## Known bugs in the site

These tests are marked `xfail` (expected to fail). If the site is fixed, the run
fails to tell you to remove the marker.

1. Several education radio buttons can be selected at the same time.
2. An empty form is accepted: Submit is only a link to `/thanks`. The form data is
   never sent, so the tests can check the confirmation page but not saved data.
