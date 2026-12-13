"""Filling in the whole form and submitting it."""
import csv
from pathlib import Path

import pytest
from selenium.common.exceptions import TimeoutException

from pages.thanks_page import ThanksPage

DATA_FILE = Path(__file__).parent.parent / "data" / "form_data.csv"
with DATA_FILE.open(newline="", encoding="utf-8") as csv_file:
    PEOPLE = list(csv.DictReader(csv_file))


@pytest.mark.smoke
@pytest.mark.parametrize("person", PEOPLE, ids=lambda p: p["job_title"])
def test_submit_complete_form(form, person):
    form.fill(**person)

    # Everything is still filled in correctly just before submitting
    assert form.value_of(form.FIRST_NAME) == person["first_name"]
    assert form.value_of(form.LAST_NAME) == person["last_name"]
    assert form.value_of(form.JOB_TITLE) == person["job_title"]
    assert form.selected(form.EDUCATION) == [person["education"]]
    assert form.selected(form.SEX) == [person["sex"]]
    assert form.experience.first_selected_option.text == person["experience"]
    assert form.value_of(form.DATE) == person["date"]

    form.submit()

    thanks = ThanksPage(form.driver).wait_until_loaded()
    assert thanks.heading == "Thanks for submitting your form"
    assert thanks.alert == "The form was successfully submitted!"


@pytest.mark.xfail(
    strict=True,
    reason="Site bug: Submit is a plain link, so an empty form is accepted",
)
def test_empty_form_is_rejected(form):
    form.submit()
    # A rejected form never reaches the confirmation page.
    with pytest.raises(TimeoutException):
        ThanksPage(form.driver, timeout=10).wait_until_loaded()
