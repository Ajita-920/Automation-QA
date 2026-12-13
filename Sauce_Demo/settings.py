"""Settings that can be changed in a .env file (see .env.example).

The defaults are the public test account printed on the Sauce Demo login page.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

BASE_URL = os.getenv("SAUCE_URL", "https://www.saucedemo.com").rstrip("/")
USERNAME = os.getenv("SAUCE_USERNAME", "standard_user")
PASSWORD = os.getenv("SAUCE_PASSWORD", "secret_sauce")
