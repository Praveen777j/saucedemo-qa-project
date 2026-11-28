import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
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


def login_standard(driver):
    wait = WebDriverWait(driver, 15)
    driver.get(URL)
    wait.until(EC.presence_of_element_located((By.ID, "user-name")))
    driver.find_element(By.ID, "user-name").send_keys("standard_user")
    driver.find_element(By.ID, "password").send_keys("secret_sauce")
    driver.find_element(By.ID, "login-button").click()
    wait.until(EC.url_contains("inventory"))
    return wait


CHECKOUT_BTN = "#checkout, [data-test='checkout']"
FIRST = "#first-name, [data-test='firstName'], input[placeholder='First Name']"
LAST = "#last-name, [data-test='lastName'], input[placeholder='Last Name']"
POSTAL = "#postal-code, [data-test='postalCode'], input[placeholder='Zip/Postal Code']"
CONTINUE = "#continue, [data-test='continue']"
FINISH = "#finish, [data-test='finish']"

STEP = {"now": "start"}


def step(name):
    STEP["now"] = name


def css(driver, selector):
    return driver.find_element(By.CSS_SELECTOR, selector)


def go_to_checkout_form(driver, wait):
    step("add backpack to cart")
    wait.until(EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))).click()
    step("open cart")
    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()
    step("wait for cart page and item")
    wait.until(EC.url_contains("cart"))
    wait.until(EC.presence_of_element_located((By.CLASS_NAME, "cart_item")))
    time.sleep(1)  # let the page finish loading before clicking
    step("click Checkout")
    for attempt in range(3):  # try up to 3 times if the click is ignored
        btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, CHECKOUT_BTN)))
        driver.execute_script("arguments[0].click();", btn)
        try:
            WebDriverWait(driver, 5).until(EC.url_contains("checkout-step-one"))
            break
        except Exception:
            pass
    step("wait for checkout form")
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, FIRST)))


def run(name, test):
    driver = new_driver()
    step("start")
    try:
        test(driver)
        print(f"PASS: {name}")
    except Exception as e:
        driver.save_screenshot(name.split()[0] + "_debug.png")
        print(f"FAIL: {name} -> {type(e).__name__} at step: {STEP['now']}")
        print("      page address:", driver.current_url)
    finally:
        driver.quit()


def tc014(driver):  # sort price low to high
    wait = login_standard(driver)
    Select(driver.find_element(By.CLASS_NAME, "product_sort_container")).select_by_value("lohi")
    time.sleep(1)
    prices = [float(p.text.replace("$", "")) for p in driver.find_elements(By.CLASS_NAME, "inventory_item_price")]
    assert prices == sorted(prices), f"prices not low to high: {prices}"


def tc017(driver):  # add one item to cart
    wait = login_standard(driver)
    wait.until(EC.element_to_be_clickable((By.ID, "add-to-cart-sauce-labs-backpack"))).click()
    wait.until(EC.presence_of_element_located((By.ID, "remove-sauce-labs-backpack")))
    badge = driver.find_element(By.CLASS_NAME, "shopping_cart_badge").text
    assert badge == "1", f"cart badge shows {badge}, expected 1"


def tc023(driver):  # complete a valid order
    wait = login_standard(driver)
    go_to_checkout_form(driver, wait)
    step("fill checkout form")
    css(driver, FIRST).send_keys("Praveen")
    css(driver, LAST).send_keys("M E")
    css(driver, POSTAL).send_keys("560001")
    step("click Continue")
    for attempt in range(3):  # try up to 3 times if the click is ignored
        btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, CONTINUE)))
        driver.execute_script("arguments[0].click();", btn)
        try:
            WebDriverWait(driver, 5).until(EC.url_contains("checkout-step-two"))
            break
        except Exception:
            pass
    step("click Finish")
    finish = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, FINISH)))
    driver.execute_script("arguments[0].click();", finish)
    step("read thank-you message")
    done = wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "complete-header"))).text
    assert "Thank you for your order" in done, f"unexpected message: {done}"


def tc024(driver):  # first name empty
    wait = login_standard(driver)
    go_to_checkout_form(driver, wait)
    step("fill checkout form (first name empty)")
    css(driver, LAST).send_keys("M E")
    css(driver, POSTAL).send_keys("560001")
    step("click Continue")
    css(driver, CONTINUE).click()
    step("read error message")
    msg = wait.until(
        lambda d: d.find_element(By.CSS_SELECTOR, ".error-message-container").text.strip() or False
    )
    assert "First Name is required" in msg, f"unexpected message: {msg}"


run("TC014 sort price low to high", tc014)
run("TC017 add one item to cart", tc017)
run("TC023 complete a valid order", tc023)
run("TC024 first name empty shows error", tc024)
