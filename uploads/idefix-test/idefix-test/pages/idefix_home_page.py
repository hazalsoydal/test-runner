from pages.base_page import BasePage
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import time


class IdefixHomePage(BasePage):
    URL = "https://www.idefix.com"

    # --- Locators (addresses of elements on the page) ---
    SEARCH_BOX  = (By.CSS_SELECTOR, "input[type='search']")
    NOTIF_DENY  = (By.XPATH, "//button[contains(normalize-space(),'Hayır')]")
    COOKIE_BTN  = (By.XPATH, "//button[contains(normalize-space(),'Kabul') or contains(normalize-space(),'Onayla')]")
    MODAL_CLOSE = (By.XPATH, "(//*[@role='dialog' or contains(@class,'modal') or contains(@class,'overlay')]//button)[1]")

    # --- Public methods ---

    def open(self):
        self.driver.get(self.URL)
        self.close_popups()

    def close_popups(self):
        # Wait until each popup is VISIBLE, then do a standard click
        self._click_when_visible(self.MODAL_CLOSE)  # app download modal
        self._click_when_visible(self.NOTIF_DENY)   # "Hayır" notification button
        self._click_when_visible(self.COOKIE_BTN)   # cookie banner

    def wait_search_box(self):
        # Wait until the search box is visible AND clickable
        return WebDriverWait(self.driver, 1).until(
            EC.element_to_be_clickable(self.SEARCH_BOX)
        )

    def search(self, text):
        self.close_popups()
        box = self.wait_search_box()  # wait for search box to be ready
        box.click()                   # standard click to focus
        box.clear()
        box.send_keys(text)
        time.sleep(3)                 # wait so you can see what was typed
        box.send_keys(Keys.RETURN)

    # --- Private helper ---

    def _click_when_visible(self, locator, timeout=5):
        """Wait until element is visible on screen, then click it normally.
        If it never appears within timeout seconds, skip it."""
        try:
            # visibility_of_element_located = element must be visible to the user
            btn = WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            btn.click()  # standard Selenium click — no JS tricks
        except TimeoutException:
            pass  # popup didn't appear, that's fine
