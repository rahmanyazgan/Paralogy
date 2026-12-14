"""Paralogy Desktop — #3378D0 Mavi tema, tam TR/EN yerelleştirme ve para biçimlendirme."""

from datetime import date

THEMES = {
    "light": {
        "bgCanvas": "#F4F7FC",
        "bgSurface": "#FFFFFF",
        "topBar": "#3378D0",
        "topBarText": "#FFFFFF",
        "accentGreen": "#3378D0",
        "accentDark": "#2862AE",
        "panelBg": "#3378D0",
        "panelHeader": "#4D8CDB",
        "incomeGreen": "#3378D0",
        "expenseRed": "#E05A5A",
        "transferBlue": "#5B6F8A",
        "textPrimary": "#222B38",
        "textSecondary": "#66758A",
        "divider": "#D6E1F0",
        "pillBg": "#E6EFFB",
        "emptyRing": "#D6E1F0",
    },
    "dark": {
        "bgCanvas": "#21252B",
        "bgSurface": "#2A2F38",
        "topBar": "#2C3544",
        "topBarText": "#ECF1F8",
        "accentGreen": "#4589E0",
        "accentDark": "#3378D0",
        "panelBg": "#2B3647",
        "panelHeader": "#354358",
        "incomeGreen": "#589BF2",
        "expenseRed": "#EE7272",
        "transferBlue": "#8AA2C0",
        "textPrimary": "#ECF1F8",
        "textSecondary": "#9BA7B8",
        "divider": "#3B4352",
        "pillBg": "#313B4B",
        "emptyRing": "#3B4352",
    },
}

CURRENCIES = {
    "TRY": ("₺", "Türk Lirası", "Turkish Lira"),
    "USD": ("$", "ABD Doları", "US Dollar"),
    "EUR": ("€", "Euro", "Euro"),
    "GBP": ("£", "İngiliz Sterlini", "British Pound"),
}

TURKISH_MONTHS = [
    "", "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
    "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık",
]
ENGLISH_MONTHS = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
TURKISH_MONTHS_SHORT = [
    "", "Oca", "Şub", "Mar", "Nis", "May", "Haz",
    "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara",
]
ENGLISH_MONTHS_SHORT = [
    "", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]
TURKISH_WEEKDAYS = [
    "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar",
]
ENGLISH_WEEKDAYS = [
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
]

DEFAULT_CATEGORY_EN = {
    "Spor": "Sports",
    "Ev": "House",
    "Eğlence": "Entertainment",
    "Restoran": "Eating out",
    "Giyim": "Clothes",
    "Tuvalet malzemesi": "Toiletry",
    "Kişisel Bakım": "Toiletry",
    "Ulaşım": "Transport",
    "Araba": "Car",
    "Hediyeler": "Gifts",
    "Haberleşme": "Communications",
    "Sağlık": "Health",
    "Evcil Hayvanlar": "Pets",
    "Evcil Hayvan": "Pets",
    "Gıda": "Food",
    "Taksi": "Taxi",
    "Faturalar": "Bills",
    "Maaş": "Salary",
    "Mevduatlar": "Deposits",
    "Tasarruf": "Savings",
    "Birikim": "Savings",
    "Ek Gelir": "Bonus",
}

DEFAULT_ACCOUNT_EN = {
    "Nakit": "Cash",
    "Ödeme Kartı": "Payment Card",
}

