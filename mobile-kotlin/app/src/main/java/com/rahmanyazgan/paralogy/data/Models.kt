package com.rahmanyazgan.paralogy.data

import java.text.DecimalFormat
import java.text.DecimalFormatSymbols
import java.time.DayOfWeek
import java.time.LocalDate
import java.time.temporal.TemporalAdjusters
import java.util.Locale
import kotlin.math.abs
import kotlin.math.roundToLong

const val BACKUP_VERSION = "paralogy_backup_v1"

enum class PeriodType(val labelTr: String, val labelEn: String) {
    DAY("Gün", "Day"),
    WEEK("Hafta", "Week"),
    MONTH("Ay", "Month"),
    YEAR("Yıl", "Year"),
    ALL("Tümü", "All"),
    CUSTOM("Tarih seçin", "Choose date");

    fun label(lang: String = "tr"): String = if (lang == "en") labelEn else labelTr
}

data class Account(
    val id: Long,
    val name: String,
    val icon: String = "cash",
    val initialBalance: Double = 0.0,
    val sortOrder: Int = 0,
)

data class Category(
    val id: Long,
    val name: String,
    val type: String, // "expense" | "income"
    val icon: String,
    val colorHex: String,
    val sortOrder: Int = 0,
)

data class TransactionItem(
    val id: Long,
    val type: String, // "expense" | "income" | "transfer"
    val amount: Double,
    val categoryId: Long?,
    val accountId: Long,
    val toAccountId: Long?,
    val date: String, // YYYY-MM-DD
    val note: String,
    val createdAt: String,
    val categoryName: String? = null,
    val categoryIcon: String? = null,
    val categoryColor: String? = null,
    val accountName: String? = null,
    val toAccountName: String? = null,
)

data class RecurringRule(
    val id: Long,
    val type: String,
    val amount: Double,
    val categoryId: Long?,
    val accountId: Long,
    val frequency: String,
    val nextDate: String,
    val note: String,
    val categoryName: String? = null,
    val accountName: String? = null,
)

data class PeriodSummary(
    val income: Double = 0.0,
    val expense: Double = 0.0,
    val balance: Double = 0.0,
    val startDate: String? = null,
    val endDate: String? = null,
    val expenseByCategory: Map<Long, Double> = emptyMap(),
    val transactions: List<TransactionItem> = emptyList(),
)

val CURRENCY_MAP = linkedMapOf(
    "TRY" to Triple("₺", "Türk Lirası", "Turkish Lira"),
    "USD" to Triple("$", "ABD Doları", "US Dollar"),
    "EUR" to Triple("€", "Euro", "Euro"),
    "GBP" to Triple("£", "İngiliz Sterlini", "British Pound"),
)

val TURKISH_MONTHS = arrayOf(
    "", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
    "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık",
)
val ENGLISH_MONTHS = arrayOf(
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)
val TURKISH_MONTHS_SHORT = arrayOf(
    "", "Oca", "Şub", "Mar", "Nis", "May", "Haz",
    "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara",
)
val ENGLISH_MONTHS_SHORT = arrayOf(
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
)
val TURKISH_WEEKDAYS = arrayOf(
    "", "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar",
)
val ENGLISH_WEEKDAYS = arrayOf(
    "", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
)

private val DEFAULT_CATEGORY_EN = mapOf(
    "Spor" to "Sports",
    "Ev" to "House",
    "Eğlence" to "Entertainment",
    "Restoran" to "Eating out",
    "Giyim" to "Clothes",
    "Tuvalet malzemesi" to "Toiletry",
    "Kişisel Bakım" to "Toiletry",
    "Ulaşım" to "Transport",
    "Araba" to "Car",
    "Hediyeler" to "Gifts",
    "Haberleşme" to "Communications",
    "Sağlık" to "Health",
    "Evcil Hayvanlar" to "Pets",
    "Evcil Hayvan" to "Pets",
    "Gıda" to "Food",
    "Taksi" to "Taxi",
    "Faturalar" to "Bills",
    "Maaş" to "Salary",
    "Mevduatlar" to "Deposits",
    "Tasarruf" to "Savings",
    "Birikim" to "Savings",
    "Ek Gelir" to "Bonus",
)

