"""
TC003_cascade_delete_test.py
Uji integritas relasi FK cascade: penghapusan batch ikut menghapus test_data terkait.

Modul     : Model Batch + TestData (Foreign Key Constraint)
Prioritas : HIGH
Referensi : 1.4 TC-003 / Detail Eksekusi TC-003

CATATAN PENTING:
Operasi DELETE FROM batches dilakukan langsung ke database (sesuai kolom
'Input' pada laporan: "Hapus batch via DELETE FROM batches WHERE id=X"),
BUKAN melalui UI. Selenium di sini berperan memverifikasi STATE di dashboard
sebelum & sesudah delete, sementara eksekusi delete dilakukan lewat koneksi
DB langsung. Sesuaikan DB_PATH/connection string dengan environment Anda
(SQLite untuk testing, atau ganti ke mysql.connector/psycopg2 jika MySQL/Postgres).
"""

import os
import sqlite3
import unittest
from selenium.webdriver.support.ui import WebDriverWait

from config import get_driver, login_as_qc, locator, ROUTES, DEFAULT_TIMEOUT

# Sesuaikan path database testing (SQLite). Untuk MySQL, ganti helper di bawah.
DB_PATH = os.environ.get("SENSORYLAB_DB_PATH", "database/database.sqlite")


def count_test_data(batch_id, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute(
            "SELECT COUNT(*) FROM test_data WHERE batch_id = ?", (batch_id,)
        )
        return cur.fetchone()[0]
    finally:
        conn.close()


def delete_batch(batch_id, db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("DELETE FROM batches WHERE id = ?", (batch_id,))
        conn.commit()
    finally:
        conn.close()


def get_latest_batch_id(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute("SELECT MAX(id) FROM batches")
        return cur.fetchone()[0]
    finally:
        conn.close()


class TC003CascadeDeleteTest(unittest.TestCase):

    def setUp(self):
        self.driver = get_driver()
        self.wait = WebDriverWait(self.driver, DEFAULT_TIMEOUT)
        login_as_qc(self.driver)

    def tearDown(self):
        self.driver.quit()

    def test_cascade_delete_removes_related_test_data(self):
        driver = self.driver

        # 1. Buat batch + minimal 1 test_data lewat UI agar relasi terbentuk
        driver.get(ROUTES["qc_create"])
        driver.find_element(*locator("product_name")).send_keys("Tahu Putih")
        driver.find_element(*locator("product_code")).send_keys("TP-TC003")
        driver.find_element(*locator("batch_number")).send_keys("BATCH-TC003")
        driver.find_element(*locator("parameter_name")).send_keys("pH")
        driver.find_element(*locator("value")).send_keys("7.0")
        driver.find_element(*locator("submit_button")).click()
        self.wait.until(lambda d: "/qc/create" not in d.current_url)

        batch_id = get_latest_batch_id()
        self.assertIsNotNone(batch_id, "Batch baru tidak ditemukan di database")

        before_count = count_test_data(batch_id)
        self.assertGreater(
            before_count, 0, "Precondition gagal: tidak ada test_data terkait batch"
        )

        # 2. Hapus batch langsung lewat DB (sesuai skenario TC-003)
        delete_batch(batch_id)

        # 3. Verifikasi tidak ada orphan test_data
        after_count = count_test_data(batch_id)
        self.assertEqual(
            after_count,
            0,
            f"Cascade delete gagal: masih ada {after_count} test_data orphan",
        )

        # 4. Verifikasi dashboard tidak menampilkan batch yang sudah dihapus
        driver.get(ROUTES["qc_index"])
        rows = driver.find_elements(*locator("dashboard_table_rows"))
        row_texts = [r.text for r in rows]
        self.assertFalse(
            any("BATCH-TC003" in t for t in row_texts),
            "Batch yang sudah dihapus masih tampil di dashboard",
        )


if __name__ == "__main__":
    unittest.main()
