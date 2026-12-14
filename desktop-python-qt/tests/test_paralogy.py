"""Paralogy Desktop — Veritabanı, bütçe/naklet/yinelenen, arama, hesap makinesi ve UI smoke testleri."""

import importlib.util
import os
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from db import ParalogyDB
from theme import format_money
from widgets.calculator import evaluate_expression


class TestParalogyCore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        self.db = ParalogyDB(self.db_path)

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_seed_defaults(self):
        self.assertEqual(len(self.db.get_accounts()), 2)
        self.assertEqual(len(self.db.get_categories("expense")), 15)
        inc_names = [c["name"] for c in self.db.get_categories("income")]
        self.assertEqual(inc_names, ["Maaş", "Mevduatlar", "Tasarruf"])

    def test_transactions_carry_over_and_search(self):
        accs = self.db.get_accounts()
        cash_id, card_id = accs[0]["id"], accs[1]["id"]
        inc_cat = self.db.get_categories("income")[0]["id"]
        exp_cat = self.db.get_categories("expense")[0]["id"]

        prev_month = (date.today().replace(day=1) - timedelta(days=5)).isoformat()
        today = date.today().isoformat()
        self.db.add_transaction("income", 1000.0, cash_id, prev_month, category_id=inc_cat, note="Geçen ay")
        self.db.add_transaction("income", 5000.0, card_id, today, category_id=inc_cat, note="Maaş")
        self.db.add_transaction("expense", 1018.0, card_id, today, category_id=exp_cat, note="Spor salonu")
        self.db.add_transaction("transfer", 500.0, card_id, today, to_account_id=cash_id, note="ATM")

        # Carry over açıkken (varsayılan) önceki ayın 1000 TL'si de bakiyeye dahildir
        s_carry = self.db.get_period_summary("month", date.today())
        self.assertAlmostEqual(s_carry["balance"], 4982.0)

        # Carry over kapalıyken sadece seçili ayın neti (5000 - 1018 = 3982)
        self.db.set_setting("carry_over", "0")
        s_no_carry = self.db.get_period_summary("month", date.today())
        self.assertAlmostEqual(s_no_carry["balance"], 3982.0)

        # Arama ve özel tarih aralığı
        found = self.db.search_transactions("salon")
        self.assertEqual(len(found), 1)
        custom = self.db.get_period_summary("custom", custom_range=(today, today))
        self.assertAlmostEqual(custom["expense"], 1018.0)

    def test_recurring_and_clear_data(self):
        acc_id = self.db.get_accounts()[0]["id"]
        cat_id = self.db.get_categories("expense")[0]["id"]
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        self.db.add_recurring_rule("expense", 250.0, acc_id, cat_id, "monthly", yesterday, "Abonelik")
        created = self.db.process_due_recurring()
        self.assertEqual(created, 1)
        self.assertAlmostEqual(self.db.get_account_balance(), -250.0)

        self.db.clear_all_data()
        self.assertEqual(len(self.db.get_transactions("all")), 0)
        self.assertEqual(len(self.db.get_recurring_rules()), 0)

    def test_json_backup_roundtrip_and_csv(self):
        accs = self.db.get_accounts()
        exp_cat = self.db.get_categories("expense")[0]["id"]
        self.db.add_transaction("expense", 125.50, accs[0]["id"], "2026-12-10", category_id=exp_cat, note="Kahve")

        json_file = Path(self.tmp.name) / "backup.json"
        csv_file = Path(self.tmp.name) / "export.csv"
        self.db.export_json(json_file)
        self.assertEqual(self.db.export_csv(csv_file), 1)

        db2 = ParalogyDB(Path(self.tmp.name) / "restored.db")
        try:
            self.assertEqual(db2.import_json(json_file), 1)
            self.assertAlmostEqual(db2.get_account_balance(), -125.50)
        finally:
            db2.close()

    def test_calculator_expressions(self):
        self.assertEqual(evaluate_expression("150"), 150.0)
        self.assertEqual(evaluate_expression("120+30"), 150.0)
        self.assertEqual(evaluate_expression("100+25×2"), 150.0)
        self.assertEqual(evaluate_expression("300÷2-50"), 100.0)
        self.assertEqual(format_money(3982.0, "TRY"), "₺3.982,00")

    def test_qt_window_smoke(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PyQt5.QtWidgets import QApplication

        spec = importlib.util.spec_from_file_location("paralogy_main", str(Path(__file__).resolve().parents[1] / "main.pyw"))
        main = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(main)
        app = QApplication.instance() or QApplication([])

        accs = self.db.get_accounts()
        cat = self.db.get_categories("expense")[12]
        self.db.add_transaction("expense", 40.0, accs[0]["id"], date.today().isoformat(), category_id=cat["id"], note="Market")

        win = main.ParalogyWindow(db=self.db)
        win.resize(440, 770)
        win.show()
        self.assertIn("Bakiye", win.balance_btn.text())
        # Bakiye -40 olduğu için kırmızı stil uygulanmalı
        self.assertIn("#E05A5A", win.balance_btn.styleSheet())
        win._toggle_view()
        win.tx_list._toggle_group(f"expense_{cat['id']}")
        app.processEvents()
        card = win.tx_list._layout.itemAt(0).widget()
        self.assertGreaterEqual(card.sizeHint().height(), 70)
        win.close()


if __name__ == "__main__":
    unittest.main()