private val DEFAULT_ACCOUNT_EN = mapOf(
    "Nakit" to "Cash",
    "Ödeme Kartı" to "Payment Card",
)

fun localizeCategoryName(name: String?, lang: String = "tr"): String {
    if (name.isNullOrBlank()) return trStr("other", lang)
    return if (lang == "en") DEFAULT_CATEGORY_EN[name] ?: name else name
}

fun localizeAccountName(name: String?, lang: String = "tr"): String {
    if (name.isNullOrBlank()) return ""
    return if (lang == "en") DEFAULT_ACCOUNT_EN[name] ?: name else name
}

fun currencyDisplayName(code: String, lang: String = "tr"): String {
    val entry = CURRENCY_MAP[code] ?: return code
    return if (lang == "en") entry.third else entry.second
}

fun trStr(key: String, lang: String = "tr"): String {
    val en = lang == "en"
    return when (key) {
        "all_accounts" -> if (en) "All accounts" else "Tüm hesaplar"
        "balance" -> if (en) "Balance" else "Bakiye"
        "budget" -> if (en) "Budget" else "Bütçe"
        "expense_btn" -> if (en) "EXPENSE" else "GİDER"
        "income_btn" -> if (en) "INCOME" else "GELİR"
        "expense" -> if (en) "Expense" else "Gider"
        "income" -> if (en) "Income" else "Gelir"
        "transfer" -> "Transfer"
        "other" -> if (en) "Other" else "Diğer"
        "categories" -> if (en) "Categories" else "Kategoriler"
        "accounts" -> if (en) "Accounts" else "Hesaplar"
        "currencies" -> if (en) "Currencies" else "Para birimleri"
        "settings" -> if (en) "Settings" else "Ayarlar"
        "search_hint" -> if (en) "Search note, category or amount..." else "Not, kategori veya tutar ara..."
        "new_expense" -> if (en) "New expense" else "Yeni gider"
        "new_income" -> if (en) "New income" else "Yeni gelir"
        "edit_tx" -> if (en) "Edit record" else "İşlemi düzenle"
        "pick_category" -> if (en) "CHOOSE CATEGORY" else "KATEGORİ SEÇİN"
        "change" -> if (en) "Change" else "Değiştir"
        "add_new" -> if (en) "ADD" else "EKLE"
        "update_prefix" -> if (en) "UPDATE" else "GÜNCELLE"
        "note_placeholder" -> if (en) "Note" else "Not"
        "no_records_period" -> if (en) "No records found for this period." else "Bu dönem için kayıt bulunamadı."
        "rec_none" -> if (en) "One-time (Non-recurring)" else "Yinelenmeyen (Tek sefer)"
        "rec_daily" -> if (en) "Repeat daily" else "Her gün yinelenen"
        "rec_weekly" -> if (en) "Repeat weekly" else "Her hafta yinelenen"
        "rec_monthly" -> if (en) "Repeat monthly" else "Her ay yinelenen"
        "rec_yearly" -> if (en) "Repeat yearly" else "Her yıl yinelenen"
        "save" -> if (en) "Save" else "Kaydet"
        "cancel" -> if (en) "Cancel" else "İptal"
        "ok" -> if (en) "OK" else "Tamam"
        "apply" -> if (en) "Apply" else "Uygula"
        "close" -> if (en) "Close" else "Kapat"
        "continue_btn" -> if (en) "Continue" else "Devam Et"
        "delete" -> if (en) "Delete" else "Sil"
        "clear_btn" -> if (en) "Clear" else "Temizle"
        "invalid_expr" -> if (en) "Invalid expression" else "Geçersiz ifade"
        "amount_gt_zero" -> if (en) "Please enter an amount greater than 0." else "Lütfen 0'dan büyük bir tutar girin."
        "delete_tx_title" -> if (en) "Delete Record" else "İşlemi Sil"
        "delete_tx_msg" -> if (en) "Delete this record?" else "Bu işlem silinsin mi?"
        "delete_transfer_title" -> if (en) "Delete Transfer" else "Transferi Sil"
        "delete_transfer_msg" -> if (en) "Delete this transfer record?" else "Bu transfer kaydı silinsin mi?"
        "pin_enter" -> if (en) "Enter Passcode" else "Şifreyi Girin"
        "pin_wrong" -> if (en) "Wrong passcode, try again." else "Hatalı şifre, tekrar deneyin."
        "pin_dialog_title" -> if (en) "Passcode Protection (4 Digits)" else "Şifre Koruması (4 Rakam)"
        "pin_dialog_replace" -> if (en) "Enter a new 4-digit passcode or leave empty and tap Save to disable." else "Yeni 4 haneli şifre girin veya kaldırmak için boş bırakıp Kaydet'e basın."
        "pin_dialog_new" -> if (en) "Enter a 4-digit passcode required on app startup." else "Uygulama açılışında sorulacak 4 haneli şifreyi girin."
        "pin_label" -> if (en) "4-digit PIN" else "4 haneli PIN"
        "pin_active" -> if (en) "🔒 Enabled" else "🔒 Aktif"
        "pin_off" -> if (en) "🔓 Off" else "🔓 Kapalı"
        "transfer_title" -> if (en) "Account Transfer" else "Hesaplar Arası Transfer"
        "transfer_need_two" -> if (en) "At least 2 accounts are required for a transfer." else "Transfer için en az 2 hesap olmalıdır."
        "source_account" -> if (en) "From Account" else "Kaynak Hesap"
        "target_account" -> if (en) "To Account" else "Hedef Hesap"
        "amount_label" -> if (en) "Amount" else "Tutar"
        "note_optional" -> if (en) "Note (optional)" else "Not (isteğe bağlı)"
        "transfer_save" -> if (en) "Save Transfer" else "Transferi Kaydet"
        "transfer_same_error" -> if (en) "Source and target accounts must be different." else "Kaynak ve hedef hesap farklı olmalıdır."
        "transfer_amount_error" -> if (en) "Enter a valid amount." else "Geçerli bir tutar girin."
        "sec_expenses" -> if (en) "EXPENSES" else "GİDERLER"
        "sec_incomes" -> if (en) "INCOMES" else "GELİRLER"
        "sec_accounts" -> if (en) "ACCOUNTS" else "HESAPLAR"
        "sec_currencies" -> if (en) "CURRENCIES" else "PARA BİRİMLERİ"
        "sec_balance" -> if (en) "BALANCE" else "BAKİYE"
        "sec_general" -> if (en) "GENERAL SETTINGS" else "GENEL AYARLAR"
        "sec_backup" -> if (en) "DATA BACKUP" else "VERİ YEDEKLEME"
        "cat_new_title" -> if (en) "New Category" else "Yeni Kategori"
        "cat_edit_title" -> if (en) "Edit Category" else "Kategoriyi Düzenle"
        "cat_name_label" -> if (en) "Category name" else "Kategori adı"
        "color_label" -> if (en) "Color" else "Renk"
        "icon_label" -> if (en) "Icon" else "İkon"
        "cat_delete_title" -> if (en) "Delete Category" else "Kategoriyi Sil"
        "cat_delete_note" -> if (en) "Existing records in this category won't be deleted and will show as 'Other'." else "Bu kategorideki işlemler silinmez, 'Diğer' olarak görünür."
        "acc_new_title" -> if (en) "New Account" else "Yeni Hesap"
        "acc_edit_title" -> if (en) "Edit Account" else "Hesabı Düzenle"
        "acc_name_label" -> if (en) "Account name" else "Hesap adı"
        "acc_init_bal_label" -> if (en) "Initial balance" else "Başlangıç bakiyesi"
        "acc_delete_title" -> if (en) "Delete Account" else "Hesabı Sil"
        "budget_mode" -> if (en) "Budget mode" else "Bütçe modu"
        "budget_dialog_title" -> if (en) "Set Monthly Budget" else "Aylık Bütçe Belirle"
        "budget_amount_label" -> if (en) "Budget amount" else "Bütçe tutarı"
        "carry_over" -> if (en) "Carry over" else "Naklet"
        "future_recurring" -> if (en) "Future recurring records" else "Gelecekteki yinelenen kayıtlar"
        "recurring_title" -> if (en) "Recurring Records" else "Yinelenen Kayıtlar"
        "recurring_empty" -> if (en) "No recurring records yet. Use the 🔁 icon when adding an income or expense." else "Henüz yinelenen kayıt yok. Yeni gelir/gider eklerken üstteki 🔁 ikonuyla oluşturabilirsiniz."
        "dark_theme" -> if (en) "Dark theme" else "Karanlık tema"
        "language_label" -> if (en) "Language" else "Dil"
        "currency_label" -> if (en) "Currency" else "Para birimi"
        "first_day_week" -> if (en) "First day of week" else "Haftanın ilk günü"
        "first_day_month" -> if (en) "First day of month" else "Ayın ilk günü"
        "first_day_month_title" -> if (en) "First Day of Month (1–28)" else "Ayın İlk Günü (1–28)"
        "passcode_protection" -> if (en) "Passcode protection" else "Şifre koruması"
        "mon_short" -> if (en) "Mon" else "Pzt"
        "sun_short" -> if (en) "Sun" else "Paz"
        "export_csv" -> if (en) "Export to file (.csv)" else "Dosyaya aktar (.csv)"
        "create_backup" -> if (en) "Create data backup (.json)" else "Veri yedeklemesi oluştur (.json)"
        "restore_data" -> if (en) "Restore data (.json)" else "Verileri geri yükle (.json)"
        "clear_data" -> if (en) "Clear data" else "Verileri temizle"
        "clear_confirm_title" -> if (en) "Clear Data" else "Verileri Temizle"
        "clear_confirm_msg" -> if (en) "All records and recurring rules will be permanently deleted. Are you sure?" else "Tüm işlemler ve yinelenen kayıtlar kalıcı olarak silinecek. Emin misiniz?"
        "restore_confirm_title" -> if (en) "Restore from Backup" else "Yedekten Geri Yükle"
        "restore_confirm_msg" -> if (en) "Current data will be replaced with the backup file. Continue?" else "Mevcut veriler yedek dosyasındaki verilerle değiştirilecek. Devam edilsin mi?"
        "csv_saved" -> if (en) "CSV file saved successfully." else "CSV dosyası başarıyla kaydedildi."
        "json_saved" -> if (en) "JSON backup saved successfully." else "JSON yedek başarıyla kaydedildi."
        "data_cleared" -> if (en) "All data cleared." else "Tüm veriler temizlendi."
        else -> key
    }
}

