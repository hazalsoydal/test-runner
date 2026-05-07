"""
tests/test_login.py — Login tests using POM (Page Object Model).

POM pattern:
  - Test file sadece "ne test edilecek" sorusunu cevaplar
  - "Nasıl tıklanır, nasıl bulunur" sorusu Page Object'te
  - Selenium driver değişse sadece page object güncellenir, testler değil
"""

import pytest
from unittest.mock import MagicMock
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage


@pytest.fixture
def driver():
    """Sahte Selenium driver — gerçek projede webdriver.Chrome() olur."""
    mock = MagicMock()
    mock.current_url = "https://myapp.com/dashboard"
    mock.find_element.return_value = MagicMock(text="Welcome, Hazal!")
    yield mock
    mock.quit()


def test_successful_login(driver):
    """Doğru bilgilerle giriş → dashboard'a yönlendirilmeli."""
    login = LoginPage(driver)
    login.open().enter_username("hazal@test.com").enter_password("pass123").submit()

    dashboard = DashboardPage(driver)
    assert dashboard.is_loaded(), "Dashboard yüklenemedi!"
    print("✓ Login başarılı, dashboard açıldı")


def test_welcome_message_shown(driver):
    """Dashboard'da hoşgeldin mesajı görünmeli."""
    dashboard = DashboardPage(driver)
    welcome   = dashboard.get_welcome_text()

    assert "Welcome" in welcome, f"Hoşgeldin mesajı yok: '{welcome}'"
    print(f"✓ Hoşgeldin mesajı: '{welcome}'")


def test_login_with_empty_credentials(driver):
    """Boş form gönderilince hata mesajı çıkmalı — kasıtlı FAIL örneği."""
    error_el = MagicMock()
    error_el.text = ""          # hata mesajı YOK → test fail olacak
    driver.find_element.return_value = error_el

    login = LoginPage(driver)
    login.open().submit()

    error_text = login.get_error_message()
    assert error_text != "", \
        "FAIL: Boş credentials ile submit sonrası hata mesajı görünmüyor!"
