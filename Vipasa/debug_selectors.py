"""
Script de diagnóstico: captura el HTML real de cada página clave de Odoo.
Ejecutar con:  python debug_selectors.py
Genera:        debug_output.txt
"""
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

ODOO_URL   = "http://localhost:8069"
ODOO_USER  = "bellatinnadal2022@gmail.com"
ODOO_PASS  = "ODOOVipasaDB"

def login(driver):
    wait = WebDriverWait(driver, 20)
    driver.get(f"{ODOO_URL}/web/login")
    wait.until(EC.visibility_of_element_located((By.ID, "login"))).send_keys(ODOO_USER)
    driver.find_element(By.ID, "password").send_keys(ODOO_PASS)
    driver.find_element(By.XPATH, "//button[@type='submit']").click()
    wait.until(EC.url_contains("/odoo"))
    time.sleep(1)

def dump(driver, label, css_selector=None):
    if css_selector:
        try:
            el = driver.find_element(By.CSS_SELECTOR, css_selector)
            html = el.get_attribute("outerHTML")[:3000]
        except Exception as e:
            html = f"[NO ENCONTRADO: {e}]"
    else:
        html = driver.find_element(By.TAG_NAME, "body").get_attribute("innerHTML")[:4000]
    return f"\n{'='*60}\n{label}\nURL: {driver.current_url}\n{'='*60}\n{html}\n"

def main():
    options = Options()
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()), options=options
    )
    wait = WebDriverWait(driver, 15)
    output = []

    try:
        login(driver)
        output.append(f"LOGIN OK → {driver.current_url}")

        # ── 1. Nueva cotización de venta ────────────────────────────────────
        driver.get(f"{ODOO_URL}/odoo/sales/new")
        time.sleep(2)
        output.append(dump(driver, "NUEVA COTIZACIÓN - formulario completo", ".o_form_view"))

        # Campo partner_id
        output.append(dump(driver, "CAMPO partner_id", "div[name='partner_id']"))

        # Líneas del pedido
        output.append(dump(driver, "LÍNEAS DEL PEDIDO", "div[name='order_line']"))

        # ── 2. Nuevo producto en Inventario ─────────────────────────────────
        driver.get(f"{ODOO_URL}/odoo/inventory/products/new")
        time.sleep(2)
        output.append(dump(driver, "NUEVO PRODUCTO - formulario", ".o_form_view"))
        output.append(dump(driver, "CAMPO name", "div[name='name']"))
        output.append(dump(driver, "CAMPO detailed_type/type", "div[name='detailed_type'], div[name='type']"))

        # ── 3. Ajustes de inventario ─────────────────────────────────────────
        driver.get(f"{ODOO_URL}/odoo/inventory/inventory-adjustments")
        time.sleep(2)
        output.append(dump(driver, "AJUSTES INVENTARIO - listado", ".o_list_view"))

        # ── 4. Nueva factura cliente ─────────────────────────────────────────
        driver.get(f"{ODOO_URL}/odoo/accounting/customer-invoices/new")
        time.sleep(2)
        output.append(dump(driver, "NUEVA FACTURA CLIENTE", ".o_form_view"))
        output.append(dump(driver, "CAMPO partner_id (factura)", "div[name='partner_id']"))
        output.append(dump(driver, "LÍNEAS FACTURA", "div[name='invoice_line_ids']"))

        # ── 5. Listado facturas cliente (para TC-CON-003) ─────────────────────
        driver.get(f"{ODOO_URL}/odoo/accounting/customer-invoices")
        time.sleep(2)
        output.append(dump(driver, "LISTADO FACTURAS CLIENTE", ".o_list_view"))

        # ── 6. Autocompletado many2one (al escribir en partner_id) ────────────
        driver.get(f"{ODOO_URL}/odoo/sales/new")
        time.sleep(2)
        try:
            inp = driver.find_element(By.CSS_SELECTOR, "div[name='partner_id'] input")
            inp.send_keys("C")
            time.sleep(1.5)
            output.append(dump(driver, "DROPDOWN AUTOCOMPLETE", "ul.o-autocomplete--dropdown-menu, .ui-autocomplete"))
        except Exception as e:
            output.append(f"[AUTOCOMPLETE ERROR: {e}]")

    finally:
        with open("debug_output.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(output))
        print("✅ debug_output.txt generado. Compártelo para ajustar los selectores.")
        input("Presiona ENTER para cerrar el navegador...")
        driver.quit()

if __name__ == "__main__":
    main()
