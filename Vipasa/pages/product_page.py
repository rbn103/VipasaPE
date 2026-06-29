"""
pages/product_page.py  –  Page Object para la página de detalle de producto
"""

import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC


class ProductPage:
    # ── Selectores (reales, del DOM de vipasa.pe) ───────────────────────────
    PRODUCT_NAME   = (By.CSS_SELECTOR, "h1[itemprop='name']")
    PRICE_SPAN     = (By.CSS_SELECTOR, ".current-price span.price[itemprop='price']")
    QTY_INPUT      = (By.ID, "quantity_wanted")             # input[name='qty'] también válido
    DECREASE_BTN   = (By.CSS_SELECTOR,
                      "button.js-touchspin.js-increase-product-quantity,"   # el "−" real
                      "button.bootstrap-touchspin-down")
    INCREASE_BTN   = (By.CSS_SELECTOR,
                      "button.js-touchspin.js-decrease-product-quantity,"   # el "+" real (naming invertido en el site)
                      "button.bootstrap-touchspin-up")
    ADD_TO_CART    = (By.CSS_SELECTOR, "button[data-button-action='add-to-cart'].add-to-cart")
    CART_MODAL     = (By.CSS_SELECTOR,
                      ".cart-preview-active, #blockcart-modal, "
                      "[class*='cart-modal'], [class*='blockcart']")
    MODAL_PROCEED  = (By.CSS_SELECTOR,
                      "#blockcart-modal a[href*='pedido'], "
                      "#blockcart-modal a[href*='checkout'], "
                      ".btn-proceed-to-checkout")
    # Botón "CARRO DE COMPRAS" dentro del modal
    CART_BUTTON    = (By.CSS_SELECTOR,
                      "#blockcart-modal .btn-secondary, "
                      "#blockcart-modal a.btn-secondary, "
                      "#blockcart-modal button:not(.btn-primary), "
                      ".cart-content-btn .btn-secondary, "
                      "a[href*='carrito']:not(.btn-primary)")
    # Precio en el resumen del carrito lateral (si aparece)
    CART_SUBTOTAL  = (By.CSS_SELECTOR, "span.cart-summary-v.price.font-weight-bold")

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait   = wait

    def open(self, url: str):
        self.driver.get(url)
        self.wait.until(EC.presence_of_element_located(self.PRODUCT_NAME))

    # ── Información del producto ────────────────────────────────────────────
    def get_product_name(self) -> str:
        return self.wait.until(
            EC.visibility_of_element_located(self.PRODUCT_NAME)
        ).text.strip()

    def get_unit_price(self) -> float:
        """Devuelve el precio unitario como float (e.g. 3139.50)."""
        el = self.wait.until(EC.visibility_of_element_located(self.PRICE_SPAN))
        raw = el.get_attribute("content") or el.text
        return self._parse_price(raw)

    def _parse_price(self, text: str) -> float:
        """Normaliza 'S/ 3.139,50' → 3139.50."""
        text = text.strip()
        # Quita símbolo de moneda y espacios
        text = re.sub(r"[^\d.,]", "", text)
        # Si hay coma como decimal (formato ES): 3.139,50 → 3139.50
        if "," in text:
            text = text.replace(".", "").replace(",", ".")
        return float(text)

    # ── Control de cantidad ─────────────────────────────────────────────────
    def get_quantity(self) -> int:
        el = self.driver.find_element(*self.QTY_INPUT)
        return int(el.get_attribute("value") or 1)

    def get_quantity_max(self) -> int | None:
        """Devuelve el valor máximo del campo cantidad, o None si no está definido."""
        el = self.driver.find_element(*self.QTY_INPUT)
        max_val = el.get_attribute("max")
        return int(max_val) if max_val else None

    def get_quantity_min(self) -> int:
        el = self.driver.find_element(*self.QTY_INPUT)
        min_val = el.get_attribute("min") or "1"
        return int(min_val)

    def set_quantity(self, qty: int):
        """Establece directamente el valor del campo de cantidad."""
        el = self.wait.until(EC.element_to_be_clickable(self.QTY_INPUT))
        el.clear()
        el.send_keys(str(qty))
        # Dispara el evento change para que el sitio recalcule totales
        self.driver.execute_script(
            "arguments[0].dispatchEvent(new Event('change', {bubbles: true}))",
            el,
        )

    def click_increase(self):
        btn = self.wait.until(EC.element_to_be_clickable(self.INCREASE_BTN))
        btn.click()

    def click_decrease(self):
        btn = self.wait.until(EC.element_to_be_clickable(self.DECREASE_BTN))
        btn.click()

    # ── Añadir al carrito ───────────────────────────────────────────────────
    def add_to_cart(self):
        btn = self.wait.until(EC.element_to_be_clickable(self.ADD_TO_CART))
        btn.click()

    def wait_for_cart_confirmation(self):
        """Espera a que aparezca el modal/notificación de producto añadido."""
        self.wait.until(
            EC.any_of(
                EC.visibility_of_element_located(self.CART_MODAL),
                EC.url_contains("pedido"),
            )
        )

    def proceed_to_checkout_from_modal(self):
        """Hace clic en 'Proceder al pago' desde el modal del carrito."""
        btn = self.wait.until(EC.element_to_be_clickable(self.MODAL_PROCEED))
        btn.click()

    def go_to_cart_from_modal(self):
        """
        Hace clic en el botón 'CARRO DE COMPRAS' del modal para ir
        directamente a la página de checkout (/pedido).
        """
        # Esperar a que el modal esté visible
        self.wait.until(EC.visibility_of_element_located(self.CART_MODAL))
        
        # Buscar el botón "CARRO DE COMPRAS" o "Carrito de compras"
        # Puede ser un botón o un enlace con texto que contenga "carrito" o "cart"
        try:
            # Intentar por texto exacto o parcial
            cart_btn = self.driver.find_element(
                By.XPATH,
                "//button[contains(text(), 'CARRO DE COMPRAS') or contains(text(), 'Carrito') or contains(text(), 'Carro')] | "
                "//a[contains(text(), 'CARRO DE COMPRAS') or contains(text(), 'Carrito') or contains(text(), 'Carro')]"
            )
        except:
            # Fallback: usar el selector CSS genérico
            cart_btn = self.wait.until(EC.element_to_be_clickable(self.CART_BUTTON))
        
        # Hacer clic en el botón
        cart_btn.click()
        
        # Esperar a que la URL cambie a /pedido
        self.wait.until(EC.url_contains("/pedido"))

    def get_cart_subtotal(self) -> float:
        """Obtiene el subtotal del carrito lateral si está visible."""
        try:
            el = self.driver.find_element(*self.CART_SUBTOTAL)
            return self._parse_price(el.text)
        except Exception:
            return 0.0

    def get_displayed_total(self) -> float:
        """Obtiene el precio total mostrado en la página (si existe)."""
        # Muchos sitios muestran el total en el carrito lateral o en la misma página
        try:
            # Buscar en el carrito lateral primero
            return self.get_cart_subtotal()
        except:
            # Si no hay carrito lateral, buscar en el área de precio
            try:
                price_el = self.driver.find_element(
                    By.CSS_SELECTOR, 
                    ".product-price, .total-price, [class*='total'] .price"
                )
                return self._parse_price(price_el.text)
            except:
                return 0.0