STRINGS = {
    "tr": {
        "app_window_title": "Paralogy — Kişisel Finans",
        "all_accounts": "Tüm hesaplar",
        "balance": "Bakiye",
        "budget": "Bütçe",
        "expense_btn": "GİDER",
        "income_btn": "GELİR",
        "expense": "Gider",
        "income": "Gelir",
        "transfer": "Transfer",
        "other": "Diğer",
        "day": "Gün",
        "week": "Hafta",
        "month": "Ay",
        "year": "Yıl",
        "all": "Tümü",
        "pick_date": "Tarih seçin",
        "categories": "Kategoriler",
        "accounts": "Hesaplar",
        "currencies": "Para birimleri",
        "settings": "Ayarlar",
        "search_hint": "Not, kategori veya tutar ara...",
        "new_expense": "Yeni gider",
        "new_income": "Yeni gelir",
        "edit_tx": "İşlemi düzenle",
        "pick_category": "KATEGORİ SEÇİN",
        "change_category": "Kategori",
        "add_new": "EKLE",
        "update_prefix": "GÜNCELLE",
        "note_placeholder": "Not",
        "tip_drawer": "Hesap ve Dönem Çekmecesi",
        "tip_search": "İşlemlerde Ara",
        "tip_transfer": "Hesaplar Arası Transfer",
        "tip_more": "Kategoriler, Hesaplar, Para Birimleri ve Ayarlar",
        "tip_switch_type": "Gider ↔ Gelir değiştir",
        "tip_recurring": "Yinelenen kayıt sıklığı",
        "tip_switch_acc": "Hesap değiştirmek için tıkla",
        "tip_quick_expense": "Tıkla → hızlı gider ekle",
        "no_records_period": "Bu dönem için henüz işlem yok.\nAşağıdaki GİDER veya GELİR ile ekleyebilirsin.",
        "rec_none": "Yinelenmeyen (Tek sefer)",
        "rec_daily": "Her gün yinelenen",
        "rec_weekly": "Her hafta yinelenen",
        "rec_monthly": "Her ay yinelenen",
        "rec_yearly": "Her yıl yinelenen",
        "freq_daily": "Günlük",
        "freq_weekly": "Haftalık",
        "freq_monthly": "Aylık",
        "freq_yearly": "Yıllık",
        "next_date": "Sonraki",
        "save": "Kaydet",
        "cancel": "İptal",
        "delete": "Sil",
        "apply": "Uygula",
        "manage": "Yönet",
        "warning": "Uyarı",
        "error": "Hata",
        "done": "Tamamlandı",
        "confirm": "Onay",
        "invalid_amount": "Geçersiz Tutar",
        "amount_gt_zero": "Lütfen sıfırdan büyük bir tutar girin.",
        "confirm_delete_tx": "Bu işlem silinsin mi?",
        "confirm_delete_transfer_title": "Transferi Sil",
        "confirm_delete_transfer": "Bu transfer kaydı silinsin mi?",
        "pin_window_title": "Paralogy — Şifre Koruması",
        "pin_enter": "🔒 Şifreyi Girin",
        "pin_wrong": "Hatalı şifre, tekrar deneyin.",
        "pin_set_title": "Şifre Belirle",
        "pin_set_prompt": "4 haneli rakam şifre girin:",
        "pin_must_be_4": "Şifre tam 4 rakamdan oluşmalıdır.",
        "pin_remove_confirm": "Mevcut 4 haneli şifre kaldırılsın mı?",
        "pin_active": "🔒 Aktif (Kaldır)",
        "pin_off": "🔓 Kapalı (Ayarla)",
        "date_range_title": "Tarih veya Aralık Seçin",
        "start_date": "Başlangıç Tarihi:",
        "end_date": "Bitiş Tarihi:",
        "use_date_range": "Bitiş tarihi de seç (Tarih aralığı)",
        "drawer_title": "Hesap ve Dönem",
        "transfer_title": "Hesaplar Arası Transfer",
        "transfer_need_two": "Transfer için en az 2 hesap gereklidir.",
        "source_account": "Kaynak Hesap:",
        "target_account": "Hedef Hesap:",
        "amount_label": "Tutar:",
        "date_label": "Tarih:",
        "note_label": "Not:",
        "note_optional": "İsteğe bağlı not...",
        "transfer_save": "Transferi Kaydet",
        "transfer_same_error": "Kaynak ve hedef hesap farklı olmalıdır.",
        "cat_edit_title": "Kategoriyi düzenle",
        "cat_new_title": "Yeni kategori",
        "cat_name_placeholder": "Kategori adı...",
        "cat_name_empty": "Kategori adı boş olamaz.",
        "color_label": "Renk:",
        "icon_label": "İkon:",
        "cat_delete_confirm": "'{name}' kategorisi silinsin mi?",
        "cat_delete_used": "\n\nBu kategoride {count} işlem var; işlemler silinmez, 'Diğer' olarak görünür.",
        "rec_rules_title": "Yinelenen Kayıtlar",
        "rec_delete_btn": "Seçili Yinelenen Kaydı Sil",
        "hub_title": "Yönetim ve Ayarlar",
        "sec_expenses": "GİDERLER",
        "sec_incomes": "GELİRLER",
        "sec_accounts": "HESAPLAR",
        "sec_currencies": "PARA BİRİMLERİ",
        "sec_balance": "BAKİYE",
        "sec_general": "GENEL AYARLAR",
        "sec_backup": "VERİ YEDEKLEME",
        "acc_new_title": "Yeni Hesap",
        "acc_edit_title": "Hesabı Düzenle",
        "acc_name_prompt": "Hesap adı:",
        "acc_init_bal_title": "Başlangıç Bakiyesi",
        "acc_init_bal_prompt": "Başlangıç bakiyesi:",
        "acc_delete_confirm": "'{name}' hesabı ve işlemleri silinsin mi?",
        "budget_mode": "Bütçe modu",
        "carry_over": "Naklet (Önceki dönem bakiyesini devret)",
        "future_recurring": "Gelecekteki yinelenen kayıtlar",
        "dark_theme": "Karanlık tema",
        "language_label": "Dil",
        "first_day_week": "Haftanın ilk günü",
        "first_day_month": "Ayın ilk günü",
        "passcode_protection": "Şifre koruması",
        "mon_short": "Pzt",
        "sun_short": "Paz",
        "export_csv": "Dosyaya aktar (.csv)",
        "create_backup": "Veri yedeklemesi oluştur (.json)",
        "restore_data": "Verileri geri yükle (.json)",
        "clear_data": "Verileri temizle",
        "csv_exported": "{count} işlem CSV olarak aktarıldı.",
        "json_exported": "{count} işlem yedeklendi.",
        "json_restore_confirm": "Mevcut veriler yedekle değiştirilecek. Devam edilsin mi?",
        "json_restored": "{count} işlem başarıyla geri yüklendi.",
        "json_read_error": "Yedek okunamadı: {err}",
        "clear_confirm": "Tüm işlemler ve yinelenen kayıtlar kalıcı olarak silinecek. Emin misiniz?",
        "cleared_done": "Tüm kayıtlar temizlendi.",
    },
    "en": {
        "app_window_title": "Paralogy — Personal Finance",
        "all_accounts": "All accounts",
        "balance": "Balance",
        "budget": "Budget",
        "expense_btn": "EXPENSE",
        "income_btn": "INCOME",
        "expense": "Expense",
        "income": "Income",
        "transfer": "Transfer",
        "other": "Other",
        "day": "Day",
        "week": "Week",
        "month": "Month",
        "year": "Year",
        "all": "All",
        "pick_date": "Choose date",
        "categories": "Categories",
        "accounts": "Accounts",
        "currencies": "Currencies",
        "settings": "Settings",
        "search_hint": "Search note, category or amount...",
        "new_expense": "New expense",
        "new_income": "New income",
        "edit_tx": "Edit record",
        "pick_category": "CHOOSE CATEGORY",
        "change_category": "Category",
        "add_new": "ADD",
        "update_prefix": "UPDATE",
        "note_placeholder": "Note",
        "tip_drawer": "Accounts & Period Filter",
        "tip_search": "Search Records",
        "tip_transfer": "Account Transfer",
        "tip_more": "Categories, Accounts, Currencies & Settings",
        "tip_switch_type": "Switch Expense ↔ Income",
        "tip_recurring": "Recurring frequency",
        "tip_switch_acc": "Click to switch account",
        "tip_quick_expense": "Click → quick expense",
        "no_records_period": "No records for this period yet.\nUse EXPENSE or INCOME below to add one.",
        "rec_none": "One-time (Non-recurring)",
        "rec_daily": "Repeat daily",
        "rec_weekly": "Repeat weekly",
        "rec_monthly": "Repeat monthly",
        "rec_yearly": "Repeat yearly",
        "freq_daily": "Daily",
        "freq_weekly": "Weekly",
        "freq_monthly": "Monthly",
        "freq_yearly": "Yearly",
        "next_date": "Next",
        "save": "Save",
        "cancel": "Cancel",
        "delete": "Delete",
        "apply": "Apply",
        "manage": "Manage",
        "warning": "Warning",
        "error": "Error",
        "done": "Done",
        "confirm": "Confirm",
        "invalid_amount": "Invalid Amount",
        "amount_gt_zero": "Please enter an amount greater than zero.",
        "confirm_delete_tx": "Delete this record?",
        "confirm_delete_transfer_title": "Delete Transfer",
        "confirm_delete_transfer": "Delete this transfer record?",
        "pin_window_title": "Paralogy — Passcode Protection",
        "pin_enter": "🔒 Enter Passcode",
        "pin_wrong": "Wrong passcode, try again.",
        "pin_set_title": "Set Passcode",
        "pin_set_prompt": "Enter a 4-digit passcode:",
        "pin_must_be_4": "Passcode must be exactly 4 digits.",
        "pin_remove_confirm": "Remove the current 4-digit passcode?",
        "pin_active": "🔒 Enabled (Remove)",
        "pin_off": "🔓 Off (Set)",
        "date_range_title": "Choose Date or Range",
        "start_date": "Start Date:",
        "end_date": "End Date:",
        "use_date_range": "Also select end date (Date range)",
        "drawer_title": "Accounts & Period",
        "transfer_title": "Account Transfer",
        "transfer_need_two": "At least 2 accounts are required for a transfer.",
        "source_account": "From Account:",
        "target_account": "To Account:",
        "amount_label": "Amount:",
        "date_label": "Date:",
        "note_label": "Note:",
        "note_optional": "Optional note...",
        "transfer_save": "Save Transfer",
        "transfer_same_error": "Source and target accounts must be different.",
        "cat_edit_title": "Edit category",
        "cat_new_title": "New category",
        "cat_name_placeholder": "Category name...",
        "cat_name_empty": "Category name cannot be empty.",
        "color_label": "Color:",
        "icon_label": "Icon:",
        "cat_delete_confirm": "Delete category '{name}'?",
        "cat_delete_used": "\n\nThis category has {count} records; they will be kept as 'Other'.",
        "rec_rules_title": "Recurring Records",
        "rec_delete_btn": "Delete Selected Rule",
        "hub_title": "Manage & Settings",
        "sec_expenses": "EXPENSES",
        "sec_incomes": "INCOMES",
        "sec_accounts": "ACCOUNTS",
        "sec_currencies": "CURRENCIES",
        "sec_balance": "BALANCE",
        "sec_general": "GENERAL SETTINGS",
        "sec_backup": "DATA BACKUP",
        "acc_new_title": "New Account",
        "acc_edit_title": "Edit Account",
        "acc_name_prompt": "Account name:",
        "acc_init_bal_title": "Initial Balance",
        "acc_init_bal_prompt": "Initial balance:",
        "acc_delete_confirm": "Delete account '{name}' and its records?",
        "budget_mode": "Budget mode",
        "carry_over": "Carry over (Previous period balance)",
        "future_recurring": "Future recurring records",
        "dark_theme": "Dark theme",
        "language_label": "Language",
        "first_day_week": "First day of week",
        "first_day_month": "First day of month",
        "passcode_protection": "Passcode protection",
        "mon_short": "Mon",
        "sun_short": "Sun",
        "export_csv": "Export to file (.csv)",
        "create_backup": "Create data backup (.json)",
        "restore_data": "Restore data (.json)",
        "clear_data": "Clear data",
        "csv_exported": "Exported {count} records to CSV.",
        "json_exported": "Backed up {count} records.",
        "json_restore_confirm": "Current data will be replaced with the backup. Continue?",
        "json_restored": "Restored {count} records successfully.",
        "json_read_error": "Could not read backup: {err}",
        "clear_confirm": "All records and recurring rules will be permanently deleted. Are you sure?",
        "cleared_done": "All records cleared.",
    },
}


