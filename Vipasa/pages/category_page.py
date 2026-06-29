"""
pages/category_page.py  –  Page Object para menú Categorías y listado de productos
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains


class CategoryPage:
    # ── Selectores del menú de Categorías ───────────────────────────────────
    CATEGORIES_BUTTON = (By.ID, "st_ma_0")           # enlace "Categorías" del navbar
    # Categorías de nivel 1 (dentro del menú desplegable)
    CAT_ITEM_TPL      = "a.mv_item[href*='{slug}'], a[href*='{slug}']"
    # Laptops: slug "116-laptops"
    LAPTOPS_LINK      = (By.CSS_SELECTOR, "a.mv_item[href*='116-laptops'], a[href*='116-laptops']")

    # ── Selectores del listado de productos ─────────────────────────────────
    PAGE_HEADING      = (By.CSS_SELECTOR, "h1.page_heading, h1.h1, h1")
    SEARCH_INPUT      = (By.CSS_SELECTOR, "input[name='s'].form-control.search_widget_text")
    SEARCH_SUBMIT     = (By.CSS_SELECTOR, "button.btn-search, button[type='submit'].btn-search")
    PRODUCTS_GRID     = (By.CSS_SELECTOR, ".product-miniature, article[data-id-product]")
    PRODUCT_TITLE     = (By.CSS_SELECTOR, ".product-miniature h2, .product-miniature .product-title a")
    RESULTS_HEADING   = (By.CSS_SELECTOR, "h1.page_heading")

    def __init__(self, driver, wait):
        self.driver = driver
        self.wait   = wait

    # ── Navegación por menú ────────────────────────────────────────────────
    def open_categories_menu(self):
        """Hace hover/click sobre el botón 'Categorías' para desplegar el menú."""
        btn = self.wait.until(EC.element_to_be_clickable(self.CATEGORIES_BUTTON))
        ActionChains(self.driver).move_to_element(btn).click(btn).perform()

    def select_category_by_href_slug(self, slug: str):
        """
        Hace clic en la categoría cuyo href contiene `slug`.
        Ejemplo: slug='116-laptops'
        """
        selector = (By.CSS_SELECTOR, f"a[href*='{slug}']")
        link = self.wait.until(EC.element_to_be_clickable(selector))
        link.click()

    def navigate_to_category_url(self, url: str):
        """Navegación directa a la URL de la categoría (alternativa robusta)."""
        self.driver.get(url)
        self.wait.until(EC.presence_of_element_located(self.PRODUCTS_GRID))

    # ── Búsqueda dentro de categoría / global ─────────────────────────────
    def search_product(self, query: str):
        """
        Escribe la búsqueda en el campo del header y envía el formulario.
        URL resultado: /buscar?s=<query>
        """
        # Usamos el header search (hay varios; tomamos el del desktop/visible)
        search_box = self.wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "input[name='s'][placeholder='Buscar productos']")
            )
        )
        search_box.clear()
        search_box.send_keys(query)
        search_box.submit()

    # ── Verificaciones ──────────────────────────────────────────────────────
    def get_page_heading(self) -> str:
        el = self.wait.until(EC.visibility_of_element_located(self.PAGE_HEADING))
        return el.text.strip()

    def get_all_product_titles(self) -> list[str]:
        self.wait.until(EC.presence_of_all_elements_located(self.PRODUCTS_GRID))
        items = self.driver.find_elements(*self.PRODUCTS_GRID)
        titles = []
        for item in items:
            try:
                t = item.find_element(By.CSS_SELECTOR, "h2, .product-title a, .product-name a")
                titles.append(t.text.strip())
            except Exception:
                pass
        return titles

    def products_count(self) -> int:
        return len(self.driver.find_elements(*self.PRODUCTS_GRID))

    def click_first_product(self):
        """Hace clic en el primer producto del listado."""
        first = self.wait.until(EC.element_to_be_clickable(self.PRODUCTS_GRID))
        first.find_element(By.CSS_SELECTOR, "a").click()