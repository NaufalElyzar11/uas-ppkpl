"""
TC007_route_integrity_test.py
Uji integritas semua route lama (/qc, /qc/create, /qc/store) tidak konflik
dengan route baru (/qc/notify, /qc/report/{id}).

Modul     : Routes (web.php)
Prioritas : MEDIUM
Referensi : 1.4 TC-007 / Detail Eksekusi TC-007

Precondition : Route /qc/notify dan /qc/report/{id} sudah ditambahkan
Input        : Akses GET /qc, GET /qc/create, POST /qc/store secara berurutan
Expected     : Semua route lama merespons HTTP 200/302; tidak ada
               RouteNotFoundException; route baru tidak menimpa route lama

CATATAN:
Pengecekan murni status response (200/302/404/500) dilakukan via Selenium
dengan membaca page_source dan current_url, karena Selenium WebDriver tidak
mengekspos HTTP status code secara langsung. Untuk assertion yang lebih kuat
terhadap status code, kombinasikan dengan `requests` (lihat
test_route_status_codes_via_requests).
"""

import unittest
import requests
from selenium.webdriver.support.ui import WebDriverWait

from config import get_driver, login_as_qc, ROUTES, DEFAULT_TIMEOUT


class TC007RouteIntegrityTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def test_old_routes_accessible_via_browser(self):
        driver = self.driver

        # GET /qc
        driver.get(ROUTES["qc_index"])
        self._assert_no_route_exception(driver)

        # GET /qc/create
        driver.get(ROUTES["qc_create"])
        self._assert_no_route_exception(driver)

    def _assert_no_route_exception(self, driver):
        page_lower = driver.page_source.lower()
        for indicator in [
            "routenotfoundexception",
            "404",
            "not found",
            "500",
            "server error",
        ]:
            self.assertNotIn(
                indicator,
                page_lower,
                f"Indikasi route error ('{indicator}') ditemukan di {driver.current_url}",
            )

    def test_route_status_codes_via_requests(self):
        """
        Pelengkap non-Selenium: memverifikasi status code aktual.
        Membutuhkan session cookie yang sama dengan login Selenium di atas
        agar request terautentikasi (di-share lewat cookies WebDriver).
        """
        session = requests.Session()
        for cookie in self.driver.get_cookies():
            session.cookies.set(cookie["name"], cookie["value"])

        resp_index = session.get(ROUTES["qc_index"], allow_redirects=False)
        self.assertIn(
            resp_index.status_code,
            (200, 302),
            f"GET /qc seharusnya 200/302, didapat {resp_index.status_code}",
        )

        resp_create = session.get(ROUTES["qc_create"], allow_redirects=False)
        self.assertIn(
            resp_create.status_code,
            (200, 302),
            f"GET /qc/create seharusnya 200/302, didapat {resp_create.status_code}",
        )

        # Route baru tidak boleh menimpa / merusak route lama
        resp_notify = session.get(ROUTES["qc_notify"], allow_redirects=False)
        self.assertNotEqual(
            resp_notify.status_code,
            500,
            "Route baru /qc/notify mengakibatkan error 500 (indikasi konflik route)",
        )


if __name__ == "__main__":
    unittest.main()
