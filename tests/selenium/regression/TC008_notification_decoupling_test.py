"""
TC008_notification_decoupling_test.py
Uji bahwa kegagalan queue/notifikasi tidak mengganggu proses input data utama.

Modul     : NotificationJob + QCController (Decoupling Test)
Prioritas : HIGH
Referensi : 1.4 TC-008 / Detail Eksekusi TC-008

Precondition : Queue driver dalam kondisi DOWN/error; QC melakukan input valid
Input        : Submit form valid saat queue service tidak berjalan
Expected     : Data tetap tersimpan; user mendapat redirect sukses; error
               queue dicatat di log tanpa memengaruhi UI pengguna

CATATAN PENTING:
Selenium WebDriver TIDAK dapat mematikan/menyimulasikan queue service secara
langsung dari sisi browser. Test ini mengasumsikan queue driver sudah
dikondisikan DOWN sebelum test dijalankan, misalnya dengan:
  - mengatur QUEUE_CONNECTION=sync dan memaksa exception di listener, atau
  - menghentikan service queue worker (mis. `php artisan queue:work`) di
    environment staging sebelum test ini dieksekusi, atau
  - menggunakan feature flag/env var khusus testing yang memaksa
    NotificationJob melempar exception.
Jika queue dalam kondisi sehat, test ini hanya memverifikasi bagian
"data tetap tersimpan & redirect sukses" tanpa benar-benar membuktikan
decoupling-nya terhadap kegagalan queue.
"""

import os
import unittest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import get_driver, login_as_qc, locator, ROUTES, DEFAULT_TIMEOUT

QUEUE_ASSUMED_DOWN = os.environ.get("SENSORYLAB_QUEUE_DOWN", "false").lower() == "true"


class TC008NotificationDecouplingTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def test_data_saved_successfully_even_if_queue_is_down(self):
        if not QUEUE_ASSUMED_DOWN:
            self.skipTest(
                "Set env SENSORYLAB_QUEUE_DOWN=true setelah queue service "
                "dikondisikan down di environment staging, agar skenario "
                "TC-008 benar-benar teruji."
            )

        driver = self.driver
        driver.get(ROUTES["qc_create"])

        driver.find_element(*locator("product_name")).send_keys("Tahu Putih")
        driver.find_element(*locator("product_code")).send_keys("TP-TC008")
        driver.find_element(*locator("batch_number")).send_keys("BATCH-TC008")
        driver.find_element(*locator("parameter_name")).send_keys("pH")
        driver.find_element(*locator("value")).send_keys("7.0")
        driver.find_element(*locator("submit_button")).click()

        # Redirect sukses tetap terjadi walau queue down
        self.wait.until(EC.url_contains("/qc"))
        self.assertNotIn("/qc/create", driver.current_url)

        success_el = self.wait.until(
            EC.visibility_of_element_located(locator("success_message"))
        )
        self.assertTrue(success_el.is_displayed())

        # Tidak ada error queue yang muncul di UI (hanya boleh tercatat di log)
        page_lower = driver.page_source.lower()
        for indicator in ["queue service unavailable", "connectionerror", "queue error"]:
            self.assertNotIn(
                indicator,
                page_lower,
                f"Error queue ('{indicator}') seharusnya tidak tampil di UI",
            )

        driver.get(ROUTES["qc_index"])
        rows = driver.find_elements(*locator("dashboard_table_rows"))
        row_texts = [r.text for r in rows]
        self.assertTrue(
            any("TP-TC008" in t for t in row_texts),
            "Data tetap harus tersimpan meski queue down",
        )


if __name__ == "__main__":
    unittest.main()
