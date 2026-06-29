"""
TC002_store_data_test.py
Uji penyimpanan data valid lengkap ke tabel batches & test_data (DB Transaction).

Modul     : QCController - store() + DB Transaction
Prioritas : CRITICAL
Referensi : 1.4 TC-002 / Detail Eksekusi TC-002

Precondition : QC login; database bersih; job queue berjalan
Input        : Semua field valid (product_name, product_code, batch_number,
               value=7.2, parameter_name='pH')
Expected     : Record tersimpan di batches & test_data; redirect ke dashboard
               dengan pesan sukses; notifikasi terpicu
"""

import unittest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import get_driver, login_as_qc, locator, ROUTES, DEFAULT_TIMEOUT


class TC002StoreDataTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def test_valid_data_is_stored_and_redirected(self):
        driver = self.driver
        driver.get(ROUTES["qc_create"])

        driver.find_element(*locator("product_name")).send_keys("Tahu Putih")
        driver.find_element(*locator("product_code")).send_keys("TP-TC002")
        driver.find_element(*locator("batch_number")).send_keys("BATCH-TC002")
        driver.find_element(*locator("parameter_name")).send_keys("pH")
        driver.find_element(*locator("value")).send_keys("7.2")

        driver.find_element(*locator("submit_button")).click()

        # Expected: redirect ke dashboard (/qc) dengan pesan sukses
        self.wait.until(EC.url_contains("/qc"))
        self.assertNotIn(
            "/qc/create",
            driver.current_url,
            "Sistem semestinya redirect keluar dari halaman create setelah sukses",
        )

        success_el = self.wait.until(
            EC.visibility_of_element_located(locator("success_message"))
        )
        self.assertTrue(
            success_el.is_displayed(),
            "Pesan sukses penyimpanan data tidak tampil",
        )

        # Verifikasi data baru muncul di dashboard
        driver.get(ROUTES["qc_index"])
        rows = driver.find_elements(*locator("dashboard_table_rows"))
        row_texts = [r.text for r in rows]
        self.assertTrue(
            any("TP-TC002" in t and "BATCH-TC002" in t for t in row_texts),
            "Data yang baru disimpan (product_code=TP-TC002) tidak ditemukan di dashboard",
        )


if __name__ == "__main__":
    unittest.main()
