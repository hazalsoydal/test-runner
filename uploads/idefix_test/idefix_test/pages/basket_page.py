from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage
import time


class BasketPage(BasePage):
    INCREASE_BTN = (By.CSS_SELECTOR, "input[type='text'] + button")
    CHECKOUT_BTN = (By.XPATH, "//button[contains(text(),'Alışverişi Tamamla')]")

    def go_to_basket(self):
        time.sleep(3)
        self.driver.get("https://www.idefix.com/sepetim")
        #sepetin butonuna tıklayarak denesin önce

    def increase_quantity(self):
        time.sleep(2)
        button = self.wait.until(EC.presence_of_element_located(self.INCREASE_BTN))
        button.click()
        time.sleep(2)

    def checkout(self):
        time.sleep(2)
        button = self.wait.until(EC.presence_of_element_located(self.CHECKOUT_BTN))
        button.click()