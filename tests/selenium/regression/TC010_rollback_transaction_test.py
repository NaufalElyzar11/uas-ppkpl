"""
TC010_rollback_transaction_test.py
Uji DB::rollBack() terpanggil saat salah satu insert (TestData) gagal.

Modul     : QCController - store() DB Transaction (Rollback)
Prioritas : CRITICAL
Referensi : 1.4 TC-010 / Detail Eksekusi TC-010

Precondition : Database aktif; TestData::create() disimulasikan melempar exception
Input        : Valid input, namun TestData insert sengaja digagalkan
Expected     : DB::rollBack() terpanggil; tidak ada record di batches maupun
               test_data; tidak ada notifikasi terkirim

CATATAN PENTING:
Selenium tidak dapat memaksa exception terjadi di tengah eksekusi
TestData::create() pada sisi server. Skenario ini membutuhkan salah satu dari:
  (a) endpoint/flag khusus testing di backend yang memicu exception
      (mis. header 'X-Force-Insert-Failure: true' yang dibaca QCController
      hanya pada environment testing), atau
  (b) constraint DB yang sengaja dilanggar (mis. mengirim batch_number
      duplikat yang membuat insert TestData gagal di tahap kedua), atau
  (c) unit/feature test PHPUnit yang me-mock TestData::create() untuk
      melempar exception — pendekatan paling akurat untuk TC-010.

Test di bawah memakai pendekatan (a) sebagai contoh, dengan header
kustom yang HARUS diimplementasikan di QCController khusus untuk
keperluan testing (dan tidak boleh aktif di production).
"""

import os
import sqlite3
import unittest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import get_driver, login_as_qc, locator, ROUTES, DEFAULT_TIMEOUT

DB_PATH = os.environ.get("SENSORYLAB_DB_PATH", "database/database.sqlite")
FORCE_FAILURE_SUPPORTED = (
    os.environ.get("SENSORYLAB_SUPPORTS_FORCE_FAILURE", "false").lower() == "true"
)


def count_rows(table, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute(f"SELECT COUNT(*) FROM {table}")
        return cur.fetchone()[0]
    finally:
        conn.close()


class TC010RollbackTransactionTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def test_rollback_on_insert_failure(self):
        if not FORCE_FAILURE_SUPPORTED:
            self.skipTest(
                "Backend belum menyediakan mekanisme force-failure untuk testing. "
                "Implementasikan flag testing di QCController lalu set env "
                "SENSORYLAB_SUPPORTS_FORCE_FAILURE=true. Alternatif yang lebih "
                "akurat: tulis test ini sebagai PHPUnit feature test yang "
                "me-mock TestData::create() agar melempar exception."
            )

        driver = self.driver
        batches_before = count_rows("batches")
        test_data_before = count_rows("test_data")

        driver.get(ROUTES["qc_create"])
        driver.find_element(*locator("product_name")).send_keys("Tahu Putih")
        driver.find_element(*locator("product_code")).send_keys("TP-TC010")
        driver.find_element(*locator("batch_number")).send_keys("BATCH-TC010")
        driver.find_element(*locator("parameter_name")).send_keys("pH")
        driver.find_element(*locator("value")).send_keys("7.0")

        # Header testing untuk memaksa kegagalan pada insert TestData.
        # NOTE: Selenium WebDriver tidak bisa set custom header langsung;
        # ini memerlukan proxy (mis. seleniumwire) atau endpoint terpisah.
        # Ditulis sebagai placeholder agar maksud skenario jelas.
        driver.execute_script(
            "window.sessionStorage.setItem('force_test_data_failure', 'true');"
        )

        driver.find_element(*locator("submit_button")).click()

        error_el = self.wait.until(
            EC.visibility_of_element_located(locator("error_message"))
        )
        self.assertTrue(error_el.is_displayed())

        batches_after = count_rows("batches")
        test_data_after = count_rows("test_data")

        self.assertEqual(
            batches_before,
            batches_after,
            "Jumlah record batches berubah — rollback tidak bekerja dengan benar",
        )
        self.assertEqual(
            test_data_before,
            test_data_after,
            "Jumlah record test_data berubah — rollback tidak bekerja dengan benar",
        )


if __name__ == "__main__":
    unittest.main()
