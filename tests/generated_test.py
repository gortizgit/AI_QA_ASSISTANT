import json
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    yield driver
    driver.quit()

def test_login_with_valid_credentials(driver):
    """Requirement: The user should be able to log in with valid credentials"""
    url = "https://the-internet.herokuapp.com/login"

    try:
        with open("config/credentials.json", "r", encoding="utf-8") as f:
            creds = json.load(f)
            username = creds.get("username", "tomsmith")
            password = creds.get("password", "SuperSecretPassword!")
    except Exception:
        username = "tomsmith"
        password = "SuperSecretPassword!"

    driver.get(url)
    driver.find_element(By.ID, "username").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    wait = WebDriverWait(driver, 10)
    flash_el = wait.until(EC.presence_of_element_located((By.ID, "flash")))
    flash_text = flash_el.text
    assert "You logged into a secure area!" in flash_text