fun formatMoney(amount: Double, currencyCode: String = "TRY"): String {
    val symbol = CURRENCY_MAP[currencyCode]?.first ?: "₺"
    val sign = if (amount < 0) "-" else ""
    val symbols = DecimalFormatSymbols(Locale.US).apply {
        groupingSeparator = '.'
        decimalSeparator = ','
    }
    val df = DecimalFormat("#,##0.00", symbols)
    return "$sign$symbol${df.format(abs(amount))}"
}

fun shortLocalizedDate(iso: String, lang: String = "tr"): String {
    return try {
        val d = LocalDate.parse(iso)
        val months = if (lang == "en") ENGLISH_MONTHS_SHORT else TURKISH_MONTHS_SHORT
        "${d.dayOfMonth} ${months[d.monthValue]}"
    } catch (_: Exception) {
        iso
    }
}

fun fullLocalizedDateWithWeekday(iso: String, lang: String = "tr"): String {
    return try {
        val d = LocalDate.parse(iso)
        val wds = if (lang == "en") ENGLISH_WEEKDAYS else TURKISH_WEEKDAYS
        val months = if (lang == "en") ENGLISH_MONTHS else TURKISH_MONTHS
        "${wds[d.dayOfWeek.value]}, ${d.dayOfMonth} ${months[d.monthValue]}"
    } catch (_: Exception) {
        iso
    }
}

