package com.rahmanyazgan.paralogy.data

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import org.json.JSONArray
import org.json.JSONObject
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter
import kotlin.math.roundToLong

class ParalogyDbHelper(context: Context) : SQLiteOpenHelper(context, "paralogy.db", null, 2) {

    override fun onConfigure(db: SQLiteDatabase) {
        super.onConfigure(db)
        db.setForeignKeyConstraintsEnabled(true)
    }

    override fun onCreate(db: SQLiteDatabase) {
        createTables(db)
        seedDefaults(db)
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        createTables(db)
        seedMissingSettings(db)
        db.execSQL("UPDATE categories SET color_hex = '#3378D0' WHERE name = 'Maaş' AND color_hex = '#4CAF78'")
    }

    private fun createTables(db: SQLiteDatabase) {
        db.execSQL(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """.trimIndent()
        )
        db.execSQL(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                icon TEXT NOT NULL DEFAULT 'cash',
                initial_balance REAL NOT NULL DEFAULT 0.0,
                sort_order INTEGER NOT NULL DEFAULT 0
            )
            """.trimIndent()
        )
        db.execSQL(
            """
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL CHECK(type IN ('expense', 'income')),
                icon TEXT NOT NULL DEFAULT 'food',
                color_hex TEXT NOT NULL DEFAULT '#3378D0',
                sort_order INTEGER NOT NULL DEFAULT 0
            )
            """.trimIndent()
        )
        db.execSQL(
            """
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
            )
            """.trimIndent()
        )
        db.execSQL(
            """
            CREATE TABLE IF NOT EXISTS recurring_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL CHECK(type IN ('expense', 'income')),
                amount REAL NOT NULL CHECK(amount > 0),
                category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
                account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
                frequency TEXT NOT NULL CHECK(frequency IN ('daily', 'weekly', 'monthly', 'yearly')),
                next_date TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            )
            """.trimIndent()
        )
    }

    private fun seedMissingSettings(db: SQLiteDatabase) {
        listOf(
            "theme" to "light",
            "currency" to "TRY",
            "language" to "tr",
            "budget_enabled" to "0",
            "budget_amount" to "0",
            "carry_over" to "1",
            "recurring_enabled" to "1",
            "first_day_week" to "0",
            "first_day_month" to "1",
            "pin_code" to "",
        ).forEach { (k, v) ->
            db.insertWithOnConflict(
                "settings", null,
                ContentValues().apply { put("key", k); put("value", v) },
                SQLiteDatabase.CONFLICT_IGNORE
            )
        }
    }

    private fun seedDefaults(db: SQLiteDatabase) {
        seedMissingSettings(db)
        listOf(
            Triple("Nakit", "cash", 0),
            Triple("Ödeme Kartı", "card", 1),
        ).forEach { (name, icon, order) ->
            db.insert("accounts", null, ContentValues().apply {
                put("name", name); put("icon", icon); put("initial_balance", 0.0); put("sort_order", order)
            })
        }
        val expenses = listOf(
            Triple("Spor", "sports", "#4BA89C"),
            Triple("Ev", "home", "#5C9CE6"),
            Triple("Eğlence", "entertainment", "#E89D54"),
            Triple("Restoran", "restaurant", "#6BB384"),
            Triple("Giyim", "clothes", "#9E72B8"),
            Triple("Tuvalet malzemesi", "toiletry", "#6D7AA8"),
            Triple("Ulaşım", "transport", "#EE7B7B"),
            Triple("Araba", "car", "#7A8599"),
            Triple("Hediyeler", "gift", "#B39DA4"),
            Triple("Haberleşme", "phone", "#9B86A8"),
            Triple("Sağlık", "health", "#E05252"),
            Triple("Evcil Hayvanlar", "pets", "#5CB08B"),
            Triple("Gıda", "food", "#F080A8"),
            Triple("Taksi", "taxi", "#E5A91A"),
            Triple("Faturalar", "bills", "#D4AC2B"),
        )
        expenses.forEachIndexed { idx, (name, icon, color) ->
            db.insert("categories", null, ContentValues().apply {
                put("name", name); put("type", "expense"); put("icon", icon)
                put("color_hex", color); put("sort_order", idx)
            })
        }
        val incomes = listOf(
            Triple("Maaş", "salary", "#3378D0"),
            Triple("Mevduatlar", "deposits", "#4BA89C"),
            Triple("Tasarruf", "savings", "#E57A9E"),
        )
        incomes.forEachIndexed { idx, (name, icon, color) ->
            db.insert("categories", null, ContentValues().apply {
                put("name", name); put("type", "income"); put("icon", icon)
                put("color_hex", color); put("sort_order", idx)
            })
        }
    }

