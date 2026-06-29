"""
TC012_float_precision_test.py
Uji nilai float dengan desimal diterima dan tersimpan dengan akurat.

Modul     : QCController - store() + tabel test_data (kolom value float)
Prioritas : HIGH
Referensi : 1.4 TC-012 / Detail Eksekusi TC-012

Precondition : QC login; form input terbuka
Input        : value = 12.567, 0.001, 9999.99, -5.5, 7 (masing-masing
               disimpan & dibaca kembali)
Expected     : Data tersimpan dengan nilai float akurat (toleransi <0.0001);
               tidak ada rounding error signifikan
"""

import unittest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import get_driver, login_as_qc, locator, ROUTES, DEFAULT_TIMEOUT

TOLERANCE = 0.0001
FLOAT_VALUES = [12.567, 0.001, 9999.99, -5.5, 7]


class TC012FloatPrecisionTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def test_float_values_stored_without_rounding_error(self):
        driver = self.driver

        for idx, raw_value in enumerate(FLOAT_VALUES):
            with self.subTest(value=raw_value):
                product_code = f"TC012-{idx}"
                batch_number = f"BATCH-TC012-{idx}"

                driver.get(ROUTES["qc_create"])
                driver.find_element(*locator("product_name")).send_keys(
                    "Tahu Putih"
                )
                driver.find_element(*locator("product_code")).send_keys(
                    product_code
                )
                driver.find_element(*locator("batch_number")).send_keys(
                    batch_number
                )
                driver.find_element(*locator("parameter_name")).send_keys(
                    "Shear Force"
                )
                driver.find_element(*locator("value")).send_keys(str(raw_value))
                driver.find_element(*locator("submit_button")).click()

                self.wait.until(EC.url_contains("/qc"))
                self.assertNotIn("/qc/create", driver.current_url)

                # Verifikasi nilai yang tersimpan dengan membuka kembali data
                driver.get(ROUTES["qc_index"])
                rows = driver.find_elements(*locator("dashboard_table_rows"))
                target_row = next(
                    (r for r in rows if product_code in r.text), None
                )
                self.assertIsNotNone(
                    target_row,
                    f"Data dengan product_code={product_code} tidak ditemukan",
                )

                stored_value = self._extract_float_from_row(target_row.text)
                self.assertIsNotNone(
                    stored_value,
                    f"Tidak dapat membaca nilai numerik dari baris: {target_row.text}",
                )
                self.assertAlmostEqual(
                    stored_value,
                    float(raw_value),
                    delta=TOLERANCE,
                    msg=(
                        f"Nilai float tidak akurat. Input={raw_value}, "
                        f"Tersimpan={stored_value}"
                    ),
                )

    @staticmethod
    def _extract_float_from_row(row_text):
        import re

        matches = re.findall(r"-?\d+\.?\d*", row_text)
        for m in matches:
            try:
                return float(m)
            except ValueError:
                continue
        return None


if __name__ == "__main__":
    unittest.main()
