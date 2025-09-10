from typing import Optional

TEMPLATE = """import json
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
    \"\"\"Requirement: The user should be able to log in with valid credentials\"\"\"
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
"""

def _template_for(description: str) -> str:
    return TEMPLATE.replace(
        '"""Requirement: The user should be able to log in with valid credentials"""',
        f'"""Requirement: {description}"""'
    )

def generate_test_case(description: str,
                       model_name: Optional[str] = None,
                       prefer_template: bool = False) -> str:
    if prefer_template:
        return _template_for(description)

    try:
        from transformers import pipeline
        if model_name is None:
            model_name = "EleutherAI/gpt-neo-1.3B"

        generator = pipeline("text-generation", model=model_name)
        prompt = (
            "Generate only valid Python code for a pytest test using Selenium.\n"
            "Do not include explanations or comments.\n"
            "Use Chrome WebDriver.\n"
            f"Requirement: {description}\n"
            "Output only Python code. Start with import statements."
        )
        result = generator(prompt, max_new_tokens=256, do_sample=True, temperature=0.6)
        raw_code = result[0].get("generated_text", "")

        idx = raw_code.find("import")
        if idx == -1:
            return _template_for(description)

        return raw_code[idx:].strip()
    except Exception:
        return _template_for(description)
