"""
TC004_unique_constraint_test.py
Uji penolakan product_code yang duplikat.

Modul     : QCController - store() + Validasi Unik
Prioritas : HIGH
Referensi : 1.4 TC-004 / Detail Eksekusi TC-004

Precondition : product_code (mis. 'KH-TC004') sudah ada di database
Input        : Submit form dengan product_code duplikat
Expected     : Sistem menolak dengan error 'Kode produk sudah terdaftar';
               tidak ada data baru tersimpan
"""

import unittest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import get_driver, login_as_qc, locator, ROUTES, DEFAULT_TIMEOUT

DUPLICATE_PRODUCT_CODE = "KH-TC004"


def _submit_batch(driver, product_code, batch_number_suffix):
    driver.get(ROUTES["qc_create"])
    driver.find_element(*locator("product_name")).send_keys("Tahu Putih")
    driver.find_element(*locator("product_code")).send_keys(product_code)
    driver.find_element(*locator("batch_number")).send_keys(
        f"BATCH-TC004-{batch_number_suffix}"
    )
    driver.find_element(*locator("parameter_name")).send_keys("pH")
    driver.find_element(*locator("value")).send_keys("7.0")
    driver.find_element(*locator("submit_button")).click()


class TC004UniqueConstraintTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def test_duplicate_product_code_is_rejected(self):
        driver = self.driver

        # 1. Buat data awal dengan product_code unik (precondition)
        _submit_batch(driver, DUPLICATE_PRODUCT_CODE, "A")
        self.wait.until(lambda d: "/qc/create" not in d.current_url)

        # 2. Coba submit lagi dengan product_code yang SAMA
        _submit_batch(driver, DUPLICATE_PRODUCT_CODE, "B")

        error_el = self.wait.until(
            EC.visibility_of_element_located(locator("error_message"))
        )
        self.assertIn(
            "kode produk sudah terdaftar",
            error_el.text.lower(),
            f"Pesan error tidak sesuai. Diperoleh: '{error_el.text}'",
        )

        # 3. Pastikan tidak ada duplikat di dashboard
        driver.get(ROUTES["qc_index"])
        rows = driver.find_elements(*locator("dashboard_table_rows"))
        matching_rows = [r for r in rows if DUPLICATE_PRODUCT_CODE in r.text]
        self.assertEqual(
            len(matching_rows),
            1,
            f"Seharusnya hanya 1 entri product_code={DUPLICATE_PRODUCT_CODE}, "
            f"ditemukan {len(matching_rows)}",
        )


if __name__ == "__main__":
    unittest.main()
