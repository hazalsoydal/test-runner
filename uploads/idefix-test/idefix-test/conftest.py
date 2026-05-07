import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from pages.idefix_home_page import IdefixHomePage

# ---------------------------------------------------------------------------
# conftest.py — pytest fixtures shared across ALL test files in the project
#
# HOW FIXTURES WORK (quick recap):
#   - A fixture is a function marked with @pytest.fixture.
#   - pytest automatically calls it and injects the result into your test
#     function as a parameter — you never call fixtures manually.
#   - 'yield' splits setup (before yield) from teardown (after yield).
#   - driver.quit() in the finally block runs even if the test fails.
# ---------------------------------------------------------------------------


@pytest.fixture
def driver():
    """
    Creates a Chrome browser and closes it after the test.
    Use this fixture when you want the raw driver (e.g. to create
    multiple page objects in one test).
    """
    # webdriver_manager downloads the correct ChromeDriver automatically
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.maximize_window()
    yield driver           # hand the driver to the test
    driver.quit()          # runs after the test finishes (pass or fail)


@pytest.fixture
def home_page(driver):
    """
    Creates an IdefixHomePage object using the shared driver fixture.
    Use this when your test starts on the İdefix homepage.

    Because it depends on 'driver', pytest will automatically call the
    driver fixture first and inject its result here.
    """
    return IdefixHomePage(driver)


# ------- Original single-fixture version (kept here for reference) -------
# @pytest.fixture
# def home_page():
#     driver = webdriver.Chrome()
#     driver.maximize_window()
#     page = IdefixHomePage(driver)
#     yield page
#     driver.quit()
#
# The new version splits this into two fixtures (driver + home_page).
# Advantage: test_basket_flow.py can inject BOTH fixtures and access
# the driver directly to create SearchResultsPage and BasketPage
# in the same browser session.
