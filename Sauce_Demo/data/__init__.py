"""Loads the CSV test data."""
import csv
from decimal import Decimal
from pathlib import Path


def read_csv(name):
    with (Path(__file__).parent / name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


LOGIN_ERRORS = read_csv("login_errors.csv")
PRODUCTS = {row["name"]: Decimal(row["price"]) for row in read_csv("products.csv")}