fun advanceRecurringDate(d: LocalDate, frequency: String): LocalDate = when (frequency) {
    "daily" -> d.plusDays(1)
    "weekly" -> d.plusWeeks(1)
    "yearly" -> d.plusYears(1)
    else -> d.plusMonths(1)
}

fun periodLabel(
    periodType: PeriodType,
    ref: LocalDate,
    lang: String = "tr",
    firstDayWeek: Int = 0,
    firstDayMonth: Int = 1,
    customRange: Pair<String, String>? = null,
): String {
    val months = if (lang == "en") ENGLISH_MONTHS else TURKISH_MONTHS
    val shortMonths = if (lang == "en") ENGLISH_MONTHS_SHORT else TURKISH_MONTHS_SHORT
    return when (periodType) {
        PeriodType.CUSTOM -> {
            if (customRange == null) periodType.label(lang)
            else if (customRange.first == customRange.second) customRange.first
            else "${customRange.first} – ${customRange.second}"
        }
        PeriodType.DAY -> "${ref.dayOfMonth} ${months[ref.monthValue]} ${ref.year}"
        PeriodType.WEEK -> {
            val dow = if (firstDayWeek == 6) DayOfWeek.SUNDAY else DayOfWeek.MONDAY
            val s = ref.with(TemporalAdjusters.previousOrSame(dow))
            val e = s.plusDays(6)
            "${s.dayOfMonth} ${shortMonths[s.monthValue]} – ${e.dayOfMonth} ${shortMonths[e.monthValue]}"
        }
        PeriodType.MONTH -> {
            if (firstDayMonth > 1) {
                val (s, e) = periodDateRange(PeriodType.MONTH, ref, firstDayWeek, firstDayMonth)
                "$s – $e"
            } else "${months[ref.monthValue]} ${ref.year}"
        }
        PeriodType.YEAR -> ref.year.toString()
        PeriodType.ALL -> periodType.label(lang)
    }
}

