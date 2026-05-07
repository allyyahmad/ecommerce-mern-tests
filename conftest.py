import os
import time
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.getenv("BASE_URL", "http://frontend_jenkins:5175")
ADMIN_URL = os.getenv("ADMIN_URL", "http://admin_jenkins:5176")
API_URL = os.getenv("API_URL", "http://backend_jenkins:4000")


@pytest.fixture(scope="function")
def driver():
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1920,1080")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    drv = webdriver.Chrome(options=opts)
    drv.implicitly_wait(8)
    yield drv
    drv.quit()


@pytest.fixture
def wait(driver):
    return WebDriverWait(driver, 15)


@pytest.fixture
def urls():
    return {"base": BASE_URL, "admin": ADMIN_URL, "api": API_URL}


def random_email():
    return f"qa_{int(time.time()*1000)}@test.local"
