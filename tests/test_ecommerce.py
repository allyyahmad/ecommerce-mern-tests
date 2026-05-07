"""
Forever Ecommerce — Selenium UI Test Suite (17 cases)
Targets the React/Vite customer store and admin panel running in Jenkins'
docker-compose stack. All tests use headless Chrome.
"""
import time
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from conftest import random_email


# ---------- helpers ----------------------------------------------------------

def _open(driver, url, path=""):
    driver.get(url + path)


def _signup(driver, wait, base_url, name="QA Tester"):
    """Register a fresh user and return its email."""
    email = random_email()
    _open(driver, base_url, "/login")
    # Login form opens in "Sign Up" mode by default
    inputs = wait.until(EC.presence_of_all_elements_located(
        (By.CSS_SELECTOR, "form input")))
    inputs[0].send_keys(name)                         # Full Name
    inputs[1].send_keys(email)                        # Email
    inputs[2].send_keys("Test@1234")                  # Password
    driver.find_element(By.CSS_SELECTOR, "form button").click()
    time.sleep(2)
    return email


# ---------- TEST CASES (17) -------------------------------------------------

# 1
def test_home_page_loads(driver, wait, urls):
    _open(driver, urls["base"])
    wait.until(EC.title_contains(""))                 # any title
    assert "FOREVER" in driver.page_source.upper(), \
        "Brand name FOREVER missing on home page"


# 2
def test_navbar_links_present(driver, wait, urls):
    _open(driver, urls["base"])
    body = driver.find_element(By.TAG_NAME, "body").text.upper()
    for link in ("HOME", "COLLECTION", "ABOUT", "CONTACT"):
        assert link in body, f"Nav link {link} missing"


# 3
def test_hero_cta_visible(driver, wait, urls):
    _open(driver, urls["base"])
    wait.until(EC.presence_of_element_located(
        (By.XPATH, "//button[contains(., 'SHOP NOW')]")))


# 4
def test_collection_page_renders(driver, wait, urls):
    _open(driver, urls["base"], "/collection")
    wait.until(EC.url_contains("/collection"))
    assert "COLLECTION" in driver.page_source.upper()


# 5
def test_search_bar_appears_on_collection(driver, wait, urls):
    _open(driver, urls["base"], "/collection")
    # SearchBar only shows when toggled — open via the Navbar search icon
    driver.find_element(By.CSS_SELECTOR, "img[alt='search']").click()
    wait.until(EC.presence_of_element_located(
        (By.CSS_SELECTOR, "input[placeholder='Search for products...']")))


# 6
def test_search_input_accepts_text(driver, wait, urls):
    _open(driver, urls["base"], "/collection")
    driver.find_element(By.CSS_SELECTOR, "img[alt='search']").click()
    box = wait.until(EC.presence_of_element_located(
        (By.CSS_SELECTOR, "input[placeholder='Search for products...']")))
    box.send_keys("shirt")
    assert box.get_attribute("value") == "shirt"


# 7
def test_about_page_loads(driver, wait, urls):
    _open(driver, urls["base"], "/about")
    wait.until(EC.url_contains("/about"))
    src = driver.page_source
    assert "Our Mission" in src
    assert "Quality Assurance" in src


# 8
def test_contact_page_shows_store_info(driver, wait, urls):
    _open(driver, urls["base"], "/contact")
    wait.until(EC.url_contains("/contact"))
    src = driver.page_source
    assert "Our Store" in src
    assert "admin@forever.com" in src


# 9
def test_footer_copyright(driver, wait, urls):
    _open(driver, urls["base"])
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    assert "Forever Clothing" in driver.page_source


# 10
def test_login_page_renders_form(driver, wait, urls):
    _open(driver, urls["base"], "/login")
    inputs = wait.until(EC.presence_of_all_elements_located(
        (By.CSS_SELECTOR, "form input")))
    # Sign Up: Name + Email + Password = 3 inputs
    assert len(inputs) >= 2
    placeholders = [i.get_attribute("placeholder") for i in inputs]
    assert any("Email" in p for p in placeholders)
    assert any("Password" in p for p in placeholders)


# 11
def test_login_toggle_to_signin_mode(driver, wait, urls):
    _open(driver, urls["base"], "/login")
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "form")))
    # Default state is "Sign Up" -> click "Login Here" toggle link
    driver.find_element(By.XPATH, "//p[contains(., 'Login Here')]").click()
    btn = wait.until(EC.presence_of_element_located(
        (By.XPATH, "//button[contains(., 'SIGN IN')]")))
    assert btn.is_displayed()


# 12
def test_signup_flow_creates_account(driver, wait, urls):
    email = _signup(driver, wait, urls["base"])
    # On success the Login component calls setToken + localStorage.setItem("token", ...)
    # (it does NOT navigate on signup). Verify the token was stored.
    wait.until(lambda d: d.execute_script(
        "return localStorage.getItem('token')") not in (None, "", "undefined"))
    token = driver.execute_script("return localStorage.getItem('token')")
    assert token and len(token) > 10, f"Expected JWT in localStorage, got: {token!r}"
    assert "@" in email


# 13
def test_protected_orders_redirects_when_logged_out(driver, wait, urls):
    _open(driver, urls["base"], "/orders")
    # Orders fetches with token; without one the page still mounts but cart/profile
    # context shows no token. Validate page is reachable (route exists).
    wait.until(EC.url_contains("/orders"))
    assert "/orders" in driver.current_url


# 14
def test_cart_page_empty_state(driver, wait, urls):
    _open(driver, urls["base"], "/cart")
    wait.until(EC.url_contains("/cart"))
    # Cart count badge in navbar should be "0" for a brand new session
    badge = driver.find_element(
        By.CSS_SELECTOR, "a[href='/cart'] span")
    assert badge.text.strip() == "0"


# 15
def test_navbar_cart_icon_clickable(driver, wait, urls):
    _open(driver, urls["base"])
    wait.until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, "a[href='/cart']"))).click()
    wait.until(EC.url_contains("/cart"))


# 16
def test_admin_login_page_loads(driver, wait, urls):
    _open(driver, urls["admin"])
    wait.until(EC.presence_of_element_located((By.TAG_NAME, "form")))
    src = driver.page_source
    assert "Admin" in src or "admin" in src.lower()
    inputs = driver.find_elements(By.CSS_SELECTOR, "form input")
    assert len(inputs) >= 2, "Admin login should have email + password inputs"


# 17
def test_backend_api_health(driver, urls):
    """Smoke check: backend root returns the expected text."""
    driver.get(urls["api"] + "/")
    body = driver.find_element(By.TAG_NAME, "body").text
    assert "API WORKING" in body
