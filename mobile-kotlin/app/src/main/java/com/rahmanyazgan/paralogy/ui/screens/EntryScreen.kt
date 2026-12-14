package com.rahmanyazgan.paralogy.ui.screens

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.shape.RoundedCornerShape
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
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.rahmanyazgan.paralogy.data.*
import com.rahmanyazgan.paralogy.ui.theme.LocalParalogyColors
import com.rahmanyazgan.paralogy.ui.theme.categoryIconVector
import com.rahmanyazgan.paralogy.ui.theme.parseHexColor
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneOffset

private val RECURRING_KEYS = listOf(
    "" to "rec_none",
    "daily" to "rec_daily",
    "weekly" to "rec_weekly",
    "monthly" to "rec_monthly",
    "yearly" to "rec_yearly",
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun EntryScreen(
    initialType: String,
    accounts: List<Account>,
    expenseCategories: List<Category>,
    incomeCategories: List<Category>,
    currency: String,
    language: String,
    preselectedCategoryId: Long?,
    defaultAccountId: Long?,
    editTx: TransactionItem?,
    onBack: () -> Unit,
    onCreateCategory: (name: String, type: String, icon: String, colorHex: String) -> Unit,
    onSave: (editId: Long?, type: String, amount: Double, accountId: Long, date: String, categoryId: Long, note: String, recurringFreq: String) -> Unit,
    onDelete: ((Long) -> Unit)? = null,
) {
    val c = LocalParalogyColors.current
    var actualType by remember { mutableStateOf(editTx?.type ?: initialType) }
    val categories = remember(actualType, expenseCategories, incomeCategories, language) {
        val src = if (actualType == "expense") expenseCategories else incomeCategories
        src.sortedBy { localizeCategoryName(it.name, language).lowercase() }
    }

    var expr by remember {
        mutableStateOf(
            if (editTx != null) {
                if (editTx.amount == editTx.amount.toLong().toDouble()) editTx.amount.toLong().toString()
                else editTx.amount.toString()
            } else "0"
        )
    }
    var note by remember { mutableStateOf(editTx?.note ?: "") }
    var selectedDate by remember { mutableStateOf(editTx?.date ?: LocalDate.now().toString()) }
    var selectedAccountId by remember {
        mutableStateOf(editTx?.accountId ?: defaultAccountId ?: accounts.firstOrNull()?.id ?: 1L)
    }
    var selectedCategoryId by remember { mutableStateOf(editTx?.categoryId ?: preselectedCategoryId) }
    var recurringFreq by remember { mutableStateOf("") }

    var showingCategoryGrid by remember { mutableStateOf(false) }
    var showAccountMenu by remember { mutableStateOf(false) }
    var showRecurringMenu by remember { mutableStateOf(false) }
    var showDatePicker by remember { mutableStateOf(false) }
    var showAddCategoryDialog by remember { mutableStateOf(false) }
    var confirmDelete by remember { mutableStateOf(false) }
    var errorMsg by remember { mutableStateOf<String?>(null) }

    BackHandler(enabled = showingCategoryGrid) {
        showingCategoryGrid = false
    }

    val selectedAccount = accounts.find { it.id == selectedAccountId } ?: accounts.firstOrNull()
    val selectedCategory = categories.find { it.id == selectedCategoryId }

    fun pressKey(key: String) {
        errorMsg = null
        when (key) {
            "=" -> {
                expr = try {
                    val v = evaluateExpression(expr)
                    if (v < 0) "0" else if (v == v.toLong().toDouble()) v.toLong().toString() else v.toString()
                } catch (_: Exception) { "0" }
            }
            "+", "-", "×", "÷" -> {
                expr = if (expr.isNotEmpty() && expr.last() in listOf('+', '-', '×', '÷')) {
                    expr.dropLast(1) + key
                } else expr + key
            }
            "." -> {
                val lastPart = expr.split('+', '-', '×', '÷').last()
                if (!lastPart.contains('.')) {
                    expr = if (lastPart.isEmpty()) "${expr}0." else "$expr."
                }
            }
            else -> {
                expr = if (expr == "0") key else expr + key
            }
        }
    }

    fun commitWithCategory(catId: Long) {
        val amount = try {
            evaluateExpression(expr)
        } catch (e: Exception) {
            errorMsg = e.message ?: trStr("invalid_expr", language)
            showingCategoryGrid = false
            return
        }
        if (amount <= 0) {
            errorMsg = trStr("amount_gt_zero", language)
            showingCategoryGrid = false
            return
        }
        onSave(editTx?.id, actualType, amount, selectedAccountId, selectedDate, catId, note, recurringFreq)
    }

    fun onPrimaryAction() {
        val amount = try {
            evaluateExpression(expr)
        } catch (e: Exception) {
            errorMsg = e.message ?: trStr("invalid_expr", language)
            return
        }
        if (amount <= 0) {
            errorMsg = trStr("amount_gt_zero", language)
            return
        }
        val cid = selectedCategoryId
        if (cid == null) {
            showingCategoryGrid = true
        } else {
            onSave(editTx?.id, actualType, amount, selectedAccountId, selectedDate, cid, note, recurringFreq)
        }
    }

    Scaffold(
        containerColor = c.bgCanvas,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = c.topBar,
                    titleContentColor = c.topBarText,
                    navigationIconContentColor = c.topBarText,
                    actionIconContentColor = c.topBarText,
                ),
                navigationIcon = {
                    IconButton(onClick = {
                        if (showingCategoryGrid) showingCategoryGrid = false else onBack()
                    }) {
                        Icon(Icons.AutoMirrored.Outlined.ArrowBack, contentDescription = "Geri")
                    }
                },
                title = {
                    val base = when {
                        editTx != null -> trStr("edit_tx", language)
                        actualType == "expense" -> trStr("new_expense", language)
                        else -> trStr("new_income", language)
                    }
                    Text(if (recurringFreq.isNotBlank()) "$base 🔁" else base, fontWeight = FontWeight.SemiBold)
                },
                actions = {
                    if (editTx == null) {
                        Box {
                            IconButton(onClick = { showRecurringMenu = true }) {
                                Icon(Icons.Outlined.Repeat, contentDescription = "Yinelenen")
                            }
                            DropdownMenu(
                                expanded = showRecurringMenu,
                                onDismissRequest = { showRecurringMenu = false },
                                containerColor = c.bgSurface,
                            ) {
                                RECURRING_KEYS.forEach { (freq, key) ->
                                    val mark = if (recurringFreq == freq) "✓ " else ""
                                    DropdownMenuItem(
                                        text = { Text("$mark${trStr(key, language)}", color = c.textPrimary) },
                                        onClick = { recurringFreq = freq; showRecurringMenu = false }
                                    )
                                }
                            }
                        }
                        IconButton(onClick = {
                            actualType = if (actualType == "expense") "income" else "expense"
                            selectedCategoryId = null
                        }) {
                            Icon(Icons.Outlined.SwapHoriz, contentDescription = "Tür Değiştir")
                        }
                    } else if (onDelete != null) {
                        IconButton(onClick = { confirmDelete = true }) {
                            Icon(Icons.Outlined.DeleteOutline, contentDescription = "Sil")
                        }
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(horizontal = 14.dp, vertical = 8.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            // Ortalanmış Tarih Satırı (Resim 1, 2, 3 tarzı)
            Row(
                modifier = Modifier
                    .clip(RoundedCornerShape(8.dp))
                    .clickable { showDatePicker = true }
                    .padding(horizontal = 12.dp, vertical = 6.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                Icon(Icons.Outlined.CalendarToday, null, tint = c.textSecondary, modifier = Modifier.size(16.dp))
                Spacer(Modifier.width(6.dp))
                Text(fullLocalizedDateWithWeekday(selectedDate, language), color = c.textPrimary, fontSize = 14.sp, fontWeight = FontWeight.Medium)
            }

            // #3378D0 Mavi Tutar Bandı (Solda tıklanabilir Hesap/TRY, Ortada Tutar, Sağda Silme)
            Surface(
                color = c.accentGreen,
                shape = RoundedCornerShape(6.dp),
                shadowElevation = 2.dp,
                modifier = Modifier.fillMaxWidth(),
            ) {
                Row(
                    modifier = Modifier.padding(horizontal = 10.dp, vertical = 12.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Box {
                        Column(
                            horizontalAlignment = Alignment.CenterHorizontally,
                            modifier = Modifier
                                .clip(RoundedCornerShape(6.dp))
                                .clickable { showAccountMenu = true }
                                .padding(horizontal = 8.dp, vertical = 4.dp),
                        ) {
                            Icon(
                                categoryIconVector(selectedAccount?.icon ?: "cash"),
                                contentDescription = "Hesap Seç",
                                tint = Color.White,
                                modifier = Modifier.size(26.dp),
                            )
                            Text(
                                "${localizeAccountName(selectedAccount?.name ?: "Nakit", language)} · $currency",
                                color = Color.White.copy(alpha = 0.92f),
                                fontSize = 10.sp,
                                fontWeight = FontWeight.SemiBold,
                            )
                        }
                        DropdownMenu(
                            expanded = showAccountMenu,
                            onDismissRequest = { showAccountMenu = false },
                            containerColor = c.bgSurface,
                        ) {
                            accounts.forEach { acc ->
                                DropdownMenuItem(
                                    text = { Text("${localizeAccountName(acc.name, language)} ($currency)", color = c.textPrimary) },
                                    onClick = { selectedAccountId = acc.id; showAccountMenu = false }
                                )
                            }
                        }
                    }

                    VerticalDivider(
                        color = Color.White.copy(alpha = 0.4f),
                        modifier = Modifier.height(42.dp).padding(horizontal = 4.dp),
                    )

                    Text(
                        text = expr,
                        color = Color.White,
                        fontSize = 34.sp,
                        fontWeight = FontWeight.SemiBold,
                        textAlign = TextAlign.Center,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                        modifier = Modifier
                            .weight(1f)
                            .clickable { showingCategoryGrid = false }
                            .padding(horizontal = 8.dp),
                    )

                    IconButton(onClick = {
                        expr = if (expr.length > 1) expr.dropLast(1) else "0"
                    }) {
                        Icon(Icons.AutoMirrored.Outlined.Backspace, contentDescription = "Sil", tint = Color.White)
                    }
                }
            }

            errorMsg?.let {
                Text(it, color = c.expenseRed, fontSize = 12.sp)
            }

            // Not alanı (yalnızca hesap makinesi görünümündeyken veya not doluysa)
            if (!showingCategoryGrid) {
                OutlinedTextField(
                    value = note,
                    onValueChange = { note = it },
                    placeholder = { Text("✎  ${trStr("note_placeholder", language)}", color = c.textSecondary) },
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(8.dp),
                )
                Spacer(Modifier.weight(1f))

                // 4x4 Dahili Hesap Makinesi
                val rows = listOf(
                    listOf("1", "2", "3", "+"),
                    listOf("4", "5", "6", "-"),
                    listOf("7", "8", "9", "×"),
                    listOf(".", "0", "=", "÷"),
                )
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    rows.forEach { row ->
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(6.dp),
                        ) {
                            row.forEach { key ->
                                val isOp = key in listOf("+", "-", "×", "÷", "=")
                                Surface(
                                    color = if (isOp) c.pillBg else c.bgSurface,
                                    shape = RoundedCornerShape(4.dp),
                                    border = BorderStroke(1.dp, c.accentGreen),
                                    modifier = Modifier
                                        .weight(1f)
                                        .height(54.dp)
                                        .clickable { pressKey(key) },
                                ) {
                                    Box(contentAlignment = Alignment.Center) {
                                        Text(
                                            key,
                                            color = c.textPrimary,
                                            fontSize = 22.sp,
                                            fontWeight = if (isOp) FontWeight.SemiBold else FontWeight.Normal,
                                        )
                                    }
                                }
                            }
                        }
                    }
                }

                // Alt Kategori Seçin / Kaydet satırı
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    if (selectedCategory != null) {
                        OutlinedButton(
                            onClick = { showingCategoryGrid = true },
                            shape = RoundedCornerShape(4.dp),
                            border = BorderStroke(1.dp, c.accentGreen),
                            modifier = Modifier.height(50.dp),
                        ) {
                            Icon(
                                categoryIconVector(selectedCategory.icon),
                                null,
                                tint = parseHexColor(selectedCategory.colorHex),
                                modifier = Modifier.size(18.dp),
                            )
                            Spacer(Modifier.width(4.dp))
                            Text(trStr("change", language), color = c.textPrimary, fontSize = 12.sp)
                        }
                    }

                    if (selectedCategory != null) {
                        Button(
                            onClick = { onPrimaryAction() },
                            colors = ButtonDefaults.buttonColors(containerColor = c.accentGreen),
                            shape = RoundedCornerShape(4.dp),
                            modifier = Modifier.weight(1f).height(50.dp),
                        ) {
                            val prefix = if (editTx != null) trStr("update_prefix", language) else trStr("add_new", language)
                            Text("$prefix: ${localizeCategoryName(selectedCategory.name, language).uppercase()}", color = Color.White, fontWeight = FontWeight.Bold)
                        }
                    } else {
                        Surface(
                            color = c.bgSurface,
                            shape = RoundedCornerShape(4.dp),
                            border = BorderStroke(1.dp, c.accentGreen),
                            modifier = Modifier
                                .fillMaxWidth()
                                .height(50.dp)
                                .clickable { onPrimaryAction() },
                        ) {
                            Box(contentAlignment = Alignment.Center) {
                                Text(
                                    trStr("pick_category", language),
                                    color = c.textSecondary,
                                    fontWeight = FontWeight.SemiBold,
                                    fontSize = 14.sp,
                                )
                            }
                        }
                    }
                }
            } else {
                // Satır İçi 3 Sütunlu Kategori Izgarası + Sonda '+ EKLE' Kartı (Resim 1 & 3 birebir akış)
                LazyVerticalGrid(
                    columns = GridCells.Fixed(3),
                    contentPadding = PaddingValues(vertical = 8.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp),
                    modifier = Modifier.weight(1f).fillMaxWidth(),
                ) {
                    items(categories, key = { it.id }) { cat ->
                        val catColor = parseHexColor(cat.colorHex)
                        Surface(
                            color = c.bgSurface,
                            shape = RoundedCornerShape(4.dp),
                            border = BorderStroke(1.dp, c.divider),
                            shadowElevation = 1.dp,
                            modifier = Modifier
                                .height(86.dp)
                                .clickable {
                                    selectedCategoryId = cat.id
                                    commitWithCategory(cat.id)
                                }
                        ) {
                            Column(
                                modifier = Modifier.fillMaxSize().padding(6.dp),
                                horizontalAlignment = Alignment.CenterHorizontally,
                                verticalArrangement = Arrangement.Center,
                            ) {
                                Icon(categoryIconVector(cat.icon), null, tint = catColor, modifier = Modifier.size(32.dp))
                                Spacer(Modifier.height(6.dp))
                                Text(
                                    localizeCategoryName(cat.name, language),
                                    color = catColor,
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.Medium,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                )
                            }
                        }
                    }

                    // Son kutu: '+ EKLE'
                    item(key = "add_new_category") {
                        Surface(
                            color = Color.Transparent,
                            shape = RoundedCornerShape(4.dp),
                            border = BorderStroke(1.dp, c.divider),
                            modifier = Modifier
                                .height(86.dp)
                                .clickable { showAddCategoryDialog = true },
                        ) {
                            Column(
                                modifier = Modifier.fillMaxSize().padding(6.dp),
                                horizontalAlignment = Alignment.CenterHorizontally,
                                verticalArrangement = Arrangement.Center,
                            ) {
                                Icon(Icons.Outlined.AddCircleOutline, null, tint = c.textSecondary, modifier = Modifier.size(32.dp))
                                Spacer(Modifier.height(6.dp))
                                Text(trStr("add_new", language), color = c.textSecondary, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                            }
                        }
                    }
                }
            }
        }
    }

    if (showAddCategoryDialog) {
        CategoryEditorDialog(
            cat = null,
            defaultType = actualType,
            lang = language,
            onDismiss = { showAddCategoryDialog = false },
            onSave = { name, type, icon, colorHex ->
                onCreateCategory(name, type, icon, colorHex)
                showAddCategoryDialog = false
            }
        )
    }

    if (showDatePicker) {
        val initMillis = remember(selectedDate) {
            try {
                LocalDate.parse(selectedDate).atStartOfDay(ZoneOffset.UTC).toInstant().toEpochMilli()
            } catch (_: Exception) { null }
        }
        val datePickerState = rememberDatePickerState(initialSelectedDateMillis = initMillis)
        DatePickerDialog(
            onDismissRequest = { showDatePicker = false },
            confirmButton = {
                TextButton(onClick = {
                    datePickerState.selectedDateMillis?.let { ms ->
                        selectedDate = Instant.ofEpochMilli(ms).atZone(ZoneOffset.UTC).toLocalDate().toString()
                    }
                    showDatePicker = false
                }) { Text(trStr("ok", language)) }
            },
            dismissButton = {
                TextButton(onClick = { showDatePicker = false }) { Text(trStr("cancel", language)) }
            }
        ) {
            DatePicker(state = datePickerState)
        }
    }

    if (confirmDelete && editTx != null && onDelete != null) {
        AlertDialog(
            onDismissRequest = { confirmDelete = false },
            containerColor = c.bgSurface,
            title = { Text(trStr("delete_tx_title", language), color = c.textPrimary) },
            text = { Text(trStr("delete_tx_msg", language), color = c.textSecondary) },
            confirmButton = {
                TextButton(onClick = { confirmDelete = false; onDelete(editTx.id) }) {
                    Text(trStr("delete", language), color = c.expenseRed, fontWeight = FontWeight.Bold)
                }
            },
            dismissButton = {
                TextButton(onClick = { confirmDelete = false }) { Text(trStr("cancel", language), color = c.textSecondary) }
            }
        )
    }
}
