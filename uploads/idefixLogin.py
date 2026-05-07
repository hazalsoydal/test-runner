from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import os


EMAIL    = os.environ.get("IDEFIX_EMAIL",    "egekaraatass@gmail.com")
PASSWORD = os.environ.get("IDEFIX_PASSWORD", "Gs123456!")
WAIT     = 3


driver = webdriver.Chrome()
driver.maximize_window()
wait = WebDriverWait(driver, WAIT)


driver.get("https://www.idefix.com")
time.sleep(4)

try:
    popup_btn = WebDriverWait(driver, WAIT).until(
        EC.element_to_be_clickable((By.XPATH, "//*[contains(text(),'Hayır')]"))
    )
    popup_btn.click()
    print("Pop-up kapatıldı.")
except:
    print("Pop-up çıkmadı.")

time.sleep(2)

driver.get("https://www.idefix.com/giris")
time.sleep(5)


email_box = wait.until(
    EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='text'], input[type='email']"))
)
email_box.click()
time.sleep(1)
email_box.clear()
email_box.send_keys(EMAIL)
time.sleep(2)

continue_button = wait.until(
    EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Devam')]"))
)
continue_button.click()
time.sleep(5)

password_box = wait.until(
    EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='password']"))
)
password_box.click()
time.sleep(1)
password_box.clear()
password_box.send_keys(PASSWORD)
time.sleep(2)
password_box.send_keys(Keys.ENTER)
time.sleep(6)

current_url = driver.current_url
print("Şu anki URL:", current_url)
 
if "giris" not in current_url.lower():
    print("Hesaba giriş yapıldı.")
else:
    print("Hesaba giriş yapılamadı.")
 
time.sleep(3)
 

driver.quit()
 
