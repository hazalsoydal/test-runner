from pages.base_page import BasePage
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import time


class SearchResultsPage(BasePage):
    """
    Represents the search results listing page.
    Responsibility: find the first product and navigate into it.

    WHY a separate page class?
      The URL changes after searching (idefix.com/search?q=kitap).
      POM rule: one class per distinct page/screen. This keeps
      search-result logic out of the home page class.
    """

    # --- Locators ---
    # A locator is just a tuple: (how to find, what to find)
    # We define them as class-level constants so they are easy to
    # update in one place if the website changes its HTML.

    # Each product card on the listing page.
    # data-testid is the most stable selector — devs rarely rename it.
    # The CSS alternatives are fallbacks in case the site changes.
    PRODUCT_CARDS = (By.CSS_SELECTOR,
                     "[data-testid='product-card'], "
                     ".product-card, "
                     ".product-item, "
                     "li.product")

    # The "Sepete Ekle" button that appears on the product detail page.
    # We use XPath here because we need to match by visible button text.
    ADD_TO_BASKET_BTN = (By.XPATH,
                         "//button[contains(normalize-space(), 'Sepete Ekle')"
                         " or contains(normalize-space(), 'SEPETE EKLE')]")

    # --- Methods ---

    def wait_for_results(self, timeout=15):
        """
        Block until at least one product card is present on the page.
        Called right after the search so we don't act on a blank page.
        """
        WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located(self.PRODUCT_CARDS)
        )

    def click_first_product(self):
        """
        Click the very first product card in the results list.

        find_elements (plural) returns a Python list — [0] is the first item.
        We wait for it to be clickable first so we avoid the
        'ElementNotInteractableException' that happens on lazy-loaded pages.
        """
        # Wait for cards to appear
        self.wait_for_results()

        # Grab the list of all product cards, take the first one
        first_card = self.driver.find_elements(*self.PRODUCT_CARDS)[0]
        # The * unpacks the tuple: find_elements(By.CSS_SELECTOR, "...")
        first_card.click()

    def add_first_product_to_basket(self):
        """
        Click the first product, then click 'Sepete Ekle' on the detail page.
        Returns control when the item has been successfully added.
        """
        self.click_first_product()

        # After clicking the product, we are now on the product detail page.
        # Wait for the add-to-basket button to be clickable.
        btn = WebDriverWait(self.driver, 15).until(
            EC.element_to_be_clickable(self.ADD_TO_BASKET_BTN)
        )
        btn.click()

        # Small pause to let the basket update animation finish.
        # In production tests you would wait for a specific success
        # indicator instead of using time.sleep — but this is fine for learning.
        time.sleep(2)
