"""
pages/login_page.py  –  Page Object para la página de inicio de sesión
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class LoginPage:
    # ── Selectores (reales, extraídos del DOM de vipasa.pe) ─────────────────
    # No existen data-test-id; se usan name/id como fallback robusto
    URL            = "https://vipasa.pe/inicio-sesion"
    FORM_ID        = (By.ID,   "login-form")
    EMAIL_INPUT    = (By.CSS_SELECTOR, "#login-form input[name='email']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "#login-form input[name='password']")
    SUBMIT_BUTTON  = (By.ID,   "SubmitLogin")
    # Elemento visible tras login exitoso (bloque "Mi cuenta" en header)
    MY_ACCOUNT_LINK = (By.CSS_SELECTOR, "a.account, a[href*='mi-cuenta']")
    # Mensaje de error (login fallido)
    ERROR_ALERT    = (By.CSS_SELECTOR, ".alert-danger, [class*='alert-danger']")

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait   = wait

    def open(self):
        self.driver.get(self.URL)
        self.wait.until(EC.presence_of_element_located(self.FORM_ID))

    def enter_email(self, email: str):
        field = self.wait.until(EC.visibility_of_element_located(self.EMAIL_INPUT))
        field.clear()
        field.send_keys(email)

    def enter_password(self, password: str):
        field = self.driver.find_element(*self.PASSWORD_INPUT)
        field.clear()
        field.send_keys(password)

    def submit(self):
        """Hace clic en el botón de login. Usa JS como fallback si el clic normal no responde."""
        btn = self.wait.until(EC.element_to_be_clickable(self.SUBMIT_BUTTON))
        try:
            btn.click()
        except Exception:
            # Fallback: forzar clic vía JavaScript si el elemento no responde
            self.driver.execute_script("arguments[0].click();", btn)

    def login(self, email: str, password: str):
        """Flujo completo de login."""
        self.enter_email(email)
        self.enter_password(password)
        self.submit()
        # Espera a que la página de "Mi cuenta" cargue
        self.wait.until(
            EC.any_of(
                EC.url_contains("mi-cuenta"),
                EC.presence_of_element_located(self.MY_ACCOUNT_LINK),
            )
        )

    def wait_for_login_complete(self):
        """Espera a que el login se complete después del captcha."""
        self.wait.until(
            EC.any_of(
                EC.url_contains("mi-cuenta"),
                EC.presence_of_element_located(self.MY_ACCOUNT_LINK),
            )
        )

    def is_logged_in(self) -> bool:
        try:
            self.driver.find_element(*self.MY_ACCOUNT_LINK)
            return True
        except Exception:
            return False

    def get_error_message(self) -> str:
        try:
            el = self.wait.until(EC.visibility_of_element_located(self.ERROR_ALERT))
            return el.text.strip()
        except Exception:
            return ""