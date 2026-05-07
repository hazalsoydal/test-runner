"""
tests/test_dashboard.py — Dashboard testleri.
"""

import pytest
from unittest.mock import MagicMock
from pages.dashboard_page import DashboardPage


@pytest.fixture
def driver():
    mock = MagicMock()
    mock.current_url = "https://myapp.com/dashboard"
    mock.find_element.return_value = MagicMock(text="Welcome, Hazal!", is_displayed=MagicMock(return_value=True))
    yield mock


def test_dashboard_url_is_correct(driver):
    page = DashboardPage(driver)
    assert page.is_loaded(), "Dashboard URL yanlış!"
    print(f"✓ Dashboard URL doğru: {driver.current_url}")


def test_logout_button_clickable(driver):
    page = DashboardPage(driver)
    page.logout()
    driver.find_element.assert_called()
    print("✓ Logout butonu tıklandı")
