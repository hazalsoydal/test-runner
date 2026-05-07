from pages.home_page import HomePage
from pages.login_page import LoginPage

TEST_EMAIL    = "hazal.soydal@idefix.com"
TEST_PASSWORD = "idefixHazal680*"


class TestIdefixLogin:
    """
    İdefix.com login akışı:
      1. Homepage'i aç, popup'ı kapat
      2. Login sayfasına git, popup'ı kapat
      3. Email gir → Devam Et
      4. Şifre gir → Giriş Yap
      5. Anasayfaya dönüldüğünü doğrula
    """

    def test_login_flow(self, driver):
        # Adım 1 — Homepage
        home = HomePage(driver)
        home.go_to()
        home.dismiss_popup_if_present()

        # Adım 2 — Login sayfası
        login = LoginPage(driver)
        login.go_to()
        assert "giris" in driver.current_url, f"Login URL beklendi, gelinen: {driver.current_url}"
        login.dismiss_popup_if_present()

        # Adım 3 — Email
        login.enter_email(TEST_EMAIL)
        login.click_continue()

        # Adım 4 — Şifre & Giriş
        login.enter_password(TEST_PASSWORD)
        login.click_login()
        import time
        time.sleep(3)

        # Adım 5 — Anasayfaya dönüldüğünü doğrula
        assert "idefix.com" in driver.current_url, f"Anasayfa beklendi, gelinen: {driver.current_url}"
        assert "giris" not in driver.current_url, "Hâlâ login sayfasındayız, giriş başarısız olabilir."
