from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class LoginPage(BasePage):
    URL = "https://www.idefix.com/giris"

    EMAIL_INPUT     = (By.NAME, "emailOrPhone")
    PASSWORD_INPUT  = (By.NAME, "password")

    CONTINUE_BUTTON = (By.XPATH, "//button[@type='submit' and contains(text(),'Devam Et')]")
    LOGIN_BUTTON    = (By.XPATH, "//button[@type='submit' and contains(text(),'Giriş Yap')]")

    POPUP_CLOSE = (By.XPATH, (
        "//button[contains(@class,'modal-close')]"
        " | //button[contains(@class,'close-button')]"
        " | //button[@aria-label='Kapat']"
        " | //button[@aria-label='Close']"
        " | //*[contains(@class,'popup')]//button[contains(@class,'close')]"
    ))

    def go_to(self):
        self.driver.get(self.URL)

    def dismiss_popup_if_present(self, timeout: int = 5):
        try:
            short_wait = WebDriverWait(self.driver, timeout)
            btn = short_wait.until(EC.element_to_be_clickable(self.POPUP_CLOSE))
            self.driver.execute_script("arguments[0].click();", btn)  # JS click
        except Exception:
            pass

    def enter_email(self, email: str):
        self.type_text(self.EMAIL_INPUT, email)

    def click_continue(self):
        self.click(self.CONTINUE_BUTTON)

    def enter_password(self, password: str):
        self.type_text(self.PASSWORD_INPUT, password)

    def click_login(self):
        self.click(self.LOGIN_BUTTON)
