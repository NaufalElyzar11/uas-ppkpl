"""
TC005_dashboard_display_test.py
Uji tampilan dashboard QC menampilkan data batch dengan benar.

Modul     : QCController - index() + View Dashboard
Prioritas : HIGH
Referensi : 1.4 TC-005 / Detail Eksekusi TC-005

Precondition : Terdapat minimal 3 batch di database
Input        : QC membuka halaman /qc
Expected     : Dashboard menampilkan kolom No, Nama Produk, Kode Produk,
               Nomor Batch, Tanggal, Jumlah Data Uji; tidak ada error 500
"""

import unittest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import get_driver, login_as_qc, locator, ROUTES, DEFAULT_TIMEOUT

EXPECTED_COLUMNS = [
    "produk",
    "kode",
    "batch",
    "tanggal",
    "jumlah",
]


class TC005DashboardDisplayTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def _seed_minimum_batches(self, count=3):
        """Precondition: minimal `count` batch tersedia di database."""
        for i in range(count):
            self.driver.get(ROUTES["qc_create"])
            self.driver.find_element(*locator("product_name")).send_keys(
                f"Produk TC005-{i}"
            )
            self.driver.find_element(*locator("product_code")).send_keys(
                f"TC005-{i}"
            )
            self.driver.find_element(*locator("batch_number")).send_keys(
                f"BATCH-TC005-{i}"
            )
            self.driver.find_element(*locator("parameter_name")).send_keys("pH")
            self.driver.find_element(*locator("value")).send_keys("7.0")
            self.driver.find_element(*locator("submit_button")).click()
            self.wait.until(lambda d: "/qc/create" not in d.current_url)

    def test_dashboard_displays_batch_data_without_500(self):
        driver = self.driver
        self._seed_minimum_batches(3)

        driver.get(ROUTES["qc_index"])

        # Tidak ada error 500 / halaman error server
        page_text_lower = driver.page_source.lower()
        for indicator in ["500", "server error", "whoops", "exception"]:
            self.assertNotIn(
                indicator,
                page_text_lower,
                f"Indikasi error server ('{indicator}') ditemukan di halaman dashboard",
            )

        table = self.wait.until(
            EC.visibility_of_element_located(locator("dashboard_table"))
        )
        header_text = table.find_element(By.TAG_NAME, "thead").text.lower()

        for column in EXPECTED_COLUMNS:
            self.assertIn(
                column,
                header_text,
                f"Kolom '{column}' tidak ditemukan pada header tabel dashboard",
            )

        rows = driver.find_elements(*locator("dashboard_table_rows"))
        self.assertGreaterEqual(
            len(rows), 3, "Dashboard seharusnya menampilkan minimal 3 batch"
        )


if __name__ == "__main__":
    unittest.main()
