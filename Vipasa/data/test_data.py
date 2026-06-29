# ── Datos de prueba para Ventas ──────────────────────────────────────────────
CUSTOMER = {
    "name": "Cliente Test SA",
    "email": "cliente.test@example.com",
    "phone": "+52 55 1234 5678",
    "street": "Av. Reforma 123",
    "city": "Ciudad de México",
    "country": "Mexico",
}

SALE_ORDER = {
    "customer": "Cliente Test SA",
    "product": "Producto Demo",
    "quantity": "5",
    "unit_price": "100.00",
}

# ── Datos de prueba para Inventario ──────────────────────────────────────────
PRODUCT = {
    "name": "Producto Test",
    "type": "Almacenable",
    "internal_reference": "PROD-TEST-001",
    "sales_price": "150.00",
    "cost": "80.00",
    "category": "All",
}

STOCK_ADJUSTMENT = {
    "product": "Producto Test",
    "location": "WH/Stock",
    "quantity": "50",
    "reason": "Ajuste inicial de inventario",
}

# ── Datos de prueba para Contabilidad ────────────────────────────────────────
VENDOR = {
    "name": "Proveedor Test SRL",
    "email": "proveedor.test@example.com",
    "vat": "MEX123456789",
}

VENDOR_BILL = {
    "vendor": "Proveedor Test SRL",
    "product": "Servicio Demo",
    "quantity": "1",
    "price": "500.00",
    "account": "Gastos Generales",
}

CUSTOMER_INVOICE = {
    "customer": "Cliente Test SA",
    "product": "Producto Demo",
    "quantity": "3",
    "price": "100.00",
}
