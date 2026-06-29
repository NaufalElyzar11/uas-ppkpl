"""
TC006_empty_form_test.py
Uji penolakan form kosong (semua field wajib tidak diisi).

Modul     : Form Validasi - Semua Field Wajib
Prioritas : HIGH
Referensi : 1.4 TC-006 / Detail Eksekusi TC-006

Precondition : QC berada di halaman /qc/create
Input        : Submit form tanpa mengisi field apapun
Expected     : Error validasi untuk semua field wajib; tidak ada data
               tersimpan; halaman kembali dengan nilai kosong
"""

import unittest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import get_driver, login_as_qc, locator, ROUTES, DEFAULT_TIMEOUT

REQUIRED_FIELDS = [
    "product_name",
    "product_code",
    "batch_number",
    "date_created",
    "parameter_name",
    "value",
]


class TC006EmptyFormTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def test_empty_form_submission_is_rejected(self):
        driver = self.driver
        driver.get(ROUTES["qc_create"])

        driver.find_element(*locator("submit_button")).click()

        # Tetap di halaman create (tidak redirect sukses)
        self.assertIn(
            "/qc/create",
            driver.current_url,
            "Form kosong semestinya tidak lolos dan tetap di halaman create",
        )

        # Setidaknya satu pesan error validasi tampil
        error_elements = self.wait.until(
            EC.presence_of_all_elements_located(locator("error_message"))
        )
        self.assertGreater(
            len(error_elements), 0, "Tidak ada pesan error validasi yang muncul"
        )

        # Semua field harus kembali kosong (old() kosong)
        for field_key in REQUIRED_FIELDS:
            field = driver.find_element(*locator(field_key))
            self.assertEqual(
                field.get_attribute("value"),
                "",
                f"Field '{field_key}' seharusnya kosong setelah submit gagal",
            )


if __name__ == "__main__":
    unittest.main()