def tr_str(key: str, lang: str = "tr", **kwargs) -> str:
    txt = STRINGS.get(lang, STRINGS["tr"]).get(key, STRINGS["tr"].get(key, key))
    return txt.format(**kwargs) if kwargs else txt


def localize_category(name: str | None, lang: str = "tr") -> str:
    if not name:
        return tr_str("other", lang)
    if lang == "en":
        return DEFAULT_CATEGORY_EN.get(name, name)
    return name


def localize_account(name: str | None, lang: str = "tr") -> str:
    if not name:
        return ""
    if lang == "en":
        return DEFAULT_ACCOUNT_EN.get(name, name)
    return name


def currency_display_name(code: str, lang: str = "tr") -> str:
    entry = CURRENCIES.get(code)
    if not entry:
        return code
    return entry[2] if lang == "en" else entry[1]


def format_short_date(iso: str, lang: str = "tr") -> str:
    try:
        d = date.fromisoformat(iso)
        months = ENGLISH_MONTHS_SHORT if lang == "en" else TURKISH_MONTHS_SHORT
        return f"{d.day} {months[d.month]}"
    except ValueError:
        return iso


def format_money(amount: float, currency_code: str = "TRY") -> str:
    symbol = CURRENCIES.get(currency_code, ("₺", "", ""))[0]
    sign = "-" if amount < 0 else ""
    s = f"{abs(amount):,.2f}"
    s = s.replace(",", "_").replace(".", ",").replace("_", ".")
    return f"{sign}{symbol}{s}"


