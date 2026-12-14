package com.rahmanyazgan.paralogy.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.outlined.FormatListBulleted
import androidx.compose.material.icons.outlined.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.rahmanyazgan.paralogy.data.*
import com.rahmanyazgan.paralogy.ui.theme.LocalParalogyColors
import com.rahmanyazgan.paralogy.ui.theme.categoryIconVector
import com.rahmanyazgan.paralogy.ui.theme.parseHexColor
import kotlinx.coroutines.launch
import java.time.Instant
import java.time.LocalDate
import java.time.ZoneOffset
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.roundToInt
import kotlin.math.sin

private val SLOT_POSITIONS = listOf(
    0.13f to 0.09f, 0.38f to 0.09f, 0.62f to 0.09f, 0.87f to 0.09f,
    0.90f to 0.28f, 0.90f to 0.43f, 0.90f to 0.57f, 0.90f to 0.72f,
    0.87f to 0.91f, 0.62f to 0.91f, 0.38f to 0.91f, 0.13f to 0.91f,
    0.10f to 0.72f, 0.10f to 0.57f, 0.10f to 0.43f, 0.10f to 0.28f,
)
private const val START_ANGLE_DEG = -135f

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HomeScreen(
    state: ParalogyUiState,
    onToggleList: () -> Unit,
    onSearchChange: (String) -> Unit,
    onSelectAccount: (Long?) -> Unit,
    onSelectPeriod: (PeriodType, Pair<String, String>?) -> Unit,
    onShiftPeriod: (Int) -> Unit,
    onAddExpense: (Long?) -> Unit,
    onAddIncome: () -> Unit,
    onEditTransaction: (TransactionItem) -> Unit,
    onOpenTransfer: () -> Unit,
    onOpenRightHub: (Int) -> Unit,
) {
    val c = LocalParalogyColors.current
    val lang = state.language
    val drawerState = rememberDrawerState(DrawerValue.Closed)
    val scope = rememberCoroutineScope()

    var showSearchBar by remember { mutableStateOf(state.searchQuery.isNotBlank()) }
    var showAccountDropdown by remember { mutableStateOf(false) }
    var showRangePicker by remember { mutableStateOf(false) }

    val activeAccountName = state.selectedAccountId?.let { id ->
        state.accounts.find { it.id == id }?.name?.let { localizeAccountName(it, lang) }
    } ?: trStr("all_accounts", lang)

    ModalNavigationDrawer(
        drawerState = drawerState,
        drawerContent = {
            // Resim 9 tarzı Sol Çekmece: Üstte hesap kutusu + çerçeveli dönem kartları + Tarih seçin
            ModalDrawerSheet(
                drawerContainerColor = c.bgCanvas,
                modifier = Modifier.width(276.dp),
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .verticalScroll(rememberScrollState())
                        .padding(14.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp),
                ) {
                    // Üst Hesap Seçici Kutu
                    Box {
                        Surface(
                            color = c.bgSurface,
                            shape = RoundedCornerShape(6.dp),
                            border = BorderStroke(1.2.dp, c.accentGreen),
                            modifier = Modifier
                                .fillMaxWidth()
                                .clickable { showAccountDropdown = true },
                        ) {
                            Row(
                                modifier = Modifier.padding(horizontal = 12.dp, vertical = 10.dp),
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                Icon(
                                    Icons.Outlined.Sell,
                                    contentDescription = null,
                                    tint = Color(0xFFD4AC2B),
                                    modifier = Modifier.size(24.dp),
                                )
                                Spacer(Modifier.width(10.dp))
                                Column(Modifier.weight(1f)) {
                                    Text(activeAccountName, color = c.textPrimary, fontWeight = FontWeight.SemiBold, fontSize = 14.sp)
                                    Text(state.currency, color = c.textSecondary, fontSize = 11.sp)
                                }
                                Icon(Icons.Outlined.ArrowDropDown, null, tint = c.accentGreen)
                            }
                        }
                        DropdownMenu(
                            expanded = showAccountDropdown,
                            onDismissRequest = { showAccountDropdown = false },
                            containerColor = c.bgSurface,
                        ) {
                            val totalAll = state.accountBalances.values.sum()
                            DropdownMenuItem(
                                text = {
                                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                        Text(trStr("all_accounts", lang), color = c.textPrimary)
                                        Spacer(Modifier.width(12.dp))
                                        Text(formatMoney(totalAll, state.currency), color = c.textSecondary, fontSize = 12.sp)
                                    }
                                },
                                onClick = {
                                    showAccountDropdown = false
                                    onSelectAccount(null)
                                    scope.launch { drawerState.close() }
                                }
                            )
                            state.accounts.forEach { acc ->
                                val bal = state.accountBalances[acc.id] ?: 0.0
                                DropdownMenuItem(
                                    text = {
                                        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                                            Text(localizeAccountName(acc.name, lang), color = c.textPrimary)
                                            Spacer(Modifier.width(12.dp))
                                            Text(formatMoney(bal, state.currency), color = c.textSecondary, fontSize = 12.sp)
                                        }
                                    },
                                    onClick = {
                                        showAccountDropdown = false
                                        onSelectAccount(acc.id)
                                        scope.launch { drawerState.close() }
                                    }
                                )
                            }
                        }
                    }

                    Spacer(Modifier.height(2.dp))

                    val mainPeriods = listOf(PeriodType.DAY, PeriodType.WEEK, PeriodType.MONTH, PeriodType.YEAR, PeriodType.ALL)
                    mainPeriods.forEach { p ->
                        val active = state.periodType == p
                        DrawerPeriodCard(
                            label = p.label(lang),
                            active = active,
                            onClick = {
                                onSelectPeriod(p, null)
                                scope.launch { drawerState.close() }
                            }
                        )
                    }

                    // Mevcut ay hızlı sıfırlama kartı
                    val curMonthLabel = (if (lang == "en") ENGLISH_MONTHS else TURKISH_MONTHS)[LocalDate.now().monthValue]
                    DrawerPeriodCard(
                        label = curMonthLabel,
                        active = false,
                        onClick = {
                            onSelectPeriod(PeriodType.MONTH, null)
                            scope.launch { drawerState.close() }
                        }
                    )

                    // 📅 Tarih seçin
                    DrawerPeriodCard(
                        label = "📅  ${PeriodType.CUSTOM.label(lang)}",
                        active = state.periodType == PeriodType.CUSTOM,
                        onClick = {
                            scope.launch { drawerState.close() }
                            showRangePicker = true
                        }
                    )
                }
            }
        }
    ) {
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
                        IconButton(onClick = { scope.launch { drawerState.open() } }) {
                            Icon(Icons.Outlined.Menu, contentDescription = "Menü")
                        }
                    },
                    title = {
                        Column {
                            Text("Paralogy", fontWeight = FontWeight.Bold, fontSize = 19.sp)
                            Text(activeAccountName, fontSize = 12.sp, color = c.topBarText.copy(alpha = 0.9f))
                        }
                    },
                    actions = {
                        IconButton(onClick = {
                            showSearchBar = !showSearchBar
                            if (!showSearchBar) onSearchChange("")
                        }) {
                            Icon(Icons.Outlined.Search, contentDescription = "Ara")
                        }
                        IconButton(onClick = onOpenTransfer) {
                            Icon(Icons.Outlined.SwapHoriz, contentDescription = "Transfer")
                        }
                        IconButton(onClick = { onOpenRightHub(0) }) {
                            Icon(Icons.Outlined.MoreVert, contentDescription = "Yönetim ve Ayarlar")
                        }
                    }
                )
            }
        ) { padding ->
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding)
                    .padding(bottom = 14.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                if (showSearchBar) {
                    OutlinedTextField(
                        value = state.searchQuery,
                        onValueChange = onSearchChange,
                        placeholder = { Text(trStr("search_hint", lang), color = c.textSecondary, fontSize = 13.sp) },
                        singleLine = true,
                        trailingIcon = {
                            IconButton(onClick = {
                                onSearchChange("")
                                showSearchBar = false
                            }) {
                                Icon(Icons.Outlined.Close, contentDescription = "Kapat", tint = c.textSecondary)
                            }
                        },
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 14.dp, vertical = 6.dp),
                        shape = RoundedCornerShape(8.dp),
                    )
                }

                // Dönem çubuğu
                val canShift = state.periodType != PeriodType.ALL && state.periodType != PeriodType.CUSTOM
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 12.dp, vertical = 2.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    if (canShift) {
                        IconButton(onClick = { onShiftPeriod(-1) }) {
                            Icon(Icons.Outlined.ChevronLeft, contentDescription = "Önceki", tint = c.textSecondary)
                        }
                    } else {
                        Spacer(Modifier.size(48.dp))
                    }
                    Text(
                        text = periodLabel(
                            state.periodType, state.refDate, lang,
                            state.firstDayWeek, state.firstDayMonth, state.customRange,
                        ),
                        color = c.textSecondary,
                        fontSize = 15.sp,
                        fontWeight = FontWeight.SemiBold,
                        modifier = Modifier.clickable { scope.launch { drawerState.open() } }
                    )
                    if (canShift) {
                        IconButton(onClick = { onShiftPeriod(1) }) {
                            Icon(Icons.Outlined.ChevronRight, contentDescription = "Sonraki", tint = c.textSecondary)
                        }
                    } else {
                        Spacer(Modifier.size(48.dp))
                    }
                }

                // Orta alan: Donut Grafik ↔ Detaylı İşlem Listesi
                val budgetVal = if (state.budgetEnabled) state.budgetAmount else 0.0
                Box(modifier = Modifier.weight(1f).fillMaxWidth()) {
                    if (!state.showingList) {
                        DonutDashboard(
                            allCategories = state.expenseCategories,
                            expenseByCategory = state.summary.expenseByCategory,
                            totalIncome = state.summary.income,
                            totalExpense = state.summary.expense,
                            budgetAmount = budgetVal,
                            currency = state.currency,
                            lang = lang,
                            onCategoryClick = { onAddExpense(it) },
                        )
                    } else {
                        GroupedTransactionList(
                            transactions = state.visibleTransactions,
                            currency = state.currency,
                            lang = lang,
                            onTransactionClick = onEditTransaction,
                        )
                    }
                }

                // Bakiye kapsülü (Pozitifse #3378D0 Mavi, Negatifse Kırmızı)
                val pillColor = if (state.summary.balance < 0) c.expenseRed else c.accentGreen
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 24.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween,
                ) {
                    IconButton(onClick = onToggleList) {
                        Icon(Icons.AutoMirrored.Outlined.FormatListBulleted, contentDescription = "Görünüm", tint = c.textSecondary)
                    }
                    Surface(
                        color = pillColor,
                        shape = RoundedCornerShape(6.dp),
                        modifier = Modifier.clickable { onToggleList() }
                    ) {
                        Text(
                            text = "${trStr("balance", lang)} ${formatMoney(state.summary.balance, state.currency)}",
                            color = Color.White,
                            fontSize = 15.sp,
                            fontWeight = FontWeight.SemiBold,
                            modifier = Modifier.padding(horizontal = 24.dp, vertical = 10.dp),
                        )
                    }
                    IconButton(onClick = onToggleList) {
                        Icon(Icons.AutoMirrored.Outlined.FormatListBulleted, contentDescription = "Görünüm", tint = c.textSecondary)
                    }
                }

                // Alt halka butonları (GİDER / GELİR — Resim 4-9 tarzı)
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 46.dp, vertical = 6.dp),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    RingActionButton(
                        label = trStr("expense_btn", lang),
                        color = c.expenseRed,
                        onClick = { onAddExpense(null) },
                    )
                    RingActionButton(
                        label = trStr("income_btn", lang),
                        color = c.accentGreen,
                        onClick = onAddIncome,
                    )
                }
            }
        }
    }

    if (showRangePicker) {
        val pickerState = rememberDateRangePickerState()
        DatePickerDialog(
            onDismissRequest = { showRangePicker = false },
            confirmButton = {
                TextButton(onClick = {
                    val sMs = pickerState.selectedStartDateMillis
                    val eMs = pickerState.selectedEndDateMillis ?: sMs
                    if (sMs != null && eMs != null) {
                        val sIso = Instant.ofEpochMilli(sMs).atZone(ZoneOffset.UTC).toLocalDate().toString()
                        val eIso = Instant.ofEpochMilli(eMs).atZone(ZoneOffset.UTC).toLocalDate().toString()
                        onSelectPeriod(PeriodType.CUSTOM, sIso to eIso)
                    }
                    showRangePicker = false
                }) { Text(trStr("apply", lang)) }
            },
            dismissButton = {
                TextButton(onClick = { showRangePicker = false }) { Text(trStr("cancel", lang)) }
            }
        ) {
            DateRangePicker(state = pickerState, modifier = Modifier.height(440.dp))
        }
    }
}

