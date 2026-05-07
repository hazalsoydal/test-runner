"""
example_appium_tests.py
───────────────────────
Örnek Appium (mobil) test dosyası.

Gerçek hayatta appium.webdriver.Remote() ile bir Android emülatörüne bağlanır.
Burada mock kullanıyoruz — sisteme yükleyip direkt çalıştırabilirsin.
"""

import pytest
from unittest.mock import MagicMock, patch


# ── Appium driver fixture ──────────────────────────────────────────────────────
@pytest.fixture
def appium_driver():
    """Sahte Appium mobil driver."""
    driver = MagicMock()
    driver.current_activity = ".MainActivity"
    driver.is_app_installed.return_value = True
    driver.find_element.return_value = MagicMock()
    yield driver
    driver.quit()


# ── Test 1: App launch ─────────────────────────────────────────────────────────
def test_appium_app_launches_correctly(appium_driver):
    """
    Uygulama açıldığında MainActivity başlıyor mu?
    Gerçek: desired_caps ile emülatöre bağlanır.
    """
    appium_driver.start_activity("com.myapp", ".MainActivity")

    assert appium_driver.current_activity == ".MainActivity", \
        f"Wrong activity: {appium_driver.current_activity}"

    print(f"✓ App launched: {appium_driver.current_activity}")


# ── Test 2: Login ekranı ───────────────────────────────────────────────────────
def test_appium_login_screen_elements(appium_driver):
    """Login ekranında kullanıcı adı, şifre ve buton var mı?"""
    elements = {
        "username_input": appium_driver.find_element("id", "com.myapp:id/username"),
        "password_input": appium_driver.find_element("id", "com.myapp:id/password"),
        "login_button":   appium_driver.find_element("id", "com.myapp:id/loginBtn"),
    }

    for name, el in elements.items():
        assert el is not None, f"Element not found: {name}"

    print("✓ All login screen elements found")


# ── Test 3: Swipe gesture ──────────────────────────────────────────────────────
def test_appium_swipe_carousel(appium_driver):
    """
    Ana ekrandaki carousel'de swipe çalışıyor mu?
    Gerçek: appium_driver.swipe(start_x, start_y, end_x, end_y)
    """
    # Ekran boyutları
    appium_driver.get_window_size.return_value = {"width": 1080, "height": 1920}
    size = appium_driver.get_window_size()

    start_x = int(size["width"] * 0.8)
    end_x   = int(size["width"] * 0.2)
    y       = int(size["height"] * 0.5)

    appium_driver.swipe(start_x, y, end_x, y, duration=500)
    appium_driver.swipe.assert_called_once()

    print(f"✓ Swipe gesture executed: ({start_x},{y}) → ({end_x},{y})")


# ── Test 4: Push notification tap ─────────────────────────────────────────────
def test_appium_notification_deep_link(appium_driver):
    """Bildirime tıklayınca doğru sayfaya gidiyor mu?"""
    appium_driver.open_notifications()
    notification = appium_driver.find_element("xpath", '//android.widget.TextView[@text="New message"]')
    notification.click()

    # Deep link sonrası activity kontrolü
    appium_driver.current_activity = ".MessageActivity"
    assert appium_driver.current_activity == ".MessageActivity", \
        "Deep link yanlış activity açtı!"

    print(f"✓ Notification deep link → {appium_driver.current_activity}")


# ── Test 5: Offline mode — intentional failure ─────────────────────────────────
def test_appium_offline_graceful_error(appium_driver):
    """
    İnternet yokken uygulama çökmemeli, hata mesajı göstermeli.
    Bu test BAŞARISIZ olacak — offline banner mock'u göstermiyor.
    """
    # Ağı kapat
    appium_driver.set_network_connection(0)  # 0 = no connectivity

    # Refresh dene
    refresh_btn = appium_driver.find_element("id", "com.myapp:id/refreshBtn")
    refresh_btn.click()

    # Offline banner görünmeli
    offline_banner = appium_driver.find_element("id", "com.myapp:id/offlineBanner")
    offline_banner.is_displayed.return_value = False  # mock: göstermiyor

    assert offline_banner.is_displayed(), \
        "FAIL: Offline banner görüntülenmiyor! Uygulama offline durumu handle etmiyor."


# ── Test 6: App installed check ────────────────────────────────────────────────
def test_appium_app_is_installed(appium_driver):
    """Uygulama cihaza kurulu mu?"""
    package = "com.myapp.android"
    is_installed = appium_driver.is_app_installed(package)

    assert is_installed, f"App not installed: {package}"
    print(f"✓ App is installed: {package}")
