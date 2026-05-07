"""
test_basket_flow.py
-------------------
End-to-end test for the full İdefix shopping flow:
  1. Open idefix.com
  2. Search for "kitap"
  3. Click the first result and add it to the basket
  4. Go to the basket page
  5. Click + to increase quantity by 1
  6. Click "Alışverişi Tamamla"

HOW THIS FITS POM:
  - This file contains ONLY test logic (assertions + calling page methods).
  - It does NOT contain any find_element() or CSS/XPath selectors.
  - All selectors live in the page classes under pages/.
  - The browser setup lives in conftest.py.

  This separation means: if İdefix changes their HTML, you only
  update the page class — not every test file that uses that page.
"""

import pytest
from pages.idefix_home_page import IdefixHomePage
from pages.search_results_page import SearchResultsPage
from pages.basket_page import BasketPage


# ---------------------------------------------------------------------------
# Fixture — we reuse the home_page fixture from conftest.py but we also
# need to create page objects for the other pages using the SAME driver.
# ---------------------------------------------------------------------------

@pytest.fixture
def driver(home_page):
    """
    Expose the raw driver from the home_page fixture so we can create
    additional page objects (SearchResultsPage, BasketPage) that share
    the same browser session.

    WHY share the driver?
      All three pages are steps in one browser session. The user logs
      into the same browser — the basket persists across page loads.
      If we created a new driver for each page, the basket would be empty.
    """
    return home_page.driver


# ---------------------------------------------------------------------------
# The Test
# ---------------------------------------------------------------------------

def test_full_basket_flow(home_page, driver):
    """
    Main end-to-end test.

    STEP BY STEP:
      home_page       → comes from conftest.py (Chrome is already open)
      search_results  → same driver, different page class
      basket          → same driver, different page class

    ASSERTION STRATEGY (learning note):
      For a real internship test suite you would assert at each step:
        - assert "kitap" in driver.current_url
        - assert basket_count == 2
        - assert "odeme" in driver.current_url (after checkout)
      Here we keep it simple so you can focus on the flow itself.
      We assert that the URL changed to confirm each navigation worked.
    """

    # --- Step 1 & 2: Open the site and search ---
    print("\n[1] Opening idefix.com and searching for 'kitap'...")
    home_page.open()            # navigates to idefix.com + closes popups
    home_page.search("kitap")   # types 'kitap' and hits Enter
    print("    ✓ Search submitted")

    # Assert the URL now contains the search query
    assert "kitap" in driver.current_url.lower(), \
        f"Expected 'kitap' in URL but got: {driver.current_url}"

    # --- Step 3: Click first result and add to basket ---
    # We are now on the search results page, so we create that page object.
    # Note: we pass the SAME driver — same browser session.
    print("\n[2] Clicking the first product and adding to basket...")
    results_page = SearchResultsPage(driver)
    results_page.add_first_product_to_basket()
    print("    ✓ Item added to basket")

    # --- Step 4: Go to the basket ---
    print("\n[3] Navigating to basket...")
    basket = BasketPage(driver)
    basket.open()   # goes directly to idefix.com/sepetim
    print("    ✓ Basket page loaded")

    assert "sepetim" in driver.current_url.lower(), \
        f"Expected 'sepetim' in URL but got: {driver.current_url}"

    # --- Step 5: Click the + button ---
    print("\n[4] Clicking the + button to increase quantity...")
    basket.click_plus()
    print("    ✓ Quantity increased")

    # --- Step 6: Click "Alışverişi Tamamla" ---
    print("\n[5] Clicking 'Alışverişi Tamamla'...")
    basket.click_checkout()
    print("    ✓ Checkout clicked")

    # After checkout, İdefix redirects to login or payment page.
    # We just confirm we are no longer on the basket page.
    assert "sepetim" not in driver.current_url.lower() or \
           "odeme" in driver.current_url.lower() or \
           "giris" in driver.current_url.lower(), \
        f"Expected to leave basket after checkout, URL: {driver.current_url}"

    print("\n🎉 Full basket flow test PASSED!")