@Composable
private fun DrawerPeriodCard(label: String, active: Boolean, onClick: () -> Unit) {
    val c = LocalParalogyColors.current
    Surface(
        color = if (active) c.pillBg else c.bgSurface,
        shape = RoundedCornerShape(4.dp),
        border = BorderStroke(1.dp, c.accentGreen),
        modifier = Modifier
            .fillMaxWidth()
            .height(48.dp)
            .clickable { onClick() },
    ) {
        Box(contentAlignment = Alignment.Center) {
            Text(
                text = label,
                color = c.textPrimary,
                fontSize = 14.sp,
                fontWeight = if (active) FontWeight.Bold else FontWeight.Medium,
            )
        }
    }
}

@Composable
private fun RingActionButton(label: String, color: Color, onClick: () -> Unit) {
    Box(
        modifier = Modifier
            .size(82.dp)
            .clip(CircleShape)
            .border(BorderStroke(5.dp, color), CircleShape)
            .clickable { onClick() },
        contentAlignment = Alignment.Center,
    ) {
        Text(label, color = color, fontSize = 13.sp, fontWeight = FontWeight.Bold)
    }
}

@Composable
private fun DonutDashboard(
    allCategories: List<Category>,
    expenseByCategory: Map<Long, Double>,
    totalIncome: Double,
    totalExpense: Double,
    budgetAmount: Double,
    currency: String,
    lang: String,
    onCategoryClick: (Long) -> Unit,
) {
    val c = LocalParalogyColors.current
    val density = LocalDensity.current
    val slotCategories = remember(allCategories) { allCategories.take(SLOT_POSITIONS.size) }

    BoxWithConstraints(modifier = Modifier.fillMaxSize().padding(horizontal = 6.dp)) {
        val wPx = with(density) { maxWidth.toPx() }
        val hPx = with(density) { maxHeight.toPx() }

        Canvas(modifier = Modifier.fillMaxSize()) {
            val cx = size.width / 2f
            val cy = size.height / 2f
            val outerR = minOf(size.width, size.height) * 0.265f
            val ringW = maxOf(24.dp.toPx(), outerR * 0.34f)
            val arcR = outerR - ringW / 2f
            val topLeft = Offset(cx - arcR, cy - arcR)
            val arcSize = Size(arcR * 2f, arcR * 2f)

            val slices = mutableListOf<Triple<Int?, Color, Float>>()
            if (totalExpense > 0) {
                var covered = 0.0
                allCategories.forEachIndexed { idx, cat ->
                    val v = expenseByCategory[cat.id] ?: 0.0
                    if (v > 0) {
                        covered += v
                        val slot = if (idx < SLOT_POSITIONS.size) idx else null
                        slices.add(Triple(slot, parseHexColor(cat.colorHex), (v / totalExpense).toFloat()))
                    }
                }
                val rest = totalExpense - covered
                if (rest > 0.005) {
                    slices.add(Triple(null, c.textSecondary, (rest / totalExpense).toFloat()))
                }
            }

            if (slices.isEmpty()) {
                drawArc(
                    color = c.emptyRing,
                    startAngle = 0f,
                    sweepAngle = 360f,
                    useCenter = false,
                    topLeft = topLeft,
                    size = arcSize,
                    style = Stroke(width = ringW, cap = StrokeCap.Butt),
                )
            } else {
                var startAngle = START_ANGLE_DEG
                val linkR = outerR + if (budgetAmount > 0) 10.dp.toPx() else 3f
                for ((slotIdx, sliceColor, ratio) in slices) {
                    val sweep = ratio * 360f
                    if (slotIdx != null) {
                        val midRad = Math.toRadians((startAngle + sweep / 2f).toDouble())
                        val (nx, ny) = SLOT_POSITIONS[slotIdx]
                        val slotPt = Offset(nx * size.width, ny * size.height)
                        val edgePt = Offset(
                            cx + (cos(midRad) * linkR).toFloat(),
                            cy + (sin(midRad) * linkR).toFloat(),
                        )
                        val dx = slotPt.x - edgePt.x
                        val dy = slotPt.y - edgePt.y
                        val dist = hypot(dx, dy)
                        val stopDist = 26.dp.toPx()
                        if (dist > stopDist) {
                            val endPt = Offset(slotPt.x - dx / dist * stopDist, slotPt.y - dy / dist * stopDist)
                            drawLine(
                                color = sliceColor.copy(alpha = 0.6f),
                                start = edgePt,
                                end = endPt,
                                strokeWidth = 1.2.dp.toPx(),
                            )
                        }
                    }

                    drawArc(
                        color = sliceColor,
                        startAngle = startAngle,
                        sweepAngle = sweep,
                        useCenter = false,
                        topLeft = topLeft,
                        size = arcSize,
                        style = Stroke(width = ringW, cap = StrokeCap.Butt),
                    )
                    startAngle += sweep
                }
            }

            // Bütçe modu aktifse dış halka
            if (budgetAmount > 0) {
                val bR = outerR + 5.dp.toPx()
                val bTopLeft = Offset(cx - bR, cy - bR)
                val bSize = Size(bR * 2f, bR * 2f)
                drawArc(
                    color = c.emptyRing,
                    startAngle = 0f,
                    sweepAngle = 360f,
                    useCenter = false,
                    topLeft = bTopLeft,
                    size = bSize,
                    style = Stroke(width = 4.dp.toPx()),
                )
                val ratio = (totalExpense / budgetAmount).coerceIn(0.0, 1.0).toFloat()
                val over = totalExpense > budgetAmount
                drawArc(
                    color = if (over) c.expenseRed else c.accentGreen,
                    startAngle = -90f,
                    sweepAngle = ratio * 360f,
                    useCenter = false,
                    topLeft = bTopLeft,
                    size = bSize,
                    style = Stroke(width = 4.5.dp.toPx(), cap = StrokeCap.Round),
                )
            }
        }

        Column(
            modifier = Modifier.align(Alignment.Center),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Text(
                text = formatMoney(totalIncome, currency),
                color = c.incomeGreen,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold,
            )
            Spacer(Modifier.height(2.dp))
            Text(
                text = formatMoney(totalExpense, currency),
                color = c.expenseRed,
                fontSize = 15.sp,
                fontWeight = FontWeight.SemiBold,
            )
            if (budgetAmount > 0) {
                val rem = budgetAmount - totalExpense
                Spacer(Modifier.height(2.dp))
                Text(
                    text = "${trStr("budget", lang)}: ${formatMoney(rem, currency)}",
                    color = if (rem < 0) c.expenseRed else c.textSecondary,
                    fontSize = 11.sp,
                    fontWeight = FontWeight.Medium,
                )
            }
        }

        slotCategories.forEachIndexed { idx, cat ->
            val (nx, ny) = SLOT_POSITIONS[idx]
            val slotW = 70.dp
            val slotH = 52.dp
            val rawX = with(density) { (nx * wPx).toDp() } - slotW / 2
            val xDp = rawX.coerceIn(0.dp, (maxWidth - slotW).coerceAtLeast(0.dp))
            val yDp = with(density) { (ny * hPx).toDp() } - slotH / 2
            val catColor = parseHexColor(cat.colorHex)
            val spent = expenseByCategory[cat.id] ?: 0.0
            val pctText = if (totalExpense > 0 && spent > 0) "${((spent / totalExpense) * 100).roundToInt()}%" else null

            Column(
                modifier = Modifier
                    .offset(x = xDp, y = yDp)
                    .size(slotW, slotH)
                    .clip(RoundedCornerShape(10.dp))
                    .clickable { onCategoryClick(cat.id) },
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center,
            ) {
                val dispName = localizeCategoryName(cat.name, lang)
                Icon(
                    imageVector = categoryIconVector(cat.icon),
                    contentDescription = dispName,
                    tint = catColor,
                    modifier = Modifier.size(28.dp),
                )
                Text(
                    text = pctText ?: dispName,
                    color = if (pctText != null) c.textPrimary else c.textSecondary,
                    fontSize = if (pctText != null) 11.sp else 10.sp,
                    fontWeight = if (pctText != null) FontWeight.SemiBold else FontWeight.Normal,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
    }
}

private data class TxGroup(
    val key: String,
    val type: String,
    val name: String,
    val icon: String,
    val colorHex: String,
    val total: Double,
    val items: List<TransactionItem>,
)

@Composable
private fun GroupedTransactionList(
    transactions: List<TransactionItem>,
    currency: String,
    lang: String,
    onTransactionClick: (TransactionItem) -> Unit,
) {
    val c = LocalParalogyColors.current
    var expandedKeys by remember { mutableStateOf(setOf<String>()) }

    if (transactions.isEmpty()) {
        Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
            Text(
                trStr("no_records_period", lang),
                color = c.textSecondary,
                fontSize = 14.sp,
                modifier = Modifier.padding(24.dp),
            )
        }
        return
    }

    val groups = remember(transactions, lang) {
        val priority = mapOf("income" to 0, "expense" to 1, "transfer" to 2)
        val map = LinkedHashMap<String, MutableList<TransactionItem>>()
        transactions.forEach { tx ->
            val key = if (tx.type == "transfer") "transfer" else "${tx.type}_${tx.categoryId}"
            map.getOrPut(key) { mutableListOf() }.add(tx)
        }
        map.entries.map { (k, list) ->
            val first = list.first()
            TxGroup(
                key = k,
                type = first.type,
                name = if (first.type == "transfer") trStr("transfer", lang) else localizeCategoryName(first.categoryName, lang),
                icon = if (first.type == "transfer") "card" else (first.categoryIcon ?: "savings"),
                colorHex = if (first.type == "transfer") "#5B6F8A" else (first.categoryColor ?: "#3378D0"),
                total = list.sumOf { it.amount },
                items = list.sortedWith(compareByDescending<TransactionItem> { it.date }.thenByDescending { it.id }),
            )
        }.sortedWith(compareBy<TxGroup> { priority[it.type] ?: 3 }.thenByDescending { it.total })
    }

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 14.dp, vertical = 6.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        items(groups, key = { it.key }) { grp ->
            val isExpanded = grp.key in expandedKeys
            val amtColor = when (grp.type) {
                "income" -> c.incomeGreen
                "transfer" -> c.transferBlue
                else -> c.expenseRed
            }

            Surface(
                color = c.bgSurface,
                shape = RoundedCornerShape(10.dp),
                border = BorderStroke(1.dp, c.divider),
            ) {
                Column {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clickable {
                                expandedKeys = if (isExpanded) expandedKeys - grp.key else expandedKeys + grp.key
                            }
                            .padding(horizontal = 12.dp, vertical = 12.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Icon(
                            imageVector = if (isExpanded) Icons.Outlined.ExpandLess else Icons.Outlined.ExpandMore,
                            contentDescription = null,
                            tint = c.textSecondary,
                            modifier = Modifier.size(18.dp),
                        )
                        Spacer(Modifier.width(8.dp))
                        Icon(
                            imageVector = categoryIconVector(grp.icon),
                            contentDescription = null,
                            tint = parseHexColor(grp.colorHex),
                            modifier = Modifier.size(24.dp),
                        )
                        Spacer(Modifier.width(10.dp))
                        Text(grp.name, color = parseHexColor(grp.colorHex), fontWeight = FontWeight.SemiBold, fontSize = 15.sp)
                        Spacer(Modifier.width(8.dp))
                        Box(
                            modifier = Modifier
                                .size(22.dp)
                                .clip(CircleShape)
                                .background(c.accentGreen),
                            contentAlignment = Alignment.Center,
                        ) {
                            Text("${grp.items.size}", color = Color.White, fontSize = 11.sp, fontWeight = FontWeight.Bold)
                        }
                        Spacer(Modifier.weight(1f))
                        Text(
                            formatMoney(grp.total, currency),
                            color = amtColor,
                            fontWeight = FontWeight.SemiBold,
                            fontSize = 15.sp,
                        )
                    }

                    if (isExpanded) {
                        grp.items.forEach { tx ->
                            HorizontalDivider(color = c.divider)
                            Row(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .clickable { onTransactionClick(tx) }
                                    .padding(start = 36.dp, end = 14.dp, top = 10.dp, bottom = 10.dp),
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                Box(
                                    modifier = Modifier
                                        .size(8.dp)
                                        .clip(CircleShape)
                                        .background(amtColor)
                                )
                                Spacer(Modifier.width(10.dp))
                                Column(modifier = Modifier.weight(1f)) {
                                    Text(
                                        formatMoney(tx.amount, currency),
                                        color = c.textPrimary,
                                        fontWeight = FontWeight.Medium,
                                        fontSize = 14.sp,
                                    )
                                    val sub = buildString {
                                        if (tx.type == "transfer") {
                                            append("${localizeAccountName(tx.accountName, lang)} → ${localizeAccountName(tx.toAccountName, lang)}")
                                        } else {
                                            append(localizeAccountName(tx.accountName, lang))
                                        }
                                        if (tx.note.isNotBlank()) append(" · ${tx.note}")
                                    }
                                    if (sub.isNotBlank()) {
                                        Text(sub, color = c.textSecondary, fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                                    }
                                }
                                Text(shortLocalizedDate(tx.date, lang), color = c.textSecondary, fontSize = 12.sp)
                            }
                        }
                    }
                }
            }
        }
    }
}
