"""
run_all.py
Menjalankan seluruh test case regression (TC-001 s.d. TC-012) sekaligus
dan mencetak ringkasan hasil, mirip format pada laporan eksekusi (1.5/Kelompok 2).

Cara pakai:
    python run_all.py
"""

import sys
import time
import unittest

TEST_MODULES = [
    "TC001_numeric_validation_test",
    "TC002_store_data_test",
    "TC003_cascade_delete_test",
    "TC004_unique_constraint_test",
    "TC005_dashboard_display_test",
    "TC006_empty_form_test",
    "TC007_route_integrity_test",
    "TC008_notification_decoupling_test",
    "TC009_model_compatibility_test",
    "TC010_rollback_transaction_test",
    "TC011_auth_protection_test",
    "TC012_float_precision_test",
]


def main():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    for module_name in TEST_MODULES:
        try:
            suite.addTests(loader.loadTestsFromName(module_name))
        except Exception as exc:  # noqa: BLE001
            print(f"[WARN] Gagal memuat {module_name}: {exc}")

    start = time.time()
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    duration_ms = (time.time() - start) * 1000

    total = result.testsRun
    failed = len(result.failures) + len(result.errors)
    skipped = len(result.skipped)
    passed = total - failed - skipped
    pass_rate = (passed / total * 100) if total else 0

    print("\n" + "=" * 60)
    print("RINGKASAN EKSEKUSI REGRESSION TEST (Selenium)")
    print("=" * 60)
    print(f"Total Test Case : {total}")
    print(f"PASS            : {passed} ({pass_rate:.1f}%)")
    print(f"FAIL/ERROR      : {failed}")
    print(f"SKIPPED         : {skipped}")
    print(f"Total Durasi    : {duration_ms:.1f}ms")
    print("=" * 60)

    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == "__main__":
    main()
