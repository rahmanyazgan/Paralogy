package com.rahmanyazgan.paralogy.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.ArrowBack
import androidx.compose.material.icons.automirrored.outlined.Backspace
import androidx.compose.material.icons.outlined.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.rahmanyazgan.paralogy.data.*
import com.rahmanyazgan.paralogy.ui.theme.*
import java.time.LocalDate

@Composable
fun PinLockScreen(lang: String = "tr", onUnlock: (String) -> Boolean) {
    val c = LocalParalogyColors.current
    var entered by remember { mutableStateOf("") }
    var error by remember { mutableStateOf(false) }

    fun press(digit: String) {
        error = false
        if (entered.length < 4) {
            entered += digit
            if (entered.length == 4) {
                if (!onUnlock(entered)) {
                    entered = ""
                    error = true
                }
            }
        }
    }

    Surface(color = c.bgCanvas, modifier = Modifier.fillMaxSize()) {
        Column(
            modifier = Modifier.fillMaxSize().padding(32.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center,
        ) {
            Icon(Icons.Outlined.Lock, null, tint = c.accentGreen, modifier = Modifier.size(44.dp))
            Spacer(Modifier.height(12.dp))
            Text(trStr("pin_enter", lang), color = c.textPrimary, fontSize = 20.sp, fontWeight = FontWeight.Bold)
            Spacer(Modifier.height(20.dp))

            Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                repeat(4) { i ->
                    Box(
                        modifier = Modifier
                            .size(16.dp)
                            .clip(CircleShape)
                            .background(if (i < entered.length) c.accentGreen else Color.Transparent)
                            .border(2.dp, c.accentGreen, CircleShape)
                    )
                }
            }
            Spacer(Modifier.height(12.dp))
            Text(
                if (error) trStr("pin_wrong", lang) else " ",
                color = c.expenseRed,
                fontSize = 13.sp,
            )
            Spacer(Modifier.height(20.dp))

            val rows = listOf(
                listOf("1", "2", "3"),
                listOf("4", "5", "6"),
                listOf("7", "8", "9"),
                listOf("", "0", "⌫"),
            )
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                rows.forEach { r ->
                    Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                        r.forEach { key ->
                            if (key.isEmpty()) {
                                Spacer(Modifier.size(68.dp))
                            } else {
                                Surface(
                                    color = c.bgSurface,
                                    shape = CircleShape,
                                    border = BorderStroke(1.dp, c.divider),
                                    modifier = Modifier
                                        .size(68.dp)
                                        .clip(CircleShape)
                                        .clickable {
                                            if (key == "⌫") entered = entered.dropLast(1) else press(key)
                                        },
                                ) {
                                    Box(contentAlignment = Alignment.Center) {
                                        if (key == "⌫") {
                                            Icon(Icons.AutoMirrored.Outlined.Backspace, "Sil", tint = c.textPrimary)
                                        } else {
                                            Text(key, color = c.textPrimary, fontSize = 22.sp, fontWeight = FontWeight.SemiBold)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun TransferScreen(
    accounts: List<Account>,
    lang: String = "tr",
    onBack: () -> Unit,
    onSave: (fromId: Long, toId: Long, amount: Double, date: String, note: String) -> Unit,
) {
    val c = LocalParalogyColors.current
    var fromId by remember { mutableStateOf(accounts.getOrNull(0)?.id ?: 1L) }
    var toId by remember { mutableStateOf(accounts.getOrNull(1)?.id ?: accounts.getOrNull(0)?.id ?: 1L) }
    var amountText by remember { mutableStateOf("") }
    var note by remember { mutableStateOf("") }
    var error by remember { mutableStateOf<String?>(null) }

    Scaffold(
        containerColor = c.bgCanvas,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = c.topBar,
                    titleContentColor = c.topBarText,
                    navigationIconContentColor = c.topBarText,
                ),
                navigationIcon = {
                    IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Outlined.ArrowBack, "Back") }
                },
                title = { Text(trStr("transfer_title", lang), fontWeight = FontWeight.SemiBold) },
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier.fillMaxSize().padding(padding).padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            if (accounts.size < 2) {
                Text(trStr("transfer_need_two", lang), color = c.textSecondary)
                return@Column
            }
            AccountDropdown(trStr("source_account", lang), accounts, fromId, lang) { fromId = it }
            AccountDropdown(trStr("target_account", lang), accounts, toId, lang) { toId = it }
            OutlinedTextField(
                value = amountText,
                onValueChange = { amountText = it; error = null },
                label = { Text(trStr("amount_label", lang)) },
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                singleLine = true,
                modifier = Modifier.fillMaxWidth(),
            )
            OutlinedTextField(
                value = note,
                onValueChange = { note = it },
                label = { Text(trStr("note_optional", lang)) },
                singleLine = true,
                modifier = Modifier.fillMaxWidth(),
            )
            error?.let { Text(it, color = c.expenseRed, fontSize = 13.sp) }
            Spacer(Modifier.weight(1f))
            Button(
                onClick = {
                    val amt = amountText.replace(",", ".").toDoubleOrNull()
                    when {
                        fromId == toId -> error = trStr("transfer_same_error", lang)
                        amt == null || amt <= 0 -> error = trStr("transfer_amount_error", lang)
                        else -> onSave(fromId, toId, amt, LocalDate.now().toString(), note)
                    }
                },
                colors = ButtonDefaults.buttonColors(containerColor = c.accentGreen),
                shape = RoundedCornerShape(6.dp),
                modifier = Modifier.fillMaxWidth().height(50.dp),
            ) {
                Text(trStr("transfer_save", lang), color = Color.White, fontWeight = FontWeight.Bold)
            }
        }
    }
}

@Composable
private fun AccountDropdown(label: String, accounts: List<Account>, selectedId: Long, lang: String, onSelect: (Long) -> Unit) {
    val c = LocalParalogyColors.current
    var expanded by remember { mutableStateOf(false) }
    val selectedName = accounts.find { it.id == selectedId }?.name?.let { localizeAccountName(it, lang) } ?: ""
    Column {
        Text(label, color = c.textSecondary, fontSize = 12.sp)
        Spacer(Modifier.height(4.dp))
        Box {
            Surface(
                color = c.bgSurface,
                shape = RoundedCornerShape(8.dp),
                border = BorderStroke(1.dp, c.divider),
                modifier = Modifier.fillMaxWidth().clickable { expanded = true }
            ) {
                Text(selectedName, color = c.textPrimary, modifier = Modifier.padding(14.dp), fontSize = 15.sp)
            }
            DropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }, containerColor = c.bgSurface) {
                accounts.forEach { acc ->
                    DropdownMenuItem(
                        text = { Text(localizeAccountName(acc.name, lang), color = c.textPrimary) },
                        onClick = { onSelect(acc.id); expanded = false }
                    )
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun RightHubScreen(
    state: ParalogyUiState,
    initialTab: Int,
    statusMessage: String?,
    onBack: () -> Unit,
    onSaveCategory: (editId: Long?, name: String, type: String, icon: String, colorHex: String) -> Unit,
    onDeleteCategory: (Long) -> Unit,
    onSaveAccount: (editId: Long?, name: String, initialBalance: Double) -> Unit,
    onDeleteAccount: (Long) -> Unit,
    onSelectCurrency: (String) -> Unit,
    onToggleTheme: () -> Unit,
    onSelectLanguage: (String) -> Unit,
    onSetBudget: (Boolean, Double) -> Unit,
    onSetCarryOver: (Boolean) -> Unit,
    onSetRecurringEnabled: (Boolean) -> Unit,
    onDeleteRecurringRule: (Long) -> Unit,
    onSetFirstDayWeek: (Int) -> Unit,
    onSetFirstDayMonth: (Int) -> Unit,
    onSetPinCode: (String) -> Unit,
    onExportCsv: () -> Unit,
    onExportJson: () -> Unit,
    onImportJson: () -> Unit,
    onClearData: () -> Unit,
) {
    val c = LocalParalogyColors.current
    val lang = state.language
    var tab by remember { mutableIntStateOf(initialTab) }

    Scaffold(
        containerColor = c.panelBg,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = c.topBar,
                    titleContentColor = c.topBarText,
                    navigationIconContentColor = c.topBarText,
                ),
                navigationIcon = {
                    IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Outlined.ArrowBack, "Geri") }
                },
                title = { Text("Paralogy", fontWeight = FontWeight.Bold) },
            )
        }
    ) { padding ->
        Column(modifier = Modifier.fillMaxSize().padding(padding)) {
            // Resim 8 tarzı 4'lü Beyaz İkon Başlık Çubuğu (Kategoriler, Hesaplar, Para birimleri, Ayarlar)
            Surface(color = c.bgSurface, shadowElevation = 2.dp) {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(vertical = 10.dp, horizontal = 4.dp),
                    horizontalArrangement = Arrangement.SpaceEvenly,
                ) {
                    HubTabButton(Icons.Outlined.Book, trStr("categories", lang), tab == 0) { tab = 0 }
                    HubTabButton(Icons.Outlined.AccountBalanceWallet, trStr("accounts", lang), tab == 1) { tab = 1 }
                    HubTabButton(Icons.Outlined.AttachMoney, trStr("currencies", lang), tab == 2) { tab = 2 }
                    HubTabButton(Icons.Outlined.Settings, trStr("settings", lang), tab == 3) { tab = 3 }
                }
            }

            // Seçili sekmenin mavi panel içeriği
            when (tab) {
                0 -> HubCategoriesTab(
                    expenseCategories = state.expenseCategories,
                    incomeCategories = state.incomeCategories,
                    lang = lang,
                    onSave = onSaveCategory,
                    onDelete = onDeleteCategory,
                )
                1 -> HubAccountsTab(
                    accounts = state.accounts,
                    balances = state.accountBalances,
                    currency = state.currency,
                    lang = lang,
                    onSave = onSaveAccount,
                    onDelete = onDeleteAccount,
                )
                2 -> HubCurrenciesTab(
                    selectedCurrency = state.currency,
                    lang = lang,
                    onSelect = onSelectCurrency,
                )
                3 -> HubSettingsTab(
                    state = state,
                    statusMessage = statusMessage,
                    onToggleTheme = onToggleTheme,
                    onSelectLanguage = onSelectLanguage,
                    onSelectCurrency = onSelectCurrency,
                    onSetBudget = onSetBudget,
                    onSetCarryOver = onSetCarryOver,
                    onSetRecurringEnabled = onSetRecurringEnabled,
                    onDeleteRecurringRule = onDeleteRecurringRule,
                    onSetFirstDayWeek = onSetFirstDayWeek,
                    onSetFirstDayMonth = onSetFirstDayMonth,
                    onSetPinCode = onSetPinCode,
                    onExportCsv = onExportCsv,
                    onExportJson = onExportJson,
                    onImportJson = onImportJson,
                    onClearData = onClearData,
                )
            }
        }
    }
}

@Composable
private fun HubTabButton(icon: ImageVector, label: String, active: Boolean, onClick: () -> Unit) {
    val c = LocalParalogyColors.current
    Column(
        horizontalAlignment = Alignment.CenterHorizontally,
        modifier = Modifier
            .clip(RoundedCornerShape(10.dp))
            .background(if (active) c.pillBg else Color.Transparent)
            .clickable { onClick() }
            .padding(horizontal = 10.dp, vertical = 8.dp),
    ) {
        Icon(icon, label, tint = c.accentGreen, modifier = Modifier.size(30.dp))
        Spacer(Modifier.height(4.dp))
        Text(
            label,
            color = if (active) c.accentGreen else c.textPrimary,
            fontSize = 11.sp,
            fontWeight = if (active) FontWeight.Bold else FontWeight.Medium,
        )
    }
}

@Composable
private fun PanelSectionHeader(title: String, onAdd: (() -> Unit)? = null) {
    val c = LocalParalogyColors.current
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .background(c.panelHeader)
            .padding(horizontal = 16.dp, vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween,
    ) {
        Text(title, color = Color.White, fontSize = 12.sp, fontWeight = FontWeight.Bold)
        if (onAdd != null) {
            Icon(
                Icons.Outlined.Add,
                contentDescription = "Ekle",
                tint = Color.White,
                modifier = Modifier
                    .size(24.dp)
                    .clip(CircleShape)
                    .clickable { onAdd() },
            )
        }
    }
}

@Composable
private fun HubCategoriesTab(
    expenseCategories: List<Category>,
    incomeCategories: List<Category>,
    lang: String,
    onSave: (Long?, String, String, String, String) -> Unit,
    onDelete: (Long) -> Unit,
) {
    var editingCat by remember { mutableStateOf<Category?>(null) }
    var createType by remember { mutableStateOf<String?>(null) }
    var deletingCat by remember { mutableStateOf<Category?>(null) }
    val c = LocalParalogyColors.current

    LazyColumn(modifier = Modifier.fillMaxSize()) {
        item { PanelSectionHeader(trStr("sec_expenses", lang)) { createType = "expense" } }
        items(expenseCategories.sortedBy { localizeCategoryName(it.name, lang).lowercase() }, key = { "e_${it.id}" }) { cat ->
            CategoryPanelRow(cat, lang, onEdit = { editingCat = cat }, onDelete = { deletingCat = cat })
        }
        item { PanelSectionHeader(trStr("sec_incomes", lang)) { createType = "income" } }
        items(incomeCategories.sortedBy { localizeCategoryName(it.name, lang).lowercase() }, key = { "i_${it.id}" }) { cat ->
            CategoryPanelRow(cat, lang, onEdit = { editingCat = cat }, onDelete = { deletingCat = cat })
        }
    }

    if (createType != null || editingCat != null) {
        CategoryEditorDialog(
            cat = editingCat,
            defaultType = createType ?: "expense",
            lang = lang,
            onDismiss = { createType = null; editingCat = null },
            onDelete = editingCat?.let { ec -> { deletingCat = ec; editingCat = null } },
            onSave = { name, type, icon, colorHex ->
                onSave(editingCat?.id, name, type, icon, colorHex)
                createType = null
                editingCat = null
            }
        )
    }

    deletingCat?.let { cat ->
        val disp = localizeCategoryName(cat.name, lang)
        AlertDialog(
            onDismissRequest = { deletingCat = null },
            containerColor = c.bgSurface,
            title = { Text(trStr("cat_delete_title", lang), color = c.textPrimary) },
            text = {
                Text(
                    if (lang == "en") "Delete category '$disp'?\n${trStr("cat_delete_note", lang)}"
                    else "'$disp' kategorisi silinsin mi?\n${trStr("cat_delete_note", lang)}",
                    color = c.textSecondary,
                )
            },
            confirmButton = {
                TextButton(onClick = { onDelete(cat.id); deletingCat = null }) {
                    Text(trStr("delete", lang), color = c.expenseRed, fontWeight = FontWeight.Bold)
                }
            },
            dismissButton = {
                TextButton(onClick = { deletingCat = null }) { Text(trStr("cancel", lang), color = c.textSecondary) }
            }
        )
    }
}

@Composable
private fun CategoryPanelRow(cat: Category, lang: String, onEdit: () -> Unit, onDelete: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onEdit() }
            .padding(horizontal = 16.dp, vertical = 12.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(categoryIconVector(cat.icon), null, tint = Color.White, modifier = Modifier.size(26.dp))
        Spacer(Modifier.width(14.dp))
        Text(localizeCategoryName(cat.name, lang), color = Color.White, fontSize = 15.sp, modifier = Modifier.weight(1f))
        IconButton(onClick = onDelete, modifier = Modifier.size(32.dp)) {
            Icon(Icons.Outlined.DeleteOutline, trStr("delete", lang), tint = Color.White.copy(alpha = 0.8f), modifier = Modifier.size(20.dp))
        }
    }
    HorizontalDivider(color = Color.White.copy(alpha = 0.14f))
}

@Composable
private fun HubAccountsTab(
    accounts: List<Account>,
    balances: Map<Long, Double>,
    currency: String,
    lang: String,
    onSave: (Long?, String, Double) -> Unit,
    onDelete: (Long) -> Unit,
) {
    val c = LocalParalogyColors.current
    var editingAcc by remember { mutableStateOf<Account?>(null) }
    var showCreate by remember { mutableStateOf(false) }
    var deletingAcc by remember { mutableStateOf<Account?>(null) }

    LazyColumn(modifier = Modifier.fillMaxSize()) {
        item { PanelSectionHeader(trStr("sec_accounts", lang)) { showCreate = true } }
        items(accounts, key = { it.id }) { acc ->
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { editingAcc = acc }
                    .padding(horizontal = 16.dp, vertical = 14.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Icon(categoryIconVector(acc.icon), null, tint = Color.White, modifier = Modifier.size(26.dp))
                Spacer(Modifier.width(14.dp))
                Column(Modifier.weight(1f)) {
                    Text(localizeAccountName(acc.name, lang), color = Color.White, fontSize = 15.sp, fontWeight = FontWeight.SemiBold)
                    Text(formatMoney(balances[acc.id] ?: 0.0, currency), color = Color.White.copy(alpha = 0.85f), fontSize = 12.sp)
                }
                if (accounts.size > 1) {
                    IconButton(onClick = { deletingAcc = acc }, modifier = Modifier.size(32.dp)) {
                        Icon(Icons.Outlined.DeleteOutline, trStr("delete", lang), tint = Color.White.copy(alpha = 0.85f))
                    }
                }
            }
            HorizontalDivider(color = Color.White.copy(alpha = 0.14f))
        }
    }

    if (showCreate || editingAcc != null) {
        val origDisp = editingAcc?.name?.let { localizeAccountName(it, lang) } ?: ""
        var name by remember(editingAcc) { mutableStateOf(origDisp) }
        var initBal by remember(editingAcc) { mutableStateOf((editingAcc?.initialBalance ?: 0.0).toString()) }
        AlertDialog(
            onDismissRequest = { showCreate = false; editingAcc = null },
            containerColor = c.bgSurface,
            title = { Text(trStr(if (editingAcc == null) "acc_new_title" else "acc_edit_title", lang), color = c.textPrimary) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    OutlinedTextField(value = name, onValueChange = { name = it }, label = { Text(trStr("acc_name_label", lang)) }, singleLine = true)
                    OutlinedTextField(
                        value = initBal,
                        onValueChange = { initBal = it },
                        label = { Text(trStr("acc_init_bal_label", lang)) },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                        singleLine = true,
                    )
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    if (name.isNotBlank()) {
                        val finalName = if (editingAcc != null && name.trim() == origDisp) editingAcc!!.name else name.trim()
                        onSave(editingAcc?.id, finalName, initBal.replace(",", ".").toDoubleOrNull() ?: 0.0)
                        showCreate = false; editingAcc = null
                    }
                }) { Text(trStr("save", lang), color = c.accentGreen, fontWeight = FontWeight.Bold) }
            },
            dismissButton = {
                TextButton(onClick = { showCreate = false; editingAcc = null }) { Text(trStr("cancel", lang), color = c.textSecondary) }
            }
        )
    }

    deletingAcc?.let { acc ->
        val disp = localizeAccountName(acc.name, lang)
        AlertDialog(
            onDismissRequest = { deletingAcc = null },
            containerColor = c.bgSurface,
            title = { Text(trStr("acc_delete_title", lang), color = c.textPrimary) },
            text = {
                Text(
                    if (lang == "en") "Delete account '$disp' and its records?" else "'$disp' hesabı ve işlemleri silinsin mi?",
                    color = c.textSecondary,
                )
            },
            confirmButton = {
                TextButton(onClick = { onDelete(acc.id); deletingAcc = null }) {
                    Text(trStr("delete", lang), color = c.expenseRed, fontWeight = FontWeight.Bold)
                }
            },
            dismissButton = {
                TextButton(onClick = { deletingAcc = null }) { Text(trStr("cancel", lang), color = c.textSecondary) }
            }
        )
    }
}

