# Selenium Regression Test Suite — SensoryLab QC Module

Implementasi Selenium untuk TC-001 s.d. TC-012, berdasarkan skenario di
`1.4 Skenario Test Case Regression Testing` (laporan UAS) dan
`Detail Eksekusi 12 Test Case` (laporan Kelompok 2).

## Sebelum menjalankan — baca ini dulu

Skrip ini ditulis dari **deskripsi test case di laporan**, bukan dari
source code aplikasi SensoryLab yang sebenarnya (source code tidak
tersedia saat skrip dibuat). Konsekuensinya:

1. **Selector form (`config.py` → `SELECTORS`) adalah ASUMSI.**
   Nama field (`product_name`, `product_code`, `batch_number`, `value`,
   dst.) diambil dari nama kolom yang disebut di laporan. Cek dan
   sesuaikan dengan atribut `name`/`id` yang sebenarnya di
   `resources/views/qc/create.blade.php` sebelum menjalankan test.

2. **TC-003, TC-008, TC-010 tidak bisa 100% diuji lewat Selenium murni.**
   Ketiganya pada dasarnya menguji perilaku backend/database
   (cascade delete via SQL langsung, queue down, exception saat insert)
   yang tidak bisa dipicu dari browser:
   - **TC-003** menghapus row lewat koneksi SQLite langsung
     (`config DB_PATH`), bukan lewat UI.
   - **TC-008** membutuhkan queue service yang benar-benar dikondisikan
     down sebelum test jalan (lihat env `SENSORYLAB_QUEUE_DOWN`).
     Tanpa itu, test akan **di-skip** otomatis.
   - **TC-010** membutuhkan mekanisme force-failure di backend
     (lihat env `SENSORYLAB_SUPPORTS_FORCE_FAILURE`). Tanpa itu, test
     **di-skip** otomatis. Pendekatan yang lebih akurat untuk TC-010
     adalah PHPUnit feature test yang me-mock `TestData::create()`.

3. **TC-009 bukan kandidat ideal untuk Selenium.** Ini pada dasarnya
   unit test Eloquent Model (`$fillable`, `$casts`, `MassAssignmentException`).
   Versi di sini hanya memverifikasi efek tidak langsungnya lewat UI.
   Untuk verifikasi langsung, tambahkan PHPUnit test di sisi Laravel.

4. **TC-011 ditulis berdasarkan kondisi SETELAH bug di-fix.**
   Laporan menemukan bug nyata: route `/qc/*` belum dilindungi
   `middleware('auth')`. Selama bug ini belum diperbaiki di
   `routes/web.php`, **test TC-011 ini akan FAIL** — itu hasil yang
   benar dan diharapkan, bukan kesalahan skrip.

Jangan push hasil run pertama sebagai "12/12 PASS" tanpa benar-benar
memverifikasi selector dan precondition di atas — laporan akan jadi
tidak kredibel jika klaim eksekusinya tidak sesuai apa yang sungguh
dijalankan.

## Struktur

```
tests/selenium/regression/
├── config.py                              # Base URL, selector, helper login
├── TC001_numeric_validation_test.py
├── TC002_store_data_test.py
├── TC003_cascade_delete_test.py
├── TC004_unique_constraint_test.py
├── TC005_dashboard_display_test.py
├── TC006_empty_form_test.py
├── TC007_route_integrity_test.py
├── TC008_notification_decoupling_test.py
├── TC009_model_compatibility_test.py
├── TC010_rollback_transaction_test.py
├── TC011_auth_protection_test.py
├── TC012_float_precision_test.py
├── run_all.py                             # Jalankan semua TC + ringkasan
└── requirements.txt
```

## Setup

```bash
cd tests/selenium/regression
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Pastikan Google Chrome terpasang. `webdriver-manager` akan mengunduh
ChromeDriver yang sesuai secara otomatis saat test pertama kali jalan.

## Konfigurasi environment

```bash
export SENSORYLAB_BASE_URL="http://localhost:8000"
export SENSORYLAB_QC_EMAIL="qc@sensorylab.test"
export SENSORYLAB_QC_PASSWORD="password"
export SENSORYLAB_DB_PATH="database/database.sqlite"   # untuk TC-003, TC-010

# Opsional, hanya jika environment sudah dikondisikan:
export SENSORYLAB_QUEUE_DOWN="true"                     # untuk TC-008
export SENSORYLAB_SUPPORTS_FORCE_FAILURE="true"         # untuk TC-010
```

Jalankan aplikasi Laravel di terminal terpisah sebelum menjalankan test:

```bash
php artisan serve
```

## Menjalankan test

Semua test sekaligus:

```bash
python run_all.py
```

Satu test case saja:

```bash
python -m unittest TC001_numeric_validation_test -v
```

Dengan `pytest` (alternatif):

```bash
pytest -v .
```

## Menjalankan headful (browser terlihat, untuk debugging)

Edit `get_driver()` di `config.py`, ubah pemanggilan jadi
`get_driver(headless=False)` pada test yang ingin di-debug.
