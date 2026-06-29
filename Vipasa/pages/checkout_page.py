"""
pages/checkout_page.py  –  Page Object para el flujo de checkout de Vipasa.pe
Vipasa usa un One-Page Checkout (onepagecheckoutps).
URL: https://vipasa.pe/pedido
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class CheckoutPage:
    URL = "https://vipasa.pe/pedido"

    # ── Selectores del formulario de checkout ───────────────────────────────
    FORM               = (By.ID, "form_onepagecheckoutps")
    # Paso 1: Datos del cliente (campos requeridos)
    FIRSTNAME          = (By.ID, "customer_firstname")
    LASTNAME           = (By.ID, "customer_lastname")
    EMAIL              = (By.ID, "customer_email")
    DNI                = (By.ID, "delivery_dni")
    # Paso 1: Dirección
    ADDRESS            = (By.ID, "delivery_address1")
    PHONE_MOBILE       = (By.ID, "delivery_phone_mobile")
    # Tipo documento - selector desplegable
    DOC_TYPE           = (By.ID, "delivery_Documento")
    # Botón "Comprar ahora"
    PLACE_ORDER_BTN    = (By.ID, "btn_place_order")
    # ── Resumen de pedido ────────────────────────────────────────────────────
    ORDER_SUMMARY_SECT = (By.CSS_SELECTOR, ".cart-summary-k, #cart_summary")
    CART_ITEMS         = (By.CSS_SELECTOR, ".cart_item, tr.cart_item")
    TOTAL_PRICE        = (By.CSS_SELECTOR,
                          ".row.middle.item_total.cart_total_price.total_price .price")
    SUBTOTAL_PRICE     = (By.CSS_SELECTOR,
                          ".row.middle.item_total.cart_total_price .price")
    DELIVERY_COST      = (By.CSS_SELECTOR, ".cart_total_delivery .price")
    PRODUCT_NAME_ROW   = (By.CSS_SELECTOR, ".cart-detailed-totals, .cart_item .product-name")
    # ── Pasos del checkout ───────────────────────────────────────────────────
    STEP_ONE           = (By.CSS_SELECTOR, ".onepagecheckoutps_p_step_one")
    STEP_TWO           = (By.CSS_SELECTOR, ".onepagecheckoutps_p_step_two")
    STEP_THREE         = (By.CSS_SELECTOR, ".onepagecheckoutps_p_step_three")
    # ── Confirmación de orden ────────────────────────────────────────────────
    ORDER_CONFIRM      = (By.CSS_SELECTOR,
                          ".order-confirmation, .alert-success, "
                          "#order-details, [id*='order-confirmation']")
    ORDER_REF          = (By.CSS_SELECTOR,
                          ".order-reference, [class*='order-ref'], "
                          "[id*='order-ref']")
    # Campos con validación requerida - solo los que deben llenarse
    REQUIRED_FIELDS    = {
        "dni":       DNI,
        "address":   ADDRESS,
        "phone":     PHONE_MOBILE,
        "doc_type":  DOC_TYPE,
    }

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait   = wait

    def open(self):
        self.driver.get(self.URL)
        self.wait.until(EC.presence_of_element_located(self.FORM))

    # ── Llenado del formulario ────────────────────────────────────────────
    def fill_customer_data(
        self,
        firstname: str = None,
        lastname: str = None,
        email: str = None,
        dni: str = None,
        address: str = None,
        phone: str = None,
    ):
        """Llena los campos del formulario, omitiendo los que son None."""
        fields = [
            (self.FIRSTNAME, firstname),
            (self.LASTNAME, lastname),
            (self.EMAIL, email),
            (self.DNI, dni),
            (self.ADDRESS, address),
            (self.PHONE_MOBILE, phone),
        ]
        for locator, value in fields:
            if value is not None:
                try:
                    field = self.wait.until(EC.element_to_be_clickable(locator))
                    field.clear()
                    field.send_keys(value)
                except Exception:
                    pass  # Si el campo no es interactuable, continuar

    def select_document_type(self, doc_type: str = "DNI"):
        """Selecciona el tipo de documento en el desplegable."""
        from selenium.webdriver.support.ui import Select
        select_el = self.wait.until(EC.element_to_be_clickable(self.DOC_TYPE))
        select = Select(select_el)
        select.select_by_visible_text(doc_type)

    def click_place_order(self):
        btn = self.wait.until(EC.element_to_be_clickable(self.PLACE_ORDER_BTN))
        btn.click()

    # ── Verificaciones del resumen ────────────────────────────────────────
    def get_total_price_text(self) -> str:
        el = self.wait.until(EC.visibility_of_element_located(self.TOTAL_PRICE))
        return el.text.strip()

    def get_cart_item_count(self) -> int:
        return len(self.driver.find_elements(*self.CART_ITEMS))

    def is_order_summary_visible(self) -> bool:
        try:
            el = self.wait.until(EC.visibility_of_element_located(self.ORDER_SUMMARY_SECT))
            return el.is_displayed()
        except Exception:
            return False

    def are_checkout_steps_visible(self) -> dict[str, bool]:
        result = {}
        for step_name, locator in [
            ("step_1", self.STEP_ONE),
            ("step_2", self.STEP_TWO),
            ("step_3", self.STEP_THREE),
        ]:
            try:
                el = self.driver.find_element(*locator)
                result[step_name] = el.is_displayed()
            except Exception:
                result[step_name] = False
        return result

    def get_required_field_ids(self) -> list[str]:
        """Devuelve los IDs de los campos marcados como 'required' en el form."""
        form = self.driver.find_element(*self.FORM)
        required = form.find_elements(By.CSS_SELECTOR, ".required, [class*='required']")
        return [el.get_attribute("id") for el in required if el.get_attribute("id")]

    def is_order_confirmation_displayed(self) -> bool:
        try:
            self.wait.until(EC.visibility_of_element_located(self.ORDER_CONFIRM))
            return True
        except Exception:
            return False

    def get_order_reference(self) -> str:
        try:
            el = self.wait.until(EC.visibility_of_element_located(self.ORDER_REF))
            return el.text.strip()
        except Exception:
            return ""