@Composable
private fun HubCurrenciesTab(selectedCurrency: String, lang: String, onSelect: (String) -> Unit) {
    LazyColumn(modifier = Modifier.fillMaxSize()) {
        item { PanelSectionHeader(trStr("sec_currencies", lang)) }
        items(CURRENCY_MAP.entries.toList(), key = { it.key }) { (code, triple) ->
            val active = code == selectedCurrency
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable { onSelect(code) }
                    .padding(horizontal = 16.dp, vertical = 14.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Text(
                    if (active) "✓" else " ",
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.width(24.dp),
                )
                Text(
                    "${triple.first}  $code — ${currencyDisplayName(code, lang)}",
                    color = Color.White,
                    fontSize = 15.sp,
                    fontWeight = if (active) FontWeight.Bold else FontWeight.Normal,
                )
            }
            HorizontalDivider(color = Color.White.copy(alpha = 0.14f))
        }
    }
}

@Composable
private fun HubSettingsTab(
    state: ParalogyUiState,
    statusMessage: String?,
    onToggleTheme: () -> Unit,
    onSelectLanguage: (String) -> Unit,
    onSelectCurrency: (String) -> Unit,
    onSetBudget: (Boolean, Double) -> Unit,
    onSetCarryOver: (Boolean) -> Unit,
    onSetRecurringEnabled: (Boolean) -> Unit,
    onDeleteRecurringRule: (Long) -> Unit,
    onSetFirstDayWeek: (Int) -> Unit,
    onSetFirstDayMonth: (Int) -> Unit,
    onSetPinCode: (String) -> Unit,
    onExportCsv: () -> Unit,
    onExportJson: () -> Unit,
    onImportJson: () -> Unit,
    onClearData: () -> Unit,
) {
    val c = LocalParalogyColors.current
    val lang = state.language
    var showBudgetDialog by remember { mutableStateOf(false) }
    var showMonthDayDialog by remember { mutableStateOf(false) }
    var showPinDialog by remember { mutableStateOf(false) }
    var showRecurringDialog by remember { mutableStateOf(false) }
    var confirmClear by remember { mutableStateOf(false) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
    ) {
        PanelSectionHeader(trStr("sec_balance", lang))
        SettingCheckboxRow(
            label = if (state.budgetEnabled && state.budgetAmount > 0)
                "${trStr("budget_mode", lang)} (${formatMoney(state.budgetAmount, state.currency)})"
            else trStr("budget_mode", lang),
            checked = state.budgetEnabled,
            onToggle = {
                if (!state.budgetEnabled) showBudgetDialog = true else onSetBudget(false, state.budgetAmount)
            },
            onLabelClick = { showBudgetDialog = true },
        )
        SettingCheckboxRow(
            label = trStr("carry_over", lang),
            checked = state.carryOver,
            onToggle = { onSetCarryOver(!state.carryOver) },
        )
        SettingCheckboxRow(
            label = "${trStr("future_recurring", lang)} (${state.recurringRules.size})",
            checked = state.recurringEnabled,
            onToggle = { onSetRecurringEnabled(!state.recurringEnabled) },
            onLabelClick = { showRecurringDialog = true },
        )

        PanelSectionHeader(trStr("sec_general", lang))
        SettingCheckboxRow(
            label = trStr("dark_theme", lang),
            checked = state.theme == "dark",
            onToggle = { onToggleTheme() },
        )
        SettingValueRow(trStr("language_label", lang), if (lang == "en") "English" else "Türkçe") {
            onSelectLanguage(if (lang == "tr") "en" else "tr")
        }
        SettingValueRow(trStr("currency_label", lang), state.currency) {
            val codes = CURRENCY_MAP.keys.toList()
            val next = codes[(codes.indexOf(state.currency) + 1) % codes.size]
            onSelectCurrency(next)
        }
        SettingValueRow(trStr("first_day_week", lang), if (state.firstDayWeek == 6) trStr("sun_short", lang) else trStr("mon_short", lang)) {
            onSetFirstDayWeek(if (state.firstDayWeek == 0) 6 else 0)
        }
        SettingValueRow(trStr("first_day_month", lang), state.firstDayMonth.toString()) {
            showMonthDayDialog = true
        }
        SettingValueRow(trStr("passcode_protection", lang), trStr(if (state.pinCode.isNotEmpty()) "pin_active" else "pin_off", lang)) {
            showPinDialog = true
        }

        PanelSectionHeader(trStr("sec_backup", lang))
        SettingActionRow(Icons.Outlined.Share, trStr("export_csv", lang), onExportCsv)
        SettingActionRow(Icons.Outlined.CloudUpload, trStr("create_backup", lang), onExportJson)
        SettingActionRow(Icons.Outlined.CloudDownload, trStr("restore_data", lang), onImportJson)
        SettingActionRow(Icons.Outlined.DeleteForever, trStr("clear_data", lang)) { confirmClear = true }

        statusMessage?.let {
            Text(
                it,
                color = Color.White,
                fontWeight = FontWeight.SemiBold,
                fontSize = 13.sp,
                modifier = Modifier.padding(16.dp),
            )
        }
        Spacer(Modifier.height(20.dp))
    }

    if (showBudgetDialog) {
        var txt by remember { mutableStateOf(if (state.budgetAmount > 0) state.budgetAmount.toLong().toString() else "10000") }
        AlertDialog(
            onDismissRequest = { showBudgetDialog = false },
            containerColor = c.bgSurface,
            title = { Text(trStr("budget_dialog_title", lang), color = c.textPrimary) },
            text = {
                OutlinedTextField(
                    value = txt,
                    onValueChange = { txt = it },
                    label = { Text("${trStr("budget_amount_label", lang)} (${state.currency})") },
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                    singleLine = true,
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    val v = txt.replace(",", ".").toDoubleOrNull() ?: 0.0
                    onSetBudget(v > 0, v)
                    showBudgetDialog = false
                }) { Text(trStr("save", lang), color = c.accentGreen, fontWeight = FontWeight.Bold) }
            },
            dismissButton = {
                TextButton(onClick = { showBudgetDialog = false }) { Text(trStr("cancel", lang), color = c.textSecondary) }
            }
        )
    }

    if (showMonthDayDialog) {
        var txt by remember { mutableStateOf(state.firstDayMonth.toString()) }
        AlertDialog(
            onDismissRequest = { showMonthDayDialog = false },
            containerColor = c.bgSurface,
            title = { Text(trStr("first_day_month_title", lang), color = c.textPrimary) },
            text = {
                OutlinedTextField(
                    value = txt,
                    onValueChange = { txt = it },
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                    singleLine = true,
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    txt.toIntOrNull()?.let { onSetFirstDayMonth(it.coerceIn(1, 28)) }
                    showMonthDayDialog = false
                }) { Text(trStr("save", lang), color = c.accentGreen, fontWeight = FontWeight.Bold) }
            },
            dismissButton = {
                TextButton(onClick = { showMonthDayDialog = false }) { Text(trStr("cancel", lang), color = c.textSecondary) }
            }
        )
    }

    if (showPinDialog) {
        var pinTxt by remember { mutableStateOf("") }
        AlertDialog(
            onDismissRequest = { showPinDialog = false },
            containerColor = c.bgSurface,
            title = { Text(trStr("pin_dialog_title", lang), color = c.textPrimary) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(
                        trStr(if (state.pinCode.isNotEmpty()) "pin_dialog_replace" else "pin_dialog_new", lang),
                        color = c.textSecondary, fontSize = 13.sp,
                    )
                    OutlinedTextField(
                        value = pinTxt,
                        onValueChange = { if (it.length <= 4 && it.all(Char::isDigit)) pinTxt = it },
                        label = { Text(trStr("pin_label", lang)) },
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.NumberPassword),
                        singleLine = true,
                    )
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    if (pinTxt.isEmpty() || pinTxt.length == 4) {
                        onSetPinCode(pinTxt)
                        showPinDialog = false
                    }
                }) { Text(trStr("save", lang), color = c.accentGreen, fontWeight = FontWeight.Bold) }
            },
            dismissButton = {
                TextButton(onClick = { showPinDialog = false }) { Text(trStr("cancel", lang), color = c.textSecondary) }
            }
        )
    }

    if (showRecurringDialog) {
        AlertDialog(
            onDismissRequest = { showRecurringDialog = false },
            containerColor = c.bgSurface,
            title = { Text(trStr("recurring_title", lang), color = c.textPrimary) },
            text = {
                if (state.recurringRules.isEmpty()) {
                    Text(trStr("recurring_empty", lang), color = c.textSecondary)
                } else {
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        state.recurringRules.forEach { r ->
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                val cname = r.categoryName?.let { localizeCategoryName(it, lang) } ?: trStr(r.type, lang)
                                Text(
                                    "$cname · ${formatMoney(r.amount, state.currency)} (${r.nextDate})",
                                    color = c.textPrimary, fontSize = 13.sp, modifier = Modifier.weight(1f),
                                )
                                IconButton(onClick = { onDeleteRecurringRule(r.id) }) {
                                    Icon(Icons.Outlined.DeleteOutline, trStr("delete", lang), tint = c.expenseRed)
                                }
                            }
                        }
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { showRecurringDialog = false }) { Text(trStr("close", lang), color = c.accentGreen) }
            }
        )
    }

    if (confirmClear) {
        AlertDialog(
            onDismissRequest = { confirmClear = false },
            containerColor = c.bgSurface,
            title = { Text(trStr("clear_confirm_title", lang), color = c.textPrimary) },
            text = { Text(trStr("clear_confirm_msg", lang), color = c.textSecondary) },
            confirmButton = {
                TextButton(onClick = { onClearData(); confirmClear = false }) {
                    Text(trStr("clear_btn", lang), color = c.expenseRed, fontWeight = FontWeight.Bold)
                }
            },
            dismissButton = {
                TextButton(onClick = { confirmClear = false }) { Text(trStr("cancel", lang), color = c.textSecondary) }
            }
        )
    }
}

