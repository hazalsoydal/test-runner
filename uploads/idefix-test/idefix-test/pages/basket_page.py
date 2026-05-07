from pages.base_page import BasePage
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import time


class BasketPage(BasePage):
    """
    Represents the shopping basket / cart page (sepetim).
    Responsibility: increase item quantity and proceed to checkout.

    HOW TO NAVIGATE HERE:
      After adding to basket, click the basket icon in the header
      or go directly to idefix.com/sepetim.
      We use the direct URL approach here — it is more reliable
      than hunting for the basket icon, which varies by viewport.
    """

    BASKET_URL = "https://www.idefix.com/sepetim"

    # --- Locators ---

    # The + (increase quantity) button next to each basket item.
    # Websites use different patterns for this — we try the most common ones.
    PLUS_BTN = (By.XPATH,
                "//button[normalize-space()='+'"
                " or contains(@class,'plus')"
                " or contains(@aria-label,'artır')"
                " or contains(@aria-label,'Artır')"
                " or contains(@data-testid,'increase')]")

    # "Alışverişi Tamamla" — the big checkout button.
    # It may be a <button> or an <a> tag depending on the site version.
    CHECKOUT_BTN = (By.XPATH,
                    "//*[self::button or self::a]"
                    "[contains(normalize-space(), 'Alışverişi Tamamla')]")

    # A product row in the basket — used to confirm the basket is not empty.
    BASKET_ITEM = (By.CSS_SELECTOR,
                   "[data-testid='basket-item'], "
                   ".basket-item, "
                   ".cart-item, "
                   ".sepet-urun")

    # --- Methods ---

    def open(self):
        """
        Navigate directly to the basket URL and wait for items to load.
        Direct navigation is more robust than clicking the header icon.
        """
        self.driver.get(self.BASKET_URL)
        # Wait until at least one product row is visible
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located(self.BASKET_ITEM)
        )

    def go_to_basket_via_header(self):
        """
        Alternative: click the basket icon in the site header.
        Use this if you want to test the header link specifically.
        """
        BASKET_ICON = (By.XPATH,
                       "//a[contains(@href,'sepet') or contains(@href,'cart')]"
                       "[not(contains(@href,'sepetim'))]"
                       " | "
                       "//a[contains(@href,'sepetim')]")
        try:
            icon = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable(BASKET_ICON)
            )
            icon.click()
        except TimeoutException:
            # Fall back to direct URL if the icon isn't found
            self.open()

    def click_plus(self):
        """
        Click the + button to increase the quantity of the first item by one.

        WHY element_to_be_clickable?
          The basket page often re-renders after adding an item.
          element_to_be_clickable waits until the button is both
          VISIBLE and ENABLED — avoiding StaleElementReferenceException.
        """
        plus = WebDriverWait(self.driver, 15).until(
            EC.element_to_be_clickable(self.PLUS_BTN)
        )
        plus.click()
        time.sleep(2)  # Wait for the quantity counter to update

    def click_checkout(self):
        """
        Click 'Alışverişi Tamamla' to proceed to checkout.
        This will likely redirect to a login/payment page.
        """
        checkout = WebDriverWait(self.driver, 15).until(
            EC.element_to_be_clickable(self.CHECKOUT_BTN)
        )
        checkout.click()
        time.sleep(3)  # Let the page transition complete