    // --- Settings ---
    fun getSetting(key: String, default: String = ""): String {
        readableDatabase.rawQuery("SELECT value FROM settings WHERE key = ?", arrayOf(key)).use { c ->
            return if (c.moveToFirst()) c.getString(0) else default
        }
    }

    fun setSetting(key: String, value: String) {
        writableDatabase.insertWithOnConflict(
            "settings", null,
            ContentValues().apply { put("key", key); put("value", value) },
            SQLiteDatabase.CONFLICT_REPLACE
        )
    }

    // --- Accounts ---
    fun getAccounts(): List<Account> {
        val list = mutableListOf<Account>()
        readableDatabase.rawQuery("SELECT id, name, icon, initial_balance, sort_order FROM accounts ORDER BY sort_order, id", null).use { c ->
            while (c.moveToNext()) {
                list.add(Account(c.getLong(0), c.getString(1), c.getString(2), c.getDouble(3), c.getInt(4)))
            }
        }
        return list
    }

    fun addAccount(name: String, icon: String = "card", initialBalance: Double = 0.0): Long {
        val order = queryDouble("SELECT COALESCE(MAX(sort_order), -1) + 1 FROM accounts").toInt()
        return writableDatabase.insert("accounts", null, ContentValues().apply {
            put("name", name.trim()); put("icon", icon); put("initial_balance", initialBalance); put("sort_order", order)
        })
    }

    fun updateAccount(id: Long, name: String, icon: String, initialBalance: Double) {
        writableDatabase.update("accounts", ContentValues().apply {
            put("name", name.trim()); put("icon", icon); put("initial_balance", initialBalance)
        }, "id = ?", arrayOf(id.toString()))
    }

    fun deleteAccount(accountId: Long) {
        writableDatabase.delete("accounts", "id = ?", arrayOf(accountId.toString()))
    }

    fun getAccountBalance(accountId: Long? = null): Double {
        if (accountId == null) {
            val initSum = queryDouble("SELECT COALESCE(SUM(initial_balance), 0) FROM accounts")
            val inc = queryDouble("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'income'")
            val exp = queryDouble("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'expense'")
            return initSum + inc - exp
        }
        val a = arrayOf(accountId.toString())
        val initBal = queryDouble("SELECT COALESCE(initial_balance, 0) FROM accounts WHERE id = ?", a)
        val inc = queryDouble("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'income' AND account_id = ?", a)
        val exp = queryDouble("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'expense' AND account_id = ?", a)
        val trOut = queryDouble("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'transfer' AND account_id = ?", a)
        val trIn = queryDouble("SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE type = 'transfer' AND to_account_id = ?", a)
        return initBal + inc - exp - trOut + trIn
    }

    // --- Categories ---
    fun getCategories(type: String? = null): List<Category> {
        val list = mutableListOf<Category>()
        val sql = if (type != null) {
            "SELECT id, name, type, icon, color_hex, sort_order FROM categories WHERE type = ? ORDER BY sort_order, id"
        } else {
            "SELECT id, name, type, icon, color_hex, sort_order FROM categories ORDER BY type, sort_order, id"
        }
        val args = if (type != null) arrayOf(type) else null
        readableDatabase.rawQuery(sql, args).use { c ->
            while (c.moveToNext()) {
                list.add(Category(c.getLong(0), c.getString(1), c.getString(2), c.getString(3), c.getString(4), c.getInt(5)))
            }
        }
        return list
    }

    fun addCategory(name: String, type: String, icon: String, colorHex: String): Long {
        val order = queryDouble("SELECT COALESCE(MAX(sort_order), -1) + 1 FROM categories WHERE type = ?", arrayOf(type)).toInt()
        return writableDatabase.insert("categories", null, ContentValues().apply {
            put("name", name.trim()); put("type", type); put("icon", icon)
            put("color_hex", colorHex); put("sort_order", order)
        })
    }

