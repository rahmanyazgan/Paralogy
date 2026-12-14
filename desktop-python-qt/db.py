"""Paralogy Desktop — Yerel SQLite veritabanı, bütçe/naklet/yinelenen kayıtlar, arama, CSV ve JSON."""

from __future__ import annotations

import calendar
import csv
import json
import os
import sqlite3
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

BACKUP_VERSION = "paralogy_backup_v1"

DEFAULT_SETTINGS = [
    ("theme", "light"),
    ("currency", "TRY"),
    ("language", "tr"),
    ("budget_enabled", "0"),
    ("budget_amount", "0"),
    ("carry_over", "1"),
    ("recurring_enabled", "1"),
    ("first_day_week", "0"),   # 0 = Pazartesi, 6 = Pazar
    ("first_day_month", "1"),  # 1..28
    ("pin_code", ""),
]

DEFAULT_ACCOUNTS = [
    ("Nakit", "cash", 0.0, 0),
    ("Ödeme Kartı", "card", 0.0, 1),
]

DEFAULT_EXPENSE_CATEGORIES = [
    ("Spor", "sports", "#4BA89C", 0),
    ("Ev", "home", "#5C9CE6", 1),
    ("Eğlence", "entertainment", "#E89D54", 2),
    ("Restoran", "restaurant", "#6BB384", 3),
    ("Giyim", "clothes", "#9E72B8", 4),
    ("Tuvalet malzemesi", "toiletry", "#6D7AA8", 5),
    ("Ulaşım", "transport", "#EE7B7B", 6),
    ("Araba", "car", "#7A8599", 7),
    ("Hediyeler", "gift", "#B39DA4", 8),
    ("Haberleşme", "phone", "#9B86A8", 9),
    ("Sağlık", "health", "#E05252", 10),
    ("Evcil Hayvanlar", "pets", "#5CB08B", 11),
    ("Gıda", "food", "#F080A8", 12),
    ("Taksi", "taxi", "#E5A91A", 13),
    ("Faturalar", "bills", "#D4AC2B", 14),
]

DEFAULT_INCOME_CATEGORIES = [
    ("Maaş", "salary", "#3378D0", 0),
    ("Mevduatlar", "deposits", "#4BA89C", 1),
    ("Tasarruf", "savings", "#E57A9E", 2),
]


def _add_months(d: date, months: int) -> date:
    total = d.year * 12 + (d.month - 1) + months
    y, m = divmod(total, 12)
    m += 1
    max_d = calendar.monthrange(y, m)[1]
    return date(y, m, min(d.day, max_d))


def advance_recurring_date(d: date, frequency: str) -> date:
    if frequency == "daily":
        return d + timedelta(days=1)
    if frequency == "weekly":
        return d + timedelta(days=7)
    if frequency == "yearly":
        return _add_months(d, 12)
    return _add_months(d, 1)  # monthly


def period_date_range(
    period_type: str,
    ref_date: date,
    first_day_week: int = 0,
    first_day_month: int = 1,
    custom_range: tuple[str, str] | None = None,
) -> tuple[str | None, str | None]:
    """Dönem tipine ve haftanın/ayın ilk günü ayarlarına göre (başlangıç, bitiş) ISO aralığı."""
    if period_type == "custom" and custom_range:
        return custom_range[0], custom_range[1]
    if period_type == "day":
        s = ref_date.isoformat()
        return s, s
    if period_type == "week":
        # first_day_week: 0=Pzt .. 6=Paz
        offset = (ref_date.weekday() - first_day_week) % 7
        start = ref_date - timedelta(days=offset)
        end = start + timedelta(days=6)
        return start.isoformat(), end.isoformat()
    if period_type == "month":
        fd = max(1, min(28, int(first_day_month)))
        if fd == 1:
            start = ref_date.replace(day=1)
            end = date(ref_date.year, ref_date.month, calendar.monthrange(ref_date.year, ref_date.month)[1])
        else:
            start = date(ref_date.year, ref_date.month, fd)
            if ref_date.day < fd:
                start = _add_months(start, -1)
            end = _add_months(start, 1) - timedelta(days=1)
        return start.isoformat(), end.isoformat()
    if period_type == "year":
        return f"{ref_date.year}-01-01", f"{ref_date.year}-12-31"
    return None, None  # all