@Composable
private fun SettingCheckboxRow(
    label: String,
    checked: Boolean,
    onToggle: () -> Unit,
    onLabelClick: (() -> Unit)? = null,
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { (onLabelClick ?: onToggle).invoke() }
            .padding(horizontal = 8.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Checkbox(
            checked = checked,
            onCheckedChange = { onToggle() },
            colors = CheckboxDefaults.colors(
                checkedColor = Color.White,
                uncheckedColor = Color.White,
                checkmarkColor = Color(0xFF3378D0),
            )
        )
        Text(label, color = Color.White, fontSize = 15.sp)
    }
}

@Composable
private fun SettingValueRow(label: String, value: String, onClick: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() }
            .padding(horizontal = 16.dp, vertical = 14.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(label, color = Color.White, fontSize = 15.sp)
        Text(
            value,
            color = Color.White,
            fontSize = 15.sp,
            fontWeight = FontWeight.SemiBold,
            textAlign = TextAlign.End,
        )
    }
}

@Composable
private fun SettingActionRow(icon: ImageVector, label: String, onClick: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() }
            .padding(horizontal = 16.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Icon(icon, null, tint = Color.White, modifier = Modifier.size(22.dp))
        Spacer(Modifier.width(14.dp))
        Text(label, color = Color.White, fontSize = 15.sp)
    }
}

