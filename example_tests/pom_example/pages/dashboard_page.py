"""
pages/dashboard_page.py — Page Object for the Dashboard.
"""

class DashboardPage:
    URL = "https://myapp.com/dashboard"

    WELCOME_HEADER = ("id", "welcome-header")
    LOGOUT_BUTTON  = ("id", "logout")

    def __init__(self, driver):
        self.driver = driver

    def is_loaded(self) -> bool:
        return "dashboard" in self.driver.current_url

    def get_welcome_text(self) -> str:
        el = self.driver.find_element(*self.WELCOME_HEADER)
        return el.text

    def logout(self):
        self.driver.find_element(*self.LOGOUT_BUTTON).click()
