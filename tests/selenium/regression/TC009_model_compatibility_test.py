"""
TC009_model_compatibility_test.py
Uji Model Batch.php masih berfungsi setelah penambahan kolom notified_at
dan report_generated_at ($fillable, $casts, relasi hasMany).

Modul     : Model Batch.php ($fillable, $casts, relasi)
Prioritas : MEDIUM
Referensi : 1.4 TC-009 / Detail Eksekusi TC-009

CATATAN PENTING:
TC-009 pada dasarnya menguji perilaku Model Eloquent (MassAssignmentException,
relasi hasMany, casting kolom) yang merupakan domain UNIT TEST PHP (PHPUnit),
bukan Selenium/UI test. Selenium tidak dapat memeriksa langsung apakah
$fillable/$casts terdaftar di kelas PHP.

Test di bawah ini HANYA memverifikasi *efek tidak langsung* dari Model yang
berfungsi normal: data berhasil dibuat lewat UI tanpa error, dan relasi
testData() tervalidasi via jumlah data uji yang tampil di dashboard.
Untuk verifikasi langsung terhadap $fillable/$casts/MassAssignmentException,
WAJIB dilengkapi dengan unit test PHPUnit di sisi Laravel:

    php artisan test --filter=BatchModelTest
"""

import unittest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import get_driver, login_as_qc, locator, ROUTES, DEFAULT_TIMEOUT


class TC009ModelCompatibilityTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def test_batch_creation_succeeds_without_mass_assignment_error(self):
        driver = self.driver
        driver.get(ROUTES["qc_create"])

        driver.find_element(*locator("product_name")).send_keys("Tahu Putih")
        driver.find_element(*locator("product_code")).send_keys("TP-TC009")
        driver.find_element(*locator("batch_number")).send_keys("BATCH-TC009")
        driver.find_element(*locator("parameter_name")).send_keys("pH")
        driver.find_element(*locator("value")).send_keys("7.0")
        driver.find_element(*locator("submit_button")).click()

        self.wait.until(EC.url_contains("/qc"))

        page_lower = driver.page_source.lower()
        self.assertNotIn(
            "massassignmentexception",
            page_lower,
            "MassAssignmentException terdeteksi — kolom baru belum terdaftar di $fillable",
        )

        # Verifikasi relasi testData() (hasMany) terhitung benar di dashboard
        driver.get(ROUTES["qc_index"])
        rows = driver.find_elements(*locator("dashboard_table_rows"))
        target_row = next((r for r in rows if "TP-TC009" in r.text), None)

        self.assertIsNotNone(
            target_row, "Batch TP-TC009 tidak ditemukan di dashboard"
        )
        # Jumlah Data Uji untuk batch baru minimal 1 (relasi testData() bekerja)
        self.assertRegex(
            target_row.text,
            r"\b[1-9]\d*\b",
            "Jumlah Data Uji tidak menunjukkan angka > 0, relasi testData() "
            "mungkin tidak berfungsi",
        )


if __name__ == "__main__":
    unittest.main()
