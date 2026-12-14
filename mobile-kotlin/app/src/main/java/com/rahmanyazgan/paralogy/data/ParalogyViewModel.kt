package com.rahmanyazgan.paralogy.data

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import java.time.LocalDate

data class ParalogyUiState(
    val theme: String = "light",
    val currency: String = "TRY",
    val language: String = "tr",
    val budgetEnabled: Boolean = false,
    val budgetAmount: Double = 0.0,
    val carryOver: Boolean = true,
    val recurringEnabled: Boolean = true,
    val firstDayWeek: Int = 0,
    val firstDayMonth: Int = 1,
    val pinCode: String = "",
    val unlocked: Boolean = true,
    val periodType: PeriodType = PeriodType.MONTH,
    val refDate: LocalDate = LocalDate.now(),
    val customRange: Pair<String, String>? = null,
    val selectedAccountId: Long? = null,
    val showingList: Boolean = false,
    val searchQuery: String = "",
    val accounts: List<Account> = emptyList(),
    val accountBalances: Map<Long, Double> = emptyMap(),
    val expenseCategories: List<Category> = emptyList(),
    val incomeCategories: List<Category> = emptyList(),
    val recurringRules: List<RecurringRule> = emptyList(),
    val summary: PeriodSummary = PeriodSummary(),
    val visibleTransactions: List<TransactionItem> = emptyList(),
)

class ParalogyViewModel(app: Application) : AndroidViewModel(app) {
    private val db = ParalogyDbHelper(app)
    private val initialPin = db.getSetting("pin_code", "")
    private val _state = MutableStateFlow(ParalogyUiState(pinCode = initialPin, unlocked = initialPin.isEmpty()))
    val state: StateFlow<ParalogyUiState> = _state.asStateFlow()

    init {
        refresh()
    }

    fun refresh() {
        db.processDueRecurring()
        val cur = _state.value
        val theme = db.getSetting("theme", "light")
        val currency = db.getSetting("currency", "TRY")
        val lang = db.getSetting("language", "tr")
        val budgetEnabled = db.getSetting("budget_enabled", "0") == "1"
        val budgetAmount = db.getSetting("budget_amount", "0").toDoubleOrNull() ?: 0.0
        val carryOver = db.getSetting("carry_over", "1") == "1"
        val recEnabled = db.getSetting("recurring_enabled", "1") == "1"
        val fdw = db.getSetting("first_day_week", "0").toIntOrNull() ?: 0
        val fdm = db.getSetting("first_day_month", "1").toIntOrNull() ?: 1
        val pin = db.getSetting("pin_code", "")

        val accounts = db.getAccounts()
        val balances = accounts.associate { it.id to db.getAccountBalance(it.id) }
        val expCats = db.getCategories("expense")
        val incCats = db.getCategories("income")
        val rules = db.getRecurringRules()
        val summary = db.getPeriodSummary(cur.periodType, cur.refDate, cur.selectedAccountId, cur.customRange)
        val txs = if (cur.searchQuery.isNotBlank()) {
            db.searchTransactions(cur.searchQuery, cur.selectedAccountId)
        } else summary.transactions

        _state.update {
            it.copy(
                theme = theme,
                currency = currency,
                language = lang,
                budgetEnabled = budgetEnabled,
                budgetAmount = budgetAmount,
                carryOver = carryOver,
                recurringEnabled = recEnabled,
                firstDayWeek = fdw,
                firstDayMonth = fdm,
                pinCode = pin,
                accounts = accounts,
                accountBalances = balances,
                expenseCategories = expCats,
                incomeCategories = incCats,
                recurringRules = rules,
                summary = summary,
                visibleTransactions = txs,
            )
        }
    }

    fun unlockWithPin(entered: String): Boolean {
        if (entered == _state.value.pinCode) {
            _state.update { it.copy(unlocked = true) }
            return true
        }
        return false
    }

    fun toggleList() = _state.update { it.copy(showingList = !it.showingList) }

    fun setSearchQuery(q: String) {
        _state.update { it.copy(searchQuery = q, showingList = if (q.isNotBlank()) true else it.showingList) }
        refresh()
    }

    fun selectAccount(accountId: Long?) {
        _state.update { it.copy(selectedAccountId = accountId) }
        refresh()
    }