def _default_db_path() -> Path:
    """Kaynak koddan çalışırken yerel klasörü, paketlenmiş (.exe/.deb/.dmg) çalışırken kullanıcı veri dizinini seçer."""
    local_dir = Path(__file__).resolve().parent
    if not getattr(sys, "frozen", False) and os.access(local_dir, os.W_OK) and not str(local_dir).startswith("/opt/"):
        return local_dir / "paralogy.db"
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    elif sys.platform == "darwin":
        base = Path.home() / "Library/Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    target_dir = base / "Paralogy"
    target_dir.mkdir(parents=True, exist_ok=True)
    return target_dir / "paralogy.db"


class ParalogyDB:
    def __init__(self, db_path: str | Path | None = None):
        if db_path is None:
            db_path = _default_db_path()
        self.db_path = str(db_path)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._init_schema()
        self._seed_defaults()
        self.process_due_recurring()

    def close(self) -> None:
        self.conn.close()

    def _init_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                icon TEXT NOT NULL DEFAULT 'cash',
                initial_balance REAL NOT NULL DEFAULT 0.0,
                sort_order INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL CHECK(type IN ('expense', 'income')),
                icon TEXT NOT NULL DEFAULT 'food',
                color_hex TEXT NOT NULL DEFAULT '#3378D0',
                sort_order INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL CHECK(type IN ('expense', 'income', 'transfer')),
                amount REAL NOT NULL CHECK(amount > 0),
                category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
                account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
                to_account_id INTEGER REFERENCES accounts(id) ON DELETE CASCADE,
                date TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS recurring_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL CHECK(type IN ('expense', 'income')),
                amount REAL NOT NULL CHECK(amount > 0),
                category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
                account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
                frequency TEXT NOT NULL CHECK(frequency IN ('daily', 'weekly', 'monthly', 'yearly')),
                next_date TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            );
            """
        )
        self.conn.commit()

    def _seed_defaults(self) -> None:
        cur = self.conn.cursor()
        cur.executemany("INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)", DEFAULT_SETTINGS)
        if cur.execute("SELECT COUNT(*) FROM accounts").fetchone()[0] == 0:
            cur.executemany(
                "INSERT INTO accounts(name, icon, initial_balance, sort_order) VALUES (?, ?, ?, ?)",
                DEFAULT_ACCOUNTS,
            )
        if cur.execute("SELECT COUNT(*) FROM categories").fetchone()[0] == 0:
            cur.executemany(
                "INSERT INTO categories(name, type, icon, color_hex, sort_order) VALUES (?, 'expense', ?, ?, ?)",
                DEFAULT_EXPENSE_CATEGORIES,
            )
            cur.executemany(
                "INSERT INTO categories(name, type, icon, color_hex, sort_order) VALUES (?, 'income', ?, ?, ?)",
                DEFAULT_INCOME_CATEGORIES,
            )
        else:
            # Eski yeşil varsayılan Maaş rengi varsa yeni maviye güncelle
            cur.execute("UPDATE categories SET color_hex = '#3378D0' WHERE name = 'Maaş' AND color_hex = '#4CAF78'")
        self.conn.commit()

    # --- Settings ---
    def get_setting(self, key: str, default: str = "") -> str:
        row = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO settings(key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, str(value)),
        )
        self.conn.commit()

    # --- Accounts ---
    def get_accounts(self) -> list[dict[str, Any]]:
        rows = self.conn.execute("SELECT * FROM accounts ORDER BY sort_order, id").fetchall()
        return [dict(r) for r in rows]

    def add_account(self, name: str, icon: str = "cash", initial_balance: float = 0.0) -> int:
        order = self.conn.execute("SELECT COALESCE(MAX(sort_order), -1) + 1 FROM accounts").fetchone()[0]
        cur = self.conn.execute(
            "INSERT INTO accounts(name, icon, initial_balance, sort_order) VALUES (?, ?, ?, ?)",
            (name.strip(), icon, float(initial_balance), order),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def update_account(self, account_id: int, name: str, icon: str, initial_balance: float) -> None:
        self.conn.execute(
            "UPDATE accounts SET name = ?, icon = ?, initial_balance = ? WHERE id = ?",
            (name.strip(), icon, float(initial_balance), account_id),
        )
        self.conn.commit()

    def delete_account(self, account_id: int) -> None:
        self.conn.execute("DELETE FROM accounts WHERE id = ?", (account_id,))
        self.conn.commit()

    def get_account_balance(self, account_id: int | None = None, up_to_date: str | None = None) -> float:
        """Hesabın (veya tüm hesapların) toplam veya belirli tarihe kadarki bakiyesini hesaplar."""
        date_clause = " AND date <= ?" if up_to_date else ""
        d_args = (up_to_date,) if up_to_date else ()

        if account_id is None:
            init_sum = self.conn.execute("SELECT COALESCE(SUM(initial_balance), 0) FROM accounts").fetchone()[0]
            inc = self.conn.execute(
                f"SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'income'{date_clause}", d_args
            ).fetchone()[0]
            exp = self.conn.execute(
                f"SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'expense'{date_clause}", d_args
            ).fetchone()[0]
            return float(init_sum + inc - exp)

        row = self.conn.execute("SELECT initial_balance FROM accounts WHERE id = ?", (account_id,)).fetchone()
        if not row:
            return 0.0
        bal = float(row["initial_balance"])
        inc = self.conn.execute(
            f"SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'income' AND account_id = ?{date_clause}",
            (account_id, *d_args),
        ).fetchone()[0]
        exp = self.conn.execute(
            f"SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'expense' AND account_id = ?{date_clause}",
            (account_id, *d_args),
        ).fetchone()[0]
        tr_out = self.conn.execute(
            f"SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'transfer' AND account_id = ?{date_clause}",
            (account_id, *d_args),
        ).fetchone()[0]
        tr_in = self.conn.execute(
            f"SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'transfer' AND to_account_id = ?{date_clause}",
            (account_id, *d_args),
        ).fetchone()[0]
        return float(bal + inc - exp - tr_out + tr_in)

    # --- Categories ---
    def get_categories(self, cat_type: str | None = None) -> list[dict[str, Any]]:
        if cat_type:
            rows = self.conn.execute(
                "SELECT * FROM categories WHERE type = ? ORDER BY sort_order, id",
                (cat_type,),
            ).fetchall()
        else:
            rows = self.conn.execute("SELECT * FROM categories ORDER BY type, sort_order, id").fetchall()
        return [dict(r) for r in rows]

    def add_category(self, name: str, cat_type: str, icon: str, color_hex: str) -> int:
        order = self.conn.execute(
            "SELECT COALESCE(MAX(sort_order), -1) + 1 FROM categories WHERE type = ?", (cat_type,)
        ).fetchone()[0]
        cur = self.conn.execute(
            "INSERT INTO categories(name, type, icon, color_hex, sort_order) VALUES (?, ?, ?, ?, ?)",
            (name.strip(), cat_type, icon, color_hex, order),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def update_category(self, category_id: int, name: str, icon: str, color_hex: str) -> None:
        self.conn.execute(
            "UPDATE categories SET name = ?, icon = ?, color_hex = ? WHERE id = ?",
            (name.strip(), icon, color_hex, category_id),
        )
        self.conn.commit()

    def delete_category(self, category_id: int) -> None:
        self.conn.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self.conn.commit()

    # --- Recurring Rules (Yinelenen Kayıtlar) ---
    def add_recurring_rule(
        self,
        tx_type: str,
        amount: float,
        account_id: int,
        category_id: int | None,
        frequency: str,
        next_date: str,
        note: str = "",
    ) -> int:
        cur = self.conn.execute(
            """
            INSERT INTO recurring_rules(type, amount, category_id, account_id, frequency, next_date, note)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (tx_type, round(float(amount), 2), category_id, account_id, frequency, next_date, note.strip()),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def get_recurring_rules(self) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            """
            SELECT r.*, c.name AS category_name, a.name AS account_name
            FROM recurring_rules r
            LEFT JOIN categories c ON r.category_id = c.id
            LEFT JOIN accounts a ON r.account_id = a.id
            ORDER BY r.next_date, r.id
            """
        ).fetchall()
        return [dict(r) for r in rows]

    def delete_recurring_rule(self, rule_id: int) -> None:
        self.conn.execute("DELETE FROM recurring_rules WHERE id = ?", (rule_id,))
        self.conn.commit()

    def process_due_recurring(self, today: date | None = None) -> int:
        """Vadesi gelmiş yinelenen kayıtları otomatik işleme dönüştürür."""
        if self.get_setting("recurring_enabled", "1") != "1":
            return 0
        ref = today or date.today()
        ref_iso = ref.isoformat()
        rules = self.conn.execute("SELECT * FROM recurring_rules WHERE next_date <= ?", (ref_iso,)).fetchall()
        created = 0
        for r in rules:
            nxt = date.fromisoformat(r["next_date"])
            while nxt <= ref:
                self.add_transaction(
                    r["type"],
                    r["amount"],
                    r["account_id"],
                    nxt.isoformat(),
                    category_id=r["category_id"],
                    note=f"{r['note']} (Yinelenen)".strip(),
                )
                created += 1
                nxt = advance_recurring_date(nxt, r["frequency"])
            self.conn.execute("UPDATE recurring_rules SET next_date = ? WHERE id = ?", (nxt.isoformat(), r["id"]))
        if created:
            self.conn.commit()
        return created

    # --- Transactions ---
    def add_transaction(
        self,
        tx_type: str,
        amount: float,
        account_id: int,
        tx_date: str,
        category_id: int | None = None,
        to_account_id: int | None = None,
        note: str = "",
    ) -> int:
        if amount <= 0:
            raise ValueError("Tutar sıfırdan büyük olmalıdır.")
        if tx_type == "transfer" and account_id == to_account_id:
            raise ValueError("Kaynak ve hedef hesap aynı olamaz.")
        now_iso = datetime.now().isoformat(timespec="seconds")
        cur = self.conn.execute(
            """
            INSERT INTO transactions(type, amount, category_id, account_id, to_account_id, date, note, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (tx_type, round(float(amount), 2), category_id, account_id, to_account_id, tx_date, note.strip(), now_iso),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def update_transaction(
        self,
        tx_id: int,
        tx_type: str,
        amount: float,
        account_id: int,
        tx_date: str,
        category_id: int | None = None,
        to_account_id: int | None = None,
        note: str = "",
    ) -> None:
        if amount <= 0:
            raise ValueError("Tutar sıfırdan büyük olmalıdır.")
        self.conn.execute(
            """
            UPDATE transactions
            SET type = ?, amount = ?, category_id = ?, account_id = ?, to_account_id = ?, date = ?, note = ?
            WHERE id = ?
            """,
            (tx_type, round(float(amount), 2), category_id, account_id, to_account_id, tx_date, note.strip(), tx_id),
        )
        self.conn.commit()

    def delete_transaction(self, tx_id: int) -> None:
        self.conn.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
        self.conn.commit()

    def get_transactions(
        self,
        period_type: str = "month",
        ref_date: date | None = None,
        account_id: int | None = None,
        custom_range: tuple[str, str] | None = None,
    ) -> list[dict[str, Any]]:
        ref = ref_date or date.today()
        fd_week = int(self.get_setting("first_day_week", "0") or 0)
        fd_month = int(self.get_setting("first_day_month", "1") or 1)
        start, end = period_date_range(period_type, ref, fd_week, fd_month, custom_range)
        clauses: list[str] = []
        params: list[Any] = []

        if start and end:
            clauses.append("t.date BETWEEN ? AND ?")
            params.extend([start, end])
        if account_id is not None:
            clauses.append("(t.account_id = ? OR t.to_account_id = ?)")
            params.extend([account_id, account_id])

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT t.*,
                   c.name AS category_name,
                   c.icon AS category_icon,
                   c.color_hex AS category_color,
                   a.name AS account_name,
                   ta.name AS to_account_name
            FROM transactions t
            LEFT JOIN categories c ON t.category_id = c.id
            LEFT JOIN accounts a ON t.account_id = a.id
            LEFT JOIN accounts ta ON t.to_account_id = ta.id
            {where_sql}
            ORDER BY t.date DESC, t.id DESC
        """
        rows = self.conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def search_transactions(self, query: str, account_id: int | None = None) -> list[dict[str, Any]]:
        from theme import localize_account, localize_category

        q = query.strip().lower()
        all_txs = self.get_transactions("all", account_id=account_id)
        if not q:
            return all_txs
        result = []
        for tx in all_txs:
            cname = tx.get("category_name") or ("Transfer" if tx["type"] == "transfer" else "")
            aname = tx.get("account_name") or ""
            taname = tx.get("to_account_name") or ""
            hay = " ".join([
                tx.get("note") or "",
                cname,
                localize_category(cname, "en") if cname else "",
                aname,
                localize_account(aname, "en") if aname else "",
                taname,
                localize_account(taname, "en") if taname else "",
                f"{tx['amount']:g}",
                f"{tx['amount']:.2f}",
                tx["date"],
            ]).lower()
            if q in hay:
                result.append(tx)
        return result

    def get_period_summary(
        self,
        period_type: str = "month",
        ref_date: date | None = None,
        account_id: int | None = None,
        custom_range: tuple[str, str] | None = None,
    ) -> dict[str, Any]:
        ref = ref_date or date.today()
        fd_week = int(self.get_setting("first_day_week", "0") or 0)
        fd_month = int(self.get_setting("first_day_month", "1") or 1)
        start, end = period_date_range(period_type, ref, fd_week, fd_month, custom_range)

        txs = self.get_transactions(period_type, ref, account_id, custom_range)
        total_income = 0.0
        total_expense = 0.0
        tr_delta = 0.0
        expense_by_cat: dict[int, float] = {}

        for tx in txs:
            if tx["type"] == "income":
                total_income += tx["amount"]
            elif tx["type"] == "expense":
                total_expense += tx["amount"]
                cid = tx["category_id"]
                if cid is not None:
                    expense_by_cat[cid] = expense_by_cat.get(cid, 0.0) + tx["amount"]
            elif tx["type"] == "transfer" and account_id is not None:
                if tx["to_account_id"] == account_id:
                    tr_delta += tx["amount"]
                elif tx["account_id"] == account_id:
                    tr_delta -= tx["amount"]

        carry_over = self.get_setting("carry_over", "1") == "1"
        if carry_over or period_type == "all":
            balance = self.get_account_balance(account_id)
        else:
            balance = total_income - total_expense + tr_delta

        return {
            "income": round(total_income, 2),
            "expense": round(total_expense, 2),
            "balance": round(balance, 2),
            "start_date": start,
            "end_date": end,
            "expense_by_category": expense_by_cat,
            "transactions": txs,
        }

    def clear_all_data(self) -> None:
        """Tüm işlemleri ve yinelenen kuralları temizler, hesap başlangıç bakiyelerini sıfırlar."""
        self.conn.execute("DELETE FROM transactions")
        self.conn.execute("DELETE FROM recurring_rules")
        self.conn.execute("UPDATE accounts SET initial_balance = 0.0")
        self.conn.commit()

    # --- Export / Import ---
    def export_csv(self, file_path: str | Path) -> int:
        txs = self.get_transactions(period_type="all")
        with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Tarih", "Tür", "Hesap", "Hedef Hesap", "Kategori", "Tutar", "Not"])
            for tx in txs:
                writer.writerow([
                    tx["date"],
                    tx["type"],
                    tx["account_name"] or "",
                    tx["to_account_name"] or "",
                    tx["category_name"] or ("Transfer" if tx["type"] == "transfer" else ""),
                    f"{tx['amount']:.2f}",
                    tx["note"],
                ])
        return len(txs)

    def export_json(self, file_path: str | Path) -> dict[str, Any]:
        settings_map = {
            r["key"]: r["value"]
            for r in self.conn.execute("SELECT key, value FROM settings WHERE key != 'pin_code'").fetchall()
        }
        payload = {
            "version": BACKUP_VERSION,
            "exported_at": datetime.now().isoformat(timespec="seconds"),
            "currency": self.get_setting("currency", "TRY"),
            "theme": self.get_setting("theme", "light"),
            "settings": settings_map,
            "accounts": self.get_accounts(),
            "categories": self.get_categories(),
            "transactions": [
                dict(r) for r in self.conn.execute("SELECT * FROM transactions ORDER BY id").fetchall()
            ],
            "recurring_rules": [
                dict(r) for r in self.conn.execute("SELECT * FROM recurring_rules ORDER BY id").fetchall()
            ],
        }
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return payload

    def import_json(self, file_path: str | Path) -> int:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if data.get("version") != BACKUP_VERSION:
            raise ValueError("Desteklenmeyen yedek dosyası formatı.")

        cur = self.conn.cursor()
        cur.execute("DELETE FROM recurring_rules")
        cur.execute("DELETE FROM transactions")
        cur.execute("DELETE FROM categories")
        cur.execute("DELETE FROM accounts")

        for acc in data.get("accounts", []):
            cur.execute(
                "INSERT INTO accounts(id, name, icon, initial_balance, sort_order) VALUES (?, ?, ?, ?, ?)",
                (acc["id"], acc["name"], acc.get("icon", "cash"), float(acc.get("initial_balance", 0.0)), int(acc.get("sort_order", 0))),
            )
        for cat in data.get("categories", []):
            cur.execute(
                "INSERT INTO categories(id, name, type, icon, color_hex, sort_order) VALUES (?, ?, ?, ?, ?, ?)",
                (cat["id"], cat["name"], cat["type"], cat.get("icon", "food"), cat.get("color_hex", "#3378D0"), int(cat.get("sort_order", 0))),
            )
        txs = data.get("transactions", [])
        for tx in txs:
            cur.execute(
                """
                INSERT INTO transactions(id, type, amount, category_id, account_id, to_account_id, date, note, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    tx["id"],
                    tx["type"],
                    float(tx["amount"]),
                    tx.get("category_id"),
                    tx["account_id"],
                    tx.get("to_account_id"),
                    tx["date"],
                    tx.get("note", ""),
                    tx.get("created_at", datetime.now().isoformat(timespec="seconds")),
                ),
            )
        for r in data.get("recurring_rules", []):
            cur.execute(
                """
                INSERT INTO recurring_rules(id, type, amount, category_id, account_id, frequency, next_date, note)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    r["id"],
                    r["type"],
                    float(r["amount"]),
                    r.get("category_id"),
                    r["account_id"],
                    r.get("frequency", "monthly"),
                    r["next_date"],
                    r.get("note", ""),
                ),
            )
        for k, v in data.get("settings", {}).items():
            if k != "pin_code":
                self.set_setting(k, str(v))
        if "currency" in data:
            self.set_setting("currency", data["currency"])
        self.conn.commit()
        return len(txs)
