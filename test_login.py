from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

URL = "https://www.saucedemo.com"


def new_driver():
    """Start a fresh Chrome so every test begins clean (no old login)."""
    options = webdriver.ChromeOptions()
    options.page_load_strategy = "eager"
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-notifications")
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
    })
    d = webdriver.Chrome(options=options)
    d.set_page_load_timeout(60)
    return d


def login(driver, username, password):
    wait = WebDriverWait(driver, 15)
    driver.get(URL)
    wait.until(EC.presence_of_element_located((By.ID, "user-name")))
    driver.find_element(By.ID, "user-name").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "login-button").click()
    return wait


# TC001: Valid login
driver = new_driver()
try:
    wait = login(driver, "standard_user", "secret_sauce")
    wait.until(EC.url_contains("inventory"))
    assert "inventory" in driver.current_url, "Login failed"
    print("PASS: TC001 valid login works")
finally:
    driver.quit()

# TC002: Wrong password (new browser = clean start)
driver = new_driver()
try:
    wait = login(driver, "standard_user", "wrong123")
    try:
        error_text = wait.until(
            lambda d: d.find_element(By.CSS_SELECTOR, ".error-message-container").text.strip() or False
        )
        print("Error text on page:", error_text)
        assert "do not match" in error_text, "Wrong error message"
        print("PASS: TC002 wrong password shows error")
    except Exception:
        driver.save_screenshot("tc002_debug.png")
        print("FAIL: TC002 error message did not appear")
        print("Page address was:", driver.current_url)
        print("Screenshot saved as tc002_debug.png")
finally:
    driver.quit()