    fun setPeriodType(type: PeriodType, customRange: Pair<String, String>? = null) {
        _state.update { it.copy(periodType = type, refDate = LocalDate.now(), customRange = customRange) }
        refresh()
    }

    fun shiftPeriod(delta: Int) {
        _state.update { s ->
            val next = when (s.periodType) {
                PeriodType.DAY -> s.refDate.plusDays(delta.toLong())
                PeriodType.WEEK -> s.refDate.plusWeeks(delta.toLong())
                PeriodType.MONTH -> s.refDate.plusMonths(delta.toLong())
                PeriodType.YEAR -> s.refDate.plusYears(delta.toLong())
                PeriodType.ALL, PeriodType.CUSTOM -> s.refDate
            }
            s.copy(refDate = next)
        }
        refresh()
    }

    fun toggleTheme() {
        val next = if (_state.value.theme == "light") "dark" else "light"
        db.setSetting("theme", next)
        refresh()
    }

    fun setCurrency(code: String) {
        db.setSetting("currency", code)
        refresh()
    }

    fun setLanguage(lang: String) {
        db.setSetting("language", lang)
        refresh()
    }

    fun setBudget(enabled: Boolean, amount: Double) {
        db.setSetting("budget_enabled", if (enabled) "1" else "0")
        db.setSetting("budget_amount", amount.toString())
        refresh()
    }

    fun setCarryOver(enabled: Boolean) {
        db.setSetting("carry_over", if (enabled) "1" else "0")
        refresh()
    }

    fun setRecurringEnabled(enabled: Boolean) {
        db.setSetting("recurring_enabled", if (enabled) "1" else "0")
        refresh()
    }

    fun setFirstDayWeek(day: Int) {
        db.setSetting("first_day_week", day.toString())
        refresh()
    }

    fun setFirstDayMonth(day: Int) {
        db.setSetting("first_day_month", day.coerceIn(1, 28).toString())
        refresh()
    }

    fun setPinCode(pin: String) {
        db.setSetting("pin_code", pin)
        _state.update { it.copy(pinCode = pin, unlocked = true) }
        refresh()
    }

    fun saveTransaction(
        editId: Long?,
        type: String,
        amount: Double,
        accountId: Long,
        date: String,
        categoryId: Long?,
        toAccountId: Long? = null,
        note: String = "",
        recurringFreq: String = "",
    ) {
        if (editId == null) {
            db.addTransaction(type, amount, accountId, date, categoryId, toAccountId, note)
            if (recurringFreq.isNotBlank() && _state.value.recurringEnabled) {
                val nextDt = advanceRecurringDate(LocalDate.parse(date), recurringFreq)
                db.addRecurringRule(type, amount, accountId, categoryId, recurringFreq, nextDt.toString(), note)
            }
        } else {
            db.updateTransaction(editId, type, amount, accountId, date, categoryId, toAccountId, note)
        }
        refresh()
    }

    fun deleteTransaction(id: Long) {
        db.deleteTransaction(id)
        refresh()
    }

    fun deleteRecurringRule(id: Long) {
        db.deleteRecurringRule(id)
        refresh()
    }

    fun saveCategory(editId: Long?, name: String, type: String, icon: String, colorHex: String) {
        if (editId == null) db.addCategory(name, type, icon, colorHex)
        else db.updateCategory(editId, name, icon, colorHex)
        refresh()
    }

    fun deleteCategory(id: Long) {
        db.deleteCategory(id)
        refresh()
    }

    fun saveAccount(editId: Long?, name: String, initialBalance: Double) {
        if (editId == null) db.addAccount(name, "card", initialBalance)
        else db.updateAccount(editId, name, "card", initialBalance)
        refresh()
    }

    fun deleteAccount(id: Long) {
        if (_state.value.accounts.size > 1) {
            if (_state.value.selectedAccountId == id) _state.update { it.copy(selectedAccountId = null) }
            db.deleteAccount(id)
            refresh()
        }
    }

    fun clearAllData() {
        db.clearAllData()
        refresh()
    }

    fun exportCsv(): String = db.exportCsvString()
    fun exportJson(): String = db.exportJsonString()
    fun importJson(raw: String): Int {
        val count = db.importJsonString(raw)
        refresh()
        return count
    }
}