def build_palette(theme_name: str = "light"):
    from PyQt5.QtGui import QColor, QPalette

    t = THEMES.get(theme_name, THEMES["light"])
    pal = QPalette()
    for role, key in [
        (QPalette.Window, "bgCanvas"), (QPalette.Base, "bgSurface"), (QPalette.AlternateBase, "pillBg"),
        (QPalette.Button, "bgSurface"), (QPalette.Text, "textPrimary"), (QPalette.WindowText, "textPrimary"),
        (QPalette.ButtonText, "textPrimary"), (QPalette.ToolTipBase, "bgSurface"), (QPalette.ToolTipText, "textPrimary"),
        (QPalette.Highlight, "accentGreen"), (QPalette.PlaceholderText, "textSecondary"),
    ]:
        pal.setColor(role, QColor(t[key]))
    pal.setColor(QPalette.HighlightedText, QColor("#FFFFFF"))
    return pal


def build_stylesheet(theme_name: str = "light") -> str:
    t = THEMES.get(theme_name, THEMES["light"])
    return f"""
    QMainWindow, QDialog, QWidget#rootCanvas {{
        background-color: {t['bgCanvas']};
        color: {t['textPrimary']};
        font-family: 'Segoe UI', sans-serif;
    }}
    QWidget {{
        color: {t['textPrimary']};
        font-family: 'Segoe UI', sans-serif;
    }}
    QFrame#topBar {{
        background-color: {t['topBar']};
        border: none;
    }}
    QFrame#topBar QLabel {{
        color: {t['topBarText']};
    }}
    QFrame#topBar QPushButton {{
        background: transparent;
        color: {t['topBarText']};
        border: none;
        border-radius: 6px;
        padding: 4px 8px;
        font-size: 16px;
    }}
    QFrame#topBar QPushButton:hover {{
        background: rgba(255, 255, 255, 0.18);
    }}
    QPushButton#iconFlat {{
        background: transparent;
        border: none;
        border-radius: 6px;
        padding: 4px 8px;
        color: {t['textSecondary']};
        font-size: 15px;
    }}
    QPushButton#iconFlat:hover {{
        background-color: {t['pillBg']};
    }}
    QPushButton {{
        background-color: {t['bgSurface']};
        color: {t['textPrimary']};
        border: 1px solid {t['divider']};
        border-radius: 6px;
        padding: 7px 12px;
    }}
    QPushButton:hover {{
        border-color: {t['accentGreen']};
    }}
    QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox, QSpinBox {{
        background-color: {t['bgSurface']};
        color: {t['textPrimary']};
        border: 1px solid {t['divider']};
        border-radius: 6px;
        padding: 6px 10px;
        font-size: 13px;
    }}
    QComboBox QAbstractItemView {{
        background-color: {t['bgSurface']};
        color: {t['textPrimary']};
        selection-background-color: {t['accentGreen']};
        selection-color: #FFFFFF;
    }}
    QMenu {{
        background-color: {t['bgSurface']};
        color: {t['textPrimary']};
        border: 1px solid {t['divider']};
        padding: 4px;
    }}
    QMenu::item {{
        padding: 6px 22px 6px 14px;
        border-radius: 4px;
    }}
    QMenu::item:selected {{
        background-color: {t['accentGreen']};
        color: #FFFFFF;
    }}
    QMenu::separator {{
        height: 1px;
        background: {t['divider']};
        margin: 4px 6px;
    }}
    QListWidget {{
        background-color: {t['bgSurface']};
        border: 1px solid {t['divider']};
        border-radius: 8px;
        padding: 4px;
    }}
    QListWidget::item {{
        padding: 6px;
    }}
    QListWidget::item:selected {{
        background-color: {t['accentGreen']};
        color: #FFFFFF;
        border-radius: 4px;
    }}
    QToolTip {{
        background-color: {t['bgSurface']};
        color: {t['textPrimary']};
        border: 1px solid {t['divider']};
        padding: 4px 6px;
    }}
    QScrollArea {{
        border: none;
        background: transparent;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background: {t['divider']};
        border-radius: 4px;
        min-height: 24px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    """
