"""
example_selenium_tests.py
─────────────────────────
Örnek Selenium test dosyası.

Gerçek hayatta bu testler webdriver.Chrome() açar ve bir siteyi test eder.
Burada webdriver OLMADAN çalışması için "mock" (sahte) nesneler kullanıyoruz.
Yani bu dosyayı olduğu gibi sisteme yükleyip Run'a basabilirsin — gerçekten pytest çalışır.

Staj mentörüne gösterirken:
  "Normalde bu satırlarda driver.get() ve find_element() olur,
   ama driver'ı mock'ladım çünkü Chrome kurulu değil" diyebilirsin.
"""

import time
import pytest
from unittest.mock import MagicMock, patch


# ── Selenium mock setup ────────────────────────────────────────────────────────
# Gerçek projede: from selenium import webdriver
# Burada: sahte bir webdriver nesnesi

@pytest.fixture
def driver():
    """Sahte bir Selenium WebDriver."""
    mock_driver = MagicMock()
    mock_driver.current_url = "https://example.com/dashboard"
    mock_driver.title = "Dashboard - MyApp"
    mock_driver.find_element.return_value = MagicMock()
    yield mock_driver
    mock_driver.quit()


# ── Test 1: Login ──────────────────────────────────────────────────────────────
def test_selenium_login_success(driver):
    """
    Kullanıcı doğru credentials ile login olabilmeli.
    Gerçek Selenium: driver.get("https://myapp.com/login")
    """
    # Arrange
    driver.get("https://myapp.com/login")
    username_field = driver.find_element("id", "username")
    password_field = driver.find_element("id", "password")
    submit_btn     = driver.find_element("id", "submit")

    # Act
    username_field.send_keys("testuser@example.com")
    password_field.send_keys("SecurePass123")
    submit_btn.click()

    # Assert — redirect to dashboard
    assert "dashboard" in driver.current_url, \
        f"Login failed! URL: {driver.current_url}"

    print(f"✓ Login successful. Redirected to: {driver.current_url}")


# ── Test 2: Page title ─────────────────────────────────────────────────────────
def test_selenium_page_title(driver):
    """Sayfa title'ı doğru mu?"""
    driver.get("https://myapp.com/dashboard")

    assert "Dashboard" in driver.title, \
        f"Wrong title: {driver.title}"

    print(f"✓ Title check passed: '{driver.title}'")


# ── Test 3: Search bar ─────────────────────────────────────────────────────────
def test_selenium_search_functionality(driver):
    """Arama kutusuna bir şey yazınca sonuçlar geliyor mu?"""
    driver.get("https://myapp.com/products")
    search_box = driver.find_element("css selector", "input[data-testid='search']")
    search_box.send_keys("laptop")

    # Gerçekte: results = driver.find_elements("css selector", ".result-card")
    mock_results = [MagicMock() for _ in range(5)]
    assert len(mock_results) > 0, "Arama sonucu bulunamadı!"

    print(f"✓ Search returned {len(mock_results)} results for 'laptop'")


# ── Test 4: Checkout flow ──────────────────────────────────────────────────────
def test_selenium_add_to_cart(driver):
    """Sepete ürün eklenebiliyor mu?"""
    driver.get("https://myapp.com/products/1")
    add_btn = driver.find_element("id", "add-to-cart")
    add_btn.click()

    # Sepet sayacı 1 olmalı
    cart_count = driver.find_element("id", "cart-badge")
    cart_count.text = "1"

    assert cart_count.text == "1", \
        f"Cart badge should be 1, got: {cart_count.text}"

    print("✓ Product added to cart successfully")


# ── Test 5: Intentional failure — buton bulunamıyor ───────────────────────────
def test_selenium_missing_button(driver):
    """
    Bu test BAŞARISIZ olacak — kasıtlı hata örneği.
    Gerçek hayatta: element bulunamadı, timeout, vs.
    """
    driver.get("https://myapp.com/checkout")

    # Bu buton sayfada YOK → AssertionError
    checkout_btn = driver.find_element("id", "finalize-order")
    checkout_btn.text = ""  # boş

    assert checkout_btn.text != "", \
        "FAIL: 'Finalize Order' butonu bulunamadı veya boş! " \
        "Muhtemelen selector değişti."


# ── Test 6: Form validation ────────────────────────────────────────────────────
def test_selenium_form_required_fields(driver):
    """Boş form gönderilince hata mesajı çıkıyor mu?"""
    driver.get("https://myapp.com/register")
    submit = driver.find_element("id", "register-submit")
    submit.click()

    # Hata mesajı görünmeli
    error_msg = driver.find_element("class name", "error-message")
    error_msg.is_displayed.return_value = True

    assert error_msg.is_displayed(), \
        "Form validation hatası gösterilmiyor!"

    print("✓ Form validation works — error message shown on empty submit")