fun periodDateRange(
    periodType: PeriodType,
    ref: LocalDate,
    firstDayWeek: Int = 0,
    firstDayMonth: Int = 1,
    customRange: Pair<String, String>? = null,
): Pair<String?, String?> = when (periodType) {
    PeriodType.CUSTOM -> customRange?.first to customRange?.second
    PeriodType.DAY -> ref.toString() to ref.toString()
    PeriodType.WEEK -> {
        val dow = if (firstDayWeek == 6) DayOfWeek.SUNDAY else DayOfWeek.MONDAY
        val s = ref.with(TemporalAdjusters.previousOrSame(dow))
        s.toString() to s.plusDays(6).toString()
    }
    PeriodType.MONTH -> {
        val fd = firstDayMonth.coerceIn(1, 28)
        if (fd == 1) {
            val s = ref.withDayOfMonth(1)
            val e = ref.withDayOfMonth(ref.lengthOfMonth())
            s.toString() to e.toString()
        } else {
            var s = LocalDate.of(ref.year, ref.monthValue, fd)
            if (ref.dayOfMonth < fd) s = s.minusMonths(1)
            val e = s.plusMonths(1).minusDays(1)
            s.toString() to e.toString()
        }
    }
    PeriodType.YEAR -> "${ref.year}-01-01" to "${ref.year}-12-31"
    PeriodType.ALL -> null to null
}

/** Güvenli temel dört işlem (+, -, ×, ÷) hesaplayıcı. */
fun evaluateExpression(expr: String): Double {
    val cleaned = expr.replace("×", "*").replace("÷", "/").replace(",", ".").trim()
    if (cleaned.isEmpty()) return 0.0
    if (!Regex("^[0-9.+\\-*/\\s]+$").matches(cleaned)) {
        throw IllegalArgumentException("Geçersiz ifade")
    }
    val tokens = Regex("\\d+(?:\\.\\d+)?|[+\\-*/]").findAll(cleaned).map { it.value }.toList()
    if (tokens.isEmpty()) return 0.0

    val nums = mutableListOf<Double>()
    val ops = mutableListOf<String>()
    var idx = 0
    if (tokens[0] == "+" || tokens[0] == "-") nums.add(0.0)

    while (idx < tokens.size) {
        val tok = tokens[idx]
        when (tok) {
            "*", "/" -> {
                if (nums.isEmpty() || idx + 1 >= tokens.size) break
                val rhs = tokens[idx + 1].toDouble()
                val lhs = nums.removeAt(nums.lastIndex)
                if (tok == "*") {
                    nums.add(lhs * rhs)
                } else {
                    if (rhs == 0.0) throw ArithmeticException("Division by zero")
                    nums.add(lhs / rhs)
                }
                idx += 2
            }
            "+", "-" -> {
                ops.add(tok)
                idx += 1
            }
            else -> {
                nums.add(tok.toDouble())
                idx += 1
            }
        }
    }
    if (nums.isEmpty()) return 0.0
    var result = nums[0]
    for (i in ops.indices) {
        if (i + 1 < nums.size) {
            result = if (ops[i] == "+") result + nums[i + 1] else result - nums[i + 1]
        }
    }
    return (result * 100.0).roundToLong() / 100.0
}
