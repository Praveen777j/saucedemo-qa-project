import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

URL = "https://www.saucedemo.com"


def new_driver():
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
    if username:
        driver.find_element(By.ID, "user-name").send_keys(username)
    if password:
        driver.find_element(By.ID, "password").send_keys(password)
    driver.find_element(By.ID, "login-button").click()
    return wait


def error_text(driver, wait):
    return wait.until(
        lambda d: d.find_element(By.CSS_SELECTOR, ".error-message-container").text.strip() or False
    )


def run(name, test):
    """Run one test in a fresh browser and print PASS or FAIL."""
    driver = new_driver()
    try:
        test(driver)
        print(f"PASS: {name}")
    except Exception as e:
        driver.save_screenshot(name.split()[0] + "_debug.png")
        print(f"FAIL: {name} -> {type(e).__name__}: {str(e)[:150]}")
    finally:
        driver.quit()


def tc004(driver):  # empty username
    wait = login(driver, "", "secret_sauce")
    assert "Username is required" in error_text(driver, wait)


def tc007(driver):  # locked out user
    wait = login(driver, "locked_out_user", "secret_sauce")
    assert "locked out" in error_text(driver, wait)


def tc009(driver):  # logout works
    wait = login(driver, "standard_user", "secret_sauce")
    wait.until(EC.url_contains("inventory"))
    # open the side menu and wait until the Logout link is really visible
    wait.until(EC.element_to_be_clickable((By.ID, "react-burger-menu-btn"))).click()
    logout = wait.until(EC.visibility_of_element_located((By.ID, "logout_sidebar_link")))
    time.sleep(1)  # the menu slides in; give it a moment
    driver.execute_script("arguments[0].click();", logout)
    wait.until(lambda d: "inventory" not in d.current_url)
    assert driver.find_elements(By.ID, "login-button"), "login page not shown after logout"


def tc011(driver):  # products page shows 6 items
    wait = login(driver, "standard_user", "secret_sauce")
    wait.until(EC.url_contains("inventory"))
    items = driver.find_elements(By.CLASS_NAME, "inventory_item")
    assert len(items) == 6, f"expected 6 products, found {len(items)}"


run("TC004 empty username shows error", tc004)
run("TC007 locked out user is blocked", tc007)
run("TC009 logout works", tc009)
run("TC011 products page shows 6 items", tc011)