@Composable
fun CategoryEditorDialog(
    cat: Category?,
    defaultType: String = "expense",
    lang: String = "tr",
    onDismiss: () -> Unit,
    onDelete: (() -> Unit)? = null,
    onSave: (String, String, String, String) -> Unit,
) {
    val c = LocalParalogyColors.current
    val origDisp = cat?.name?.let { localizeCategoryName(it, lang) } ?: ""
    var name by remember { mutableStateOf(origDisp) }
    var type by remember { mutableStateOf(cat?.type ?: defaultType) }
    var icon by remember { mutableStateOf(cat?.icon ?: if (defaultType == "income") "salary" else "food") }
    var colorHex by remember { mutableStateOf(cat?.colorHex ?: PALETTE_HEX_COLORS.first()) }

    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = c.bgSurface,
        title = { Text(trStr(if (cat == null) "cat_new_title" else "cat_edit_title", lang), color = c.textPrimary) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                OutlinedTextField(
                    value = name,
                    onValueChange = { name = it },
                    label = { Text(trStr("cat_name_label", lang)) },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                if (cat == null) {
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        FilterChip(selected = type == "expense", onClick = { type = "expense" }, label = { Text(trStr("expense", lang)) })
                        FilterChip(selected = type == "income", onClick = { type = "income" }, label = { Text(trStr("income", lang)) })
                    }
                }
                Text(trStr("color_label", lang), color = c.textSecondary, fontSize = 12.sp)
                LazyVerticalGrid(
                    columns = GridCells.Fixed(8),
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp),
                    modifier = Modifier.height(72.dp),
                ) {
                    items(PALETTE_HEX_COLORS) { hx ->
                        Box(
                            modifier = Modifier
                                .size(28.dp)
                                .clip(CircleShape)
                                .background(parseHexColor(hx))
                                .border(if (hx == colorHex) 2.5.dp else 0.dp, c.textPrimary, CircleShape)
                                .clickable { colorHex = hx }
                        )
                    }
                }
                Text(trStr("icon_label", lang), color = c.textSecondary, fontSize = 12.sp)
                LazyVerticalGrid(
                    columns = GridCells.Fixed(5),
                    horizontalArrangement = Arrangement.spacedBy(6.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp),
                    modifier = Modifier.height(148.dp),
                ) {
                    items(ALL_ICON_KEYS) { key ->
                        val sel = key == icon
                        val tint = if (sel) Color.White else parseHexColor(colorHex)
                        Box(
                            modifier = Modifier
                                .size(40.dp)
                                .clip(RoundedCornerShape(8.dp))
                                .background(if (sel) parseHexColor(colorHex) else c.bgCanvas)
                                .clickable { icon = key },
                            contentAlignment = Alignment.Center,
                        ) {
                            Icon(categoryIconVector(key), null, tint = tint, modifier = Modifier.size(22.dp))
                        }
                    }
                }
            }
        },
        confirmButton = {
            TextButton(onClick = {
                if (name.isNotBlank()) {
                    val finalName = if (cat != null && name.trim() == origDisp) cat.name else name.trim()
                    onSave(finalName, type, icon, colorHex)
                }
            }) {
                Text(trStr("save", lang), color = c.accentGreen, fontWeight = FontWeight.Bold)
            }
        },
        dismissButton = {
            Row {
                if (cat != null && onDelete != null) {
                    TextButton(onClick = onDelete) { Text(trStr("delete", lang), color = c.expenseRed) }
                }
                TextButton(onClick = onDismiss) { Text(trStr("cancel", lang), color = c.textSecondary) }
            }
        }
    )
}
