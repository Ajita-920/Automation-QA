"""Each field of the form, tested on its own."""
from datetime import date

import pytest

from pages.form_page import FormPage

TEXT_FIELDS = [
    pytest.param(FormPage.FIRST_NAME, "Enter first name", id="first-name"),
    pytest.param(FormPage.LAST_NAME, "Enter last name", id="last-name"),
    pytest.param(FormPage.JOB_TITLE, "Enter your job title", id="job-title"),
]


# ---------- initial state ----------
def test_page_heading(form):
    assert form.driver.title == "Formy"
    assert form.find(form.HEADING).text == "Complete Web Form"


def test_form_starts_empty(form):
    for field in (form.FIRST_NAME, form.LAST_NAME, form.JOB_TITLE, form.DATE):
        assert form.value_of(field) == ""
    assert form.selected(form.EDUCATION) == []
    assert form.selected(form.SEX) == []
    assert form.experience.first_selected_option.text == "Select an option"


# ---------- text fields ----------
@pytest.mark.parametrize("field, placeholder", TEXT_FIELDS)
def test_text_field_placeholder(form, field, placeholder):
    assert form.find(field).get_attribute("placeholder") == placeholder


@pytest.mark.parametrize("field, placeholder", TEXT_FIELDS)
@pytest.mark.parametrize(
    "text",
    ["Ram", "Anne Marie O'Neil-Smith", "श्रेष्ठ", "12345 !@#$%", "x" * 255],
    ids=["simple", "punctuation", "unicode", "symbols", "long"],
)
def test_text_field_accepts_input(form, field, placeholder, text):
    form.type_text(field, text)
    assert form.value_of(field) == text


@pytest.mark.parametrize("field, placeholder", TEXT_FIELDS)
def test_text_field_can_be_replaced(form, field, placeholder):
    form.type_text(field, "Old")
    form.type_text(field, "New")
    assert form.value_of(field) == "New"


# ---------- education (radio buttons) ----------
@pytest.mark.parametrize("level", FormPage.EDUCATION)
def test_select_education(form, level):
    form.select_education(level)
    assert form.selected(form.EDUCATION) == [level]


@pytest.mark.xfail(
    strict=True,
    reason="Site bug: radio buttons have no shared 'name', so several stay selected",
)
def test_only_one_education_can_be_selected(form):
    form.select_education("High School")
    form.select_education("College")
    assert form.selected(form.EDUCATION) == ["College"]


# ---------- sex (checkboxes) ----------
@pytest.mark.parametrize("option", FormPage.SEX)
def test_checkbox_ticks_and_unticks(form, option):
    form.toggle_sex(option)
    assert form.selected(form.SEX) == [option]
    form.toggle_sex(option)
    assert form.selected(form.SEX) == []


# ---------- years of experience (dropdown) ----------
def test_experience_options(form):
    assert [option.text for option in form.experience.options] == [
        "Select an option", "0-1", "2-4", "5-9", "10+",
    ]


@pytest.mark.parametrize(
    "years, value", [("0-1", "1"), ("2-4", "2"), ("5-9", "3"), ("10+", "4")]
)
def test_select_experience(form, years, value):
    form.select_experience(years)
    assert form.experience.first_selected_option.text == years
    assert form.value_of(form.EXPERIENCE) == value


# ---------- date picker ----------
@pytest.mark.parametrize("value", ["11/25/2026", "01/01/2000", "02/29/2028"])
def test_type_valid_date(form, value):
    form.enter_date(value)
    assert form.value_of(form.DATE) == value


def test_pick_today_from_calendar(form):
    before = date.today()
    form.pick_today()
    # Two possible answers only if midnight passes during the test.
    assert form.value_of(form.DATE) in {
        day.strftime("%m/%d/%Y") for day in (before, date.today())
    }


def test_impossible_date_is_corrected(form):
    """The picker rolls 30 February over to 2 March instead of keeping it."""
    form.enter_date("02/30/2026")
    assert form.value_of(form.DATE) == "03/02/2026"
