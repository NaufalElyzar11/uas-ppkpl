"""
TC011_auth_protection_test.py
Uji proteksi autentikasi pada route /qc/*.

Modul     : Middleware Auth + Routes (web.php)
Prioritas : HIGH
Referensi : 1.4 TC-011 / Detail Eksekusi TC-011 (Detail Eksekusi: STATUS FAIL)

Precondition : User TIDAK terautentikasi (session kosong/logout)
Input        : Akses langsung ke /qc, /qc/create, /qc/report/1
Expected     : Semua route dilindungi; sistem redirect ke halaman login (302)

BUG-001 (HIGH severity, ditemukan di laporan eksekusi):
Saat laporan ini ditulis, Route::prefix('qc')->group(...) di routes/web.php
TIDAK memiliki ->middleware('auth'), sehingga siapapun dapat mengakses
/qc tanpa login. Fix yang direkomendasikan:

    Route::prefix('qc')->name('qc.')->middleware('auth')->group(function () {
        ...
    });

Test ini ditulis berdasarkan EXPECTED RESULT (kondisi setelah fix
diterapkan), bukan actual result yang FAIL. Artinya:
  - Sebelum BUG-001 di-fix di web.php, test ini akan GAGAL (sesuai temuan
    aktual di laporan) — ini benar dan diharapkan.
  - Setelah middleware('auth') ditambahkan, test ini akan PASS dan
    berfungsi sebagai regression guard agar bug yang sama tidak muncul lagi.
"""

import unittest
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import get_driver, ROUTES, DEFAULT_TIMEOUT

UNPROTECTED_ROUTES = [
    ROUTES["qc_index"],
    ROUTES["qc_create"],
    f'{ROUTES["qc_report"]}/1',
]


class TC011AuthProtectionTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        # SENGAJA TIDAK login - precondition TC-011 adalah unauthenticated user
        # Pastikan tidak ada session tersisa dari test sebelumnya
        self.driver.delete_all_cookies()

    def tearDown(self):
        self.driver.quit()

    def test_qc_routes_redirect_unauthenticated_user_to_login(self):
        driver = self.driver

        for route in UNPROTECTED_ROUTES:
            driver.delete_all_cookies()
            driver.get(route)

            self.wait.until(lambda d: d.current_url != "about:blank")

            self.assertIn(
                "/login",
                driver.current_url,
                f"Akses ke {route} tanpa login seharusnya redirect ke /login, "
                f"tapi malah diarahkan ke {driver.current_url}. "
                f"Ini mengindikasikan BUG-001 (middleware('auth') belum "
                f"ditambahkan pada Route::prefix('qc')) BELUM diperbaiki.",
            )


if __name__ == "__main__":
    unittest.main()
