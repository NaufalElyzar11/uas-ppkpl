"""
config.py
Konfigurasi terpusat untuk seluruh Selenium regression test suite
SensoryLab - QC Module Regression Testing (TC-001 s.d. TC-012)

PENTING:
Selector (NAME/ID) di bawah ini adalah ASUMSI berdasarkan nama field
yang disebut di laporan pengujian (mis. product_name, product_code,
batch_number, value, parameter_name). Source code asli QCController,
routes/web.php, dan blade template TIDAK tersedia saat skrip ini dibuat.

SEBELUM MENJALANKAN TEST:
1. Sesuaikan SELECTORS di bawah dengan atribut name/id yang sebenarnya
   ada di file resources/views/qc/create.blade.php dan qc/index.blade.php.
2. Sesuaikan BASE_URL jika port/host berbeda.
3. Pastikan database dalam kondisi bersih/terisolasi (idealnya gunakan
   DB testing terpisah, bukan database production/development).
"""

import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# ── Environment ───────────────────────────────────────────────
BASE_URL = os.environ.get("SENSORYLAB_BASE_URL", "http://localhost:8000")

# Kredensial user QC untuk login (sesuaikan dengan seeder/database asli)
QC_USERNAME = os.environ.get("SENSORYLAB_QC_EMAIL", "qc@sensorylab.test")
QC_PASSWORD = os.environ.get("SENSORYLAB_QC_PASSWORD", "password")

# ── Routes (sesuai 1.1.2 & TC-007) ───────────────────────────
ROUTES = {
    "login": f"{BASE_URL}/login",
    "qc_index": f"{BASE_URL}/qc",
    "qc_create": f"{BASE_URL}/qc/create",
    "qc_store": f"{BASE_URL}/qc/store",
    "qc_notify": f"{BASE_URL}/qc/notify",
    "qc_report": f"{BASE_URL}/qc/report",  # + /{id}
}

# ── Selector form QC (ASUMSI - sesuaikan dengan HTML asli) ───
SELECTORS = {
    "login_email": "email",
    "login_password": "password",
    "login_submit": "css:button[type='submit']",
    "product_name": "name:product_name",
    "product_code": "name:product_code",
    "batch_number": "name:batch_number",
    "date_created": "name:date_created",
    "parameter_name": "name:parameter_name",
    "value": "name:value",
    "measurement_unit": "name:measurement_unit",
    "submit_button": "css:button[type='submit']",
    "error_message": "css:.alert-danger, .invalid-feedback, .error-message",
    "success_message": "css:.alert-success",
    "dashboard_table": "css:table",
    "dashboard_table_rows": "css:table tbody tr",
}

# ── Timeout ───────────────────────────────────────────────────
DEFAULT_TIMEOUT = 10  # detik, untuk WebDriverWait


def get_driver(headless: bool = True) -> webdriver.Chrome:
    """
    Membuat instance Chrome WebDriver menggunakan webdriver-manager
    (otomatis mengunduh driver yang sesuai versi Chrome terpasang).
    """
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1366,768")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.implicitly_wait(3)
    return driver


def locator(key: str):
    """
    Mengubah string selector pada SELECTORS menjadi tuple (By, value)
    yang dipakai Selenium. Mendukung prefix 'name:', 'css:', 'id:', 'xpath:'.
    """
    from selenium.webdriver.common.by import By

    raw = SELECTORS[key]
    if raw.startswith("name:"):
        return (By.NAME, raw.split("name:", 1)[1])
    if raw.startswith("css:"):
        return (By.CSS_SELECTOR, raw.split("css:", 1)[1])
    if raw.startswith("id:"):
        return (By.ID, raw.split("id:", 1)[1])
    if raw.startswith("xpath:"):
        return (By.XPATH, raw.split("xpath:", 1)[1])
    # default: treat as plain id
    return (By.ID, raw)


def login_as_qc(driver):
    """Helper login sebagai user QC. Dipakai di awal hampir semua TC."""
    from selenium.webdriver.common.by import By

    driver.get(ROUTES["login"])
    driver.find_element(*locator("login_email")).send_keys(QC_USERNAME)
    driver.find_element(*locator("login_password")).send_keys(QC_PASSWORD)
    driver.find_element(*locator("login_submit")).click()
