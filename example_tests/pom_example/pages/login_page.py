"""
pages/login_page.py — Page Object for the Login screen.
In real Selenium: self.driver.find_element(...)
Here: uses a mock driver passed in from the test fixture.
"""

class LoginPage:
    URL = "https://myapp.com/login"

    # Locators
    USERNAME_INPUT = ("id", "username")
    PASSWORD_INPUT = ("id", "password")
    SUBMIT_BUTTON  = ("id", "submit")
    ERROR_MESSAGE  = ("class name", "error-msg")

    def __init__(self, driver):
        self.driver = driver

    def open(self):
        self.driver.get(self.URL)
        return self

    def enter_username(self, value: str):
        self.driver.find_element(*self.USERNAME_INPUT).send_keys(value)
        return self

    def enter_password(self, value: str):
        self.driver.find_element(*self.PASSWORD_INPUT).send_keys(value)
        return self

    def submit(self):
        self.driver.find_element(*self.SUBMIT_BUTTON).click()
        return self

    def get_error_message(self) -> str:
        el = self.driver.find_element(*self.ERROR_MESSAGE)
        return el.text
