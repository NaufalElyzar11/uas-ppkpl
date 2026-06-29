"""
TC001_numeric_validation_test.py
Uji penolakan input non-numerik pada field 'value' (kolom pengukuran).

Modul     : QCController - store() + Validasi Numerik
Prioritas : CRITICAL
Referensi : 1.4 TC-001 (Laporan UAS) / Detail Eksekusi TC-001 (Laporan Kelompok 2)

Precondition : QC sudah login; fitur notifikasi baru sudah terpasang
Input        : value = 'abc' (bukan angka), field lain valid
Expected     : Sistem menolak input dengan pesan error 'Nilai pengukuran
               harus berupa angka numerik'; tidak ada notifikasi terkirim
"""

import unittest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import get_driver, login_as_qc, locator, ROUTES, DEFAULT_TIMEOUT


class TC001NumericValidationTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def test_non_numeric_value_is_rejected(self):
        driver = self.driver
        driver.get(ROUTES["qc_create"])

        driver.find_element(*locator("product_name")).send_keys("Tahu Putih")
        driver.find_element(*locator("product_code")).send_keys("TP-TC001")
        driver.find_element(*locator("batch_number")).send_keys("BATCH-TC001")
        driver.find_element(*locator("parameter_name")).send_keys("pH")

        # Input non-numerik yang sengaja salah
        value_field = driver.find_element(*locator("value"))
        value_field.send_keys("abc")

        driver.find_element(*locator("submit_button")).click()

        error_el = self.wait.until(
            EC.visibility_of_element_located(locator("error_message"))
        )
        error_text = error_el.text.lower()

        self.assertIn(
            "angka numerik",
            error_text,
            f"Pesan error tidak sesuai ekspektasi. Diperoleh: '{error_text}'",
        )

        # Pastikan tidak redirect ke dashboard (form gagal submit -> tetap di create)
        self.assertIn(
            "/qc/create",
            driver.current_url,
            "Sistem semestinya tetap di halaman form saat validasi gagal",
        )


if __name__ == "__main__":
    unittest.main()
