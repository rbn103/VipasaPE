"""
conftest.py  –  Fixtures compartidos para el suite de tests de Vipasa.pe
"""

import pytest
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait

# ── Configuración global ────────────────────────────────────────────────────
BASE_URL          = "https://vipasa.pe"
LOGIN_URL         = f"{BASE_URL}/inicio-sesion"
CART_URL          = f"{BASE_URL}/carrito?action=show"
CHECKOUT_URL      = f"{BASE_URL}/pedido"

VALID_EMAIL       = "bellatinnadal2022@gmail.com"
VALID_PASSWORD    = "Vipasa"

# Categoría y producto usados en los tests 2-4
# Adaptados a contenido real encontrado en el sitio
TEST_CATEGORY_NAME = "Laptops"
TEST_CATEGORY_URL  = f"{BASE_URL}/116-laptops"
TEST_PRODUCT_QUERY = "laptop HP"
TEST_PRODUCT_URL   = (
    f"{BASE_URL}/laptops/9932-laptop-hp-250-g10-ci7-1355u-16gb8x2-ddr4"
    f"-512gb-ssd-156-fhd-freedos-9s8u5la-abm.html"
)
TEST_PRODUCT_NAME  = "LAPTOP HP 250 G10"

DEFAULT_TIMEOUT = 15   # segundos
CAPTCHA_WAIT_TIME = 20  # Tiempo para resolver captcha manualmente


@pytest.fixture(scope="session")
def driver():
    """
    Fixture de sesión: crea y destruye el WebDriver una sola vez
    para toda la ejecución del suite.
    """
    options = Options()
    # Descomenta la siguiente línea para ejecución sin interfaz gráfica (CI/CD):
    # options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1400,900")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)

    # Si usas webdriver-manager:
    # from webdriver_manager.chrome import ChromeDriverManager
    # svc = Service(ChromeDriverManager().install())
    # drv = webdriver.Chrome(service=svc, options=options)

    drv = webdriver.Chrome(options=options)
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


@pytest.fixture(scope="session")
def wait(driver):
    """WebDriverWait reutilizable para toda la sesión."""
    return WebDriverWait(driver, DEFAULT_TIMEOUT)


@pytest.fixture(scope="session")
def logged_in_driver(driver, wait):
    """
    Fixture de sesión: realiza el login una sola vez y comparte el driver
    autenticado con todos los tests que lo requieran.
    """
    from pages.login_page import LoginPage
    page = LoginPage(driver, wait)
    page.open()
    
    # Llenar credenciales 
    page.enter_email(VALID_EMAIL)
    page.enter_password(VALID_PASSWORD)
    
    time.sleep(CAPTCHA_WAIT_TIME)

    # Scroll al botón para asegurar que esté en el viewport antes de hacer clic
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.by import By
    submit_btn = wait.until(EC.element_to_be_clickable(page.SUBMIT_BUTTON))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
    time.sleep(0.5)

    page.submit()

    # Pausa breve post-clic para que el sitio inicie la redirección
    time.sleep(2)
    page.wait_for_login_complete()
    
    return driver