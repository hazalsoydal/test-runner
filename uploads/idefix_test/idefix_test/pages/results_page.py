from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage
import time


class ResultsPage(BasePage):
    FIRST_ADD_BUTTON = (By.CSS_SELECTOR, "button.bg-secondary-500")
    SUCCESS_POPUP    = (By.XPATH, "//*[contains(text(),'sepete eklendi')]")

    def add_first_item_to_basket(self):
        time.sleep(2)
        button = self.wait.until(EC.presence_of_element_located(self.FIRST_ADD_BUTTON))
        self.driver.execute_script("arguments[0].click();", button)
        #assert ile kontrol edilecek
        try:
            self.wait.until(EC.presence_of_element_located(self.SUCCESS_POPUP))
        except:
            pass  # Popup gelmese de devam et
        time.sleep(2)