    fun updateCategory(id: Long, name: String, icon: String, colorHex: String) {
        writableDatabase.update("categories", ContentValues().apply {
            put("name", name.trim()); put("icon", icon); put("color_hex", colorHex)
        }, "id = ?", arrayOf(id.toString()))
    }

    fun deleteCategory(id: Long) {
        writableDatabase.delete("categories", "id = ?", arrayOf(id.toString()))
    }

    // --- Recurring Rules ---
    fun addRecurringRule(
        type: String,
        amount: Double,
        accountId: Long,
        categoryId: Long?,
        frequency: String,
        nextDate: String,
        note: String = "",
    ): Long {
        val rounded = (amount * 100.0).roundToLong() / 100.0
        return writableDatabase.insert("recurring_rules", null, ContentValues().apply {
            put("type", type); put("amount", rounded)
            if (categoryId != null) put("category_id", categoryId) else putNull("category_id")
            put("account_id", accountId); put("frequency", frequency)
            put("next_date", nextDate); put("note", note.trim())
        })
    }

    fun getRecurringRules(): List<RecurringRule> {
        val list = mutableListOf<RecurringRule>()
        val sql = """
            SELECT r.id, r.type, r.amount, r.category_id, r.account_id, r.frequency, r.next_date, r.note,
                   c.name, a.name
            FROM recurring_rules r
            LEFT JOIN categories c ON r.category_id = c.id
            LEFT JOIN accounts a ON r.account_id = a.id
            ORDER BY r.next_date, r.id
        """.trimIndent()
        readableDatabase.rawQuery(sql, null).use { c ->
            while (c.moveToNext()) {
                list.add(
                    RecurringRule(
                        id = c.getLong(0), type = c.getString(1), amount = c.getDouble(2),
                        categoryId = if (c.isNull(3)) null else c.getLong(3),
                        accountId = c.getLong(4), frequency = c.getString(5),
                        nextDate = c.getString(6), note = c.getString(7),
                        categoryName = if (c.isNull(8)) null else c.getString(8),
                        accountName = if (c.isNull(9)) null else c.getString(9),
                    )
                )
            }
        }
        return list
    }

    fun deleteRecurringRule(id: Long) {
        writableDatabase.delete("recurring_rules", "id = ?", arrayOf(id.toString()))
    }

    fun processDueRecurring(today: LocalDate = LocalDate.now()): Int {
        if (getSetting("recurring_enabled", "1") != "1") return 0
        val refIso = today.toString()
        val due = mutableListOf<RecurringRule>()
        readableDatabase.rawQuery(
            "SELECT id, type, amount, category_id, account_id, frequency, next_date, note FROM recurring_rules WHERE next_date <= ?",
            arrayOf(refIso)
        ).use { c ->
            while (c.moveToNext()) {
                due.add(
                    RecurringRule(
                        c.getLong(0), c.getString(1), c.getDouble(2),
                        if (c.isNull(3)) null else c.getLong(3),
                        c.getLong(4), c.getString(5), c.getString(6), c.getString(7)
                    )
                )
            }
        }
        var created = 0
        for (r in due) {
            var nxt = LocalDate.parse(r.nextDate)
            while (!nxt.isAfter(today)) {
                addTransaction(
                    r.type, r.amount, r.accountId, nxt.toString(),
                    categoryId = r.categoryId,
                    note = "${r.note} (Yinelenen)".trim()
                )
                created++
                nxt = advanceRecurringDate(nxt, r.frequency)
            }
            writableDatabase.update(
                "recurring_rules",
                ContentValues().apply { put("next_date", nxt.toString()) },
                "id = ?", arrayOf(r.id.toString())
            )
        }
        return created
    }

    // --- Transactions ---
    fun addTransaction(
        type: String,
        amount: Double,
        accountId: Long,
        date: String,
        categoryId: Long? = null,
        toAccountId: Long? = null,
        note: String = "",
    ): Long {
        val rounded = (amount * 100.0).roundToLong() / 100.0
        val now = LocalDateTime.now().format(DateTimeFormatter.ISO_LOCAL_DATE_TIME).take(19)
        return writableDatabase.insert("transactions", null, ContentValues().apply {
            put("type", type); put("amount", rounded)
            if (categoryId != null) put("category_id", categoryId) else putNull("category_id")
            put("account_id", accountId)
            if (toAccountId != null) put("to_account_id", toAccountId) else putNull("to_account_id")
            put("date", date); put("note", note.trim()); put("created_at", now)
        })
    }

    fun updateTransaction(
        id: Long,
        type: String,
        amount: Double,
        accountId: Long,
        date: String,
        categoryId: Long? = null,
        toAccountId: Long? = null,
        note: String = "",
    ) {
        val rounded = (amount * 100.0).roundToLong() / 100.0
        writableDatabase.update("transactions", ContentValues().apply {
            put("type", type); put("amount", rounded)
            if (categoryId != null) put("category_id", categoryId) else putNull("category_id")
            put("account_id", accountId)
            if (toAccountId != null) put("to_account_id", toAccountId) else putNull("to_account_id")
            put("date", date); put("note", note.trim())
        }, "id = ?", arrayOf(id.toString()))
    }

    fun deleteTransaction(id: Long) {
        writableDatabase.delete("transactions", "id = ?", arrayOf(id.toString()))
    }

    fun getTransactions(
        periodType: PeriodType,
        refDate: LocalDate,
        accountId: Long?,
        customRange: Pair<String, String>? = null,
    ): List<TransactionItem> {
        val fdw = getSetting("first_day_week", "0").toIntOrNull() ?: 0
        val fdm = getSetting("first_day_month", "1").toIntOrNull() ?: 1
        val (start, end) = periodDateRange(periodType, refDate, fdw, fdm, customRange)
        val clauses = mutableListOf<String>()
        val params = mutableListOf<String>()
        if (start != null && end != null) {
            clauses.add("t.date BETWEEN ? AND ?")
            params.add(start); params.add(end)
        }
        if (accountId != null) {
            clauses.add("(t.account_id = ? OR t.to_account_id = ?)")
            params.add(accountId.toString()); params.add(accountId.toString())
        }
        val where = if (clauses.isNotEmpty()) "WHERE ${clauses.joinToString(" AND ")}" else ""
        val sql = """
            SELECT t.id, t.type, t.amount, t.category_id, t.account_id, t.to_account_id,
                   t.date, t.note, t.created_at,
                   c.name, c.icon, c.color_hex, a.name, ta.name
            FROM transactions t
            LEFT JOIN categories c ON t.category_id = c.id
            LEFT JOIN accounts a ON t.account_id = a.id
            LEFT JOIN accounts ta ON t.to_account_id = ta.id
            $where
            ORDER BY t.date DESC, t.id DESC
        """.trimIndent()
        val list = mutableListOf<TransactionItem>()
        readableDatabase.rawQuery(sql, params.toTypedArray()).use { c ->
            while (c.moveToNext()) {
                list.add(
                    TransactionItem(
                        id = c.getLong(0), type = c.getString(1), amount = c.getDouble(2),
                        categoryId = if (c.isNull(3)) null else c.getLong(3),
                        accountId = c.getLong(4),
                        toAccountId = if (c.isNull(5)) null else c.getLong(5),
                        date = c.getString(6), note = c.getString(7), createdAt = c.getString(8),
                        categoryName = if (c.isNull(9)) null else c.getString(9),
                        categoryIcon = if (c.isNull(10)) null else c.getString(10),
                        categoryColor = if (c.isNull(11)) null else c.getString(11),
                        accountName = if (c.isNull(12)) null else c.getString(12),
                        toAccountName = if (c.isNull(13)) null else c.getString(13),
                    )
                )
            }
        }
        return list
    }

    fun searchTransactions(query: String, accountId: Long?): List<TransactionItem> {
        val q = query.trim().lowercase()
        val all = getTransactions(PeriodType.ALL, LocalDate.now(), accountId)
        if (q.isEmpty()) return all
        return all.filter { tx ->
            val cname = tx.categoryName ?: if (tx.type == "transfer") "Transfer" else null
            val hay = listOfNotNull(
                tx.note,
                cname,
                cname?.let { localizeCategoryName(it, "en") },
                tx.accountName,
                tx.accountName?.let { localizeAccountName(it, "en") },
                tx.toAccountName,
                tx.toAccountName?.let { localizeAccountName(it, "en") },
                "%.2f".format(tx.amount),
                tx.amount.toLong().toString(),
                tx.date,
            ).joinToString(" ").lowercase()
            hay.contains(q)
        }
    }

    fun getPeriodSummary(
        periodType: PeriodType,
        refDate: LocalDate,
        accountId: Long?,
        customRange: Pair<String, String>? = null,
    ): PeriodSummary {
        val fdw = getSetting("first_day_week", "0").toIntOrNull() ?: 0
        val fdm = getSetting("first_day_month", "1").toIntOrNull() ?: 1
        val (start, end) = periodDateRange(periodType, refDate, fdw, fdm, customRange)

        val txs = getTransactions(periodType, refDate, accountId, customRange)
        var inc = 0.0
        var exp = 0.0
        var trDelta = 0.0
        val byCat = mutableMapOf<Long, Double>()
        for (tx in txs) {
            when (tx.type) {
                "income" -> inc += tx.amount
                "expense" -> {
                    exp += tx.amount
                    tx.categoryId?.let { byCat[it] = (byCat[it] ?: 0.0) + tx.amount }
                }
                "transfer" -> if (accountId != null) {
                    if (tx.toAccountId == accountId) trDelta += tx.amount
                    else if (tx.accountId == accountId) trDelta -= tx.amount
                }
            }
        }
        val carryOver = getSetting("carry_over", "1") == "1"
        val balance = if (carryOver || periodType == PeriodType.ALL) {
            getAccountBalance(accountId)
        } else {
            inc - exp + trDelta
        }
        return PeriodSummary(
            income = inc, expense = exp, balance = balance,
            startDate = start, endDate = end,
            expenseByCategory = byCat, transactions = txs,
        )
    }

    fun clearAllData() {
        val db = writableDatabase
        db.beginTransaction()
        try {
            db.delete("transactions", null, null)
            db.delete("recurring_rules", null, null)
            db.execSQL("UPDATE accounts SET initial_balance = 0.0")
            db.setTransactionSuccessful()
        } finally {
            db.endTransaction()
        }
    }

    // --- Export / Import ---
    fun exportCsvString(): String {
        val sb = StringBuilder("\uFEFFTarih,Tür,Hesap,Hedef Hesap,Kategori,Tutar,Not\n")
        val txs = getTransactions(PeriodType.ALL, LocalDate.now(), null)
        for (tx in txs) {
            val cat = tx.categoryName ?: if (tx.type == "transfer") "Transfer" else ""
            val safeNote = tx.note.replace("\"", "\"\"")
            sb.append("${tx.date},${tx.type},\"${tx.accountName ?: ""}\",\"${tx.toAccountName ?: ""}\",\"$cat\",${"%.2f".format(tx.amount)},\"$safeNote\"\n")
        }
        return sb.toString()
    }

    fun exportJsonString(): String {
        val settingsObj = JSONObject()
        readableDatabase.rawQuery("SELECT key, value FROM settings WHERE key != 'pin_code'", null).use { c ->
            while (c.moveToNext()) settingsObj.put(c.getString(0), c.getString(1))
        }
        val root = JSONObject().apply {
            put("version", BACKUP_VERSION)
            put("exported_at", LocalDateTime.now().format(DateTimeFormatter.ISO_LOCAL_DATE_TIME).take(19))
            put("currency", getSetting("currency", "TRY"))
            put("theme", getSetting("theme", "light"))
            put("settings", settingsObj)
            put("accounts", JSONArray().apply {
                getAccounts().forEach { a ->
                    put(JSONObject().apply {
                        put("id", a.id); put("name", a.name); put("icon", a.icon)
                        put("initial_balance", a.initialBalance); put("sort_order", a.sortOrder)
                    })
                }
            })
            put("categories", JSONArray().apply {
                getCategories().forEach { c ->
                    put(JSONObject().apply {
                        put("id", c.id); put("name", c.name); put("type", c.type)
                        put("icon", c.icon); put("color_hex", c.colorHex); put("sort_order", c.sortOrder)
                    })
                }
            })
            put("transactions", JSONArray().apply {
                getTransactions(PeriodType.ALL, LocalDate.now(), null).reversed().forEach { t ->
                    put(JSONObject().apply {
                        put("id", t.id); put("type", t.type); put("amount", t.amount)
                        put("category_id", t.categoryId ?: JSONObject.NULL)
                        put("account_id", t.accountId)
                        put("to_account_id", t.toAccountId ?: JSONObject.NULL)
                        put("date", t.date); put("note", t.note); put("created_at", t.createdAt)
                    })
                }
            })
            put("recurring_rules", JSONArray().apply {
                getRecurringRules().forEach { r ->
                    put(JSONObject().apply {
                        put("id", r.id); put("type", r.type); put("amount", r.amount)
                        put("category_id", r.categoryId ?: JSONObject.NULL)
                        put("account_id", r.accountId); put("frequency", r.frequency)
                        put("next_date", r.nextDate); put("note", r.note)
                    })
                }
            })
        }
        return root.toString(2)
    }

    fun importJsonString(raw: String): Int {
        val data = JSONObject(raw)
        if (data.optString("version") != BACKUP_VERSION) {
            throw IllegalArgumentException("Desteklenmeyen yedek formatı")
        }
        val db = writableDatabase
        db.beginTransaction()
        try {
            db.delete("recurring_rules", null, null)
            db.delete("transactions", null, null)
            db.delete("categories", null, null)
            db.delete("accounts", null, null)

            val accs = data.optJSONArray("accounts") ?: JSONArray()
            for (i in 0 until accs.length()) {
                val o = accs.getJSONObject(i)
                db.insert("accounts", null, ContentValues().apply {
                    put("id", o.getLong("id")); put("name", o.getString("name"))
                    put("icon", o.optString("icon", "cash"))
                    put("initial_balance", o.optDouble("initial_balance", 0.0))
                    put("sort_order", o.optInt("sort_order", i))
                })
            }
            val cats = data.optJSONArray("categories") ?: JSONArray()
            for (i in 0 until cats.length()) {
                val o = cats.getJSONObject(i)
                db.insert("categories", null, ContentValues().apply {
                    put("id", o.getLong("id")); put("name", o.getString("name"))
                    put("type", o.getString("type")); put("icon", o.optString("icon", "food"))
                    put("color_hex", o.optString("color_hex", "#3378D0"))
                    put("sort_order", o.optInt("sort_order", i))
                })
            }
            val txs = data.optJSONArray("transactions") ?: JSONArray()
            for (i in 0 until txs.length()) {
                val o = txs.getJSONObject(i)
                db.insert("transactions", null, ContentValues().apply {
                    put("id", o.getLong("id")); put("type", o.getString("type"))
                    put("amount", o.getDouble("amount"))
                    if (!o.isNull("category_id")) put("category_id", o.getLong("category_id")) else putNull("category_id")
                    put("account_id", o.getLong("account_id"))
                    if (!o.isNull("to_account_id")) put("to_account_id", o.getLong("to_account_id")) else putNull("to_account_id")
                    put("date", o.getString("date")); put("note", o.optString("note", ""))
                    put("created_at", o.optString("created_at", LocalDateTime.now().toString().take(19)))
                })
            }
            val rules = data.optJSONArray("recurring_rules") ?: JSONArray()
            for (i in 0 until rules.length()) {
                val o = rules.getJSONObject(i)
                db.insert("recurring_rules", null, ContentValues().apply {
                    put("id", o.getLong("id")); put("type", o.getString("type"))
                    put("amount", o.getDouble("amount"))
                    if (!o.isNull("category_id")) put("category_id", o.getLong("category_id")) else putNull("category_id")
                    put("account_id", o.getLong("account_id"))
                    put("frequency", o.optString("frequency", "monthly"))
                    put("next_date", o.getString("next_date"))
                    put("note", o.optString("note", ""))
                })
            }
            data.optJSONObject("settings")?.let { s ->
                val keys = s.keys()
                while (keys.hasNext()) {
                    val k = keys.next()
                    if (k != "pin_code") setSetting(k, s.optString(k))
                }
            }
            if (data.has("currency")) setSetting("currency", data.getString("currency"))
            db.setTransactionSuccessful()
            return txs.length()
        } finally {
            db.endTransaction()
        }
    }

    private fun queryDouble(sql: String, args: Array<String>? = null): Double {
        readableDatabase.rawQuery(sql, args).use { c ->
            return if (c.moveToFirst()) c.getDouble(0) else 0.0
        }
    }
}
