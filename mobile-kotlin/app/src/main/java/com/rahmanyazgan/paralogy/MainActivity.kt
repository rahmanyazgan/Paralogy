package com.rahmanyazgan.paralogy

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.*
import androidx.compose.ui.text.font.FontWeight
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.rahmanyazgan.paralogy.data.ParalogyViewModel
import com.rahmanyazgan.paralogy.data.TransactionItem
import com.rahmanyazgan.paralogy.data.trStr
import com.rahmanyazgan.paralogy.ui.screens.*
import com.rahmanyazgan.paralogy.ui.theme.LocalParalogyColors
import com.rahmanyazgan.paralogy.ui.theme.ParalogyTheme

private sealed interface Screen {
    data object Home : Screen
    data class Entry(
        val type: String,
        val preselectedCategoryId: Long? = null,
        val editTx: TransactionItem? = null,
    ) : Screen
    data object Transfer : Screen
    data class RightHub(val initialTab: Int = 0) : Screen
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            val vm: ParalogyViewModel = viewModel()
            val state by vm.state.collectAsStateWithLifecycle()
            var screen by remember { mutableStateOf<Screen>(Screen.Home) }
            var settingsMsg by remember { mutableStateOf<String?>(null) }
            var pendingTransferDelete by remember { mutableStateOf<TransactionItem?>(null) }
            var pendingImportJson by remember { mutableStateOf<String?>(null) }

            BackHandler(enabled = screen != Screen.Home) {
                screen = Screen.Home
            }

            val lang = state.language

            val csvExportLauncher = rememberLauncherForActivityResult(
                ActivityResultContracts.CreateDocument("text/csv")
            ) { uri ->
                if (uri != null) {
                    contentResolver.openOutputStream(uri)?.use { it.write(vm.exportCsv().toByteArray(Charsets.UTF_8)) }
                    settingsMsg = trStr("csv_saved", state.language)
                }
            }

            val jsonExportLauncher = rememberLauncherForActivityResult(
                ActivityResultContracts.CreateDocument("application/json")
            ) { uri ->
                if (uri != null) {
                    contentResolver.openOutputStream(uri)?.use { it.write(vm.exportJson().toByteArray(Charsets.UTF_8)) }
                    settingsMsg = trStr("json_saved", state.language)
                }
            }

            val jsonImportLauncher = rememberLauncherForActivityResult(
                ActivityResultContracts.OpenDocument()
            ) { uri ->
                if (uri != null) {
                    try {
                        val raw = contentResolver.openInputStream(uri)?.bufferedReader()?.use { it.readText() } ?: return@rememberLauncherForActivityResult
                        pendingImportJson = raw
                    } catch (e: Exception) {
                        settingsMsg = if (state.language == "en") "Could not read backup: ${e.message}" else "Yedek okunamadı: ${e.message}"
                    }
                }
            }

            ParalogyTheme(isDark = state.theme == "dark") {
                if (!state.unlocked) {
                    PinLockScreen(lang = lang, onUnlock = vm::unlockWithPin)
                    return@ParalogyTheme
                }

                when (val s = screen) {
                    Screen.Home -> HomeScreen(
                        state = state,
                        onToggleList = vm::toggleList,
                        onSearchChange = vm::setSearchQuery,
                        onSelectAccount = vm::selectAccount,
                        onSelectPeriod = vm::setPeriodType,
                        onShiftPeriod = vm::shiftPeriod,
                        onAddExpense = { catId -> screen = Screen.Entry("expense", preselectedCategoryId = catId) },
                        onAddIncome = { screen = Screen.Entry("income") },
                        onEditTransaction = { tx ->
                            if (tx.type == "transfer") {
                                pendingTransferDelete = tx
                            } else {
                                screen = Screen.Entry(tx.type, editTx = tx)
                            }
                        },
                        onOpenTransfer = { screen = Screen.Transfer },
                        onOpenRightHub = { tab -> settingsMsg = null; screen = Screen.RightHub(tab) },
                    )

                    is Screen.Entry -> EntryScreen(
                        initialType = s.type,
                        accounts = state.accounts,
                        expenseCategories = state.expenseCategories,
                        incomeCategories = state.incomeCategories,
                        currency = state.currency,
                        language = state.language,
                        preselectedCategoryId = s.preselectedCategoryId,
                        defaultAccountId = state.selectedAccountId,
                        editTx = s.editTx,
                        onBack = { screen = Screen.Home },
                        onCreateCategory = { name, type, icon, colorHex ->
                            vm.saveCategory(null, name, type, icon, colorHex)
                        },
                        onSave = { editId, type, amount, accId, date, catId, note, recFreq ->
                            vm.saveTransaction(editId, type, amount, accId, date, catId, note = note, recurringFreq = recFreq)
                            screen = Screen.Home
                        },
                        onDelete = { id ->
                            vm.deleteTransaction(id)
                            screen = Screen.Home
                        },
                    )

                    Screen.Transfer -> TransferScreen(
                        accounts = state.accounts,
                        lang = lang,
                        onBack = { screen = Screen.Home },
                        onSave = { fromId, toId, amount, date, note ->
                            vm.saveTransaction(null, "transfer", amount, fromId, date, null, toAccountId = toId, note = note)
                            screen = Screen.Home
                        }
                    )

                    is Screen.RightHub -> RightHubScreen(
                        state = state,
                        initialTab = s.initialTab,
                        statusMessage = settingsMsg,
                        onBack = { screen = Screen.Home },
                        onSaveCategory = vm::saveCategory,
                        onDeleteCategory = vm::deleteCategory,
                        onSaveAccount = vm::saveAccount,
                        onDeleteAccount = vm::deleteAccount,
                        onSelectCurrency = vm::setCurrency,
                        onToggleTheme = vm::toggleTheme,
                        onSelectLanguage = vm::setLanguage,
                        onSetBudget = vm::setBudget,
                        onSetCarryOver = vm::setCarryOver,
                        onSetRecurringEnabled = vm::setRecurringEnabled,
                        onDeleteRecurringRule = vm::deleteRecurringRule,
                        onSetFirstDayWeek = vm::setFirstDayWeek,
                        onSetFirstDayMonth = vm::setFirstDayMonth,
                        onSetPinCode = vm::setPinCode,
                        onExportCsv = { csvExportLauncher.launch("paralogy_islemler.csv") },
                        onExportJson = { jsonExportLauncher.launch("paralogy_yedek.json") },
                        onImportJson = { jsonImportLauncher.launch(arrayOf("application/json", "*/*")) },
                        onClearData = {
                            vm.clearAllData()
                            settingsMsg = trStr("data_cleared", lang)
                        },
                    )
                }

                val c = LocalParalogyColors.current
                pendingTransferDelete?.let { tx ->
                    AlertDialog(
                        onDismissRequest = { pendingTransferDelete = null },
                        containerColor = c.bgSurface,
                        title = { Text(trStr("delete_transfer_title", lang), color = c.textPrimary) },
                        text = { Text(trStr("delete_transfer_msg", lang), color = c.textSecondary) },
                        confirmButton = {
                            TextButton(onClick = {
                                vm.deleteTransaction(tx.id)
                                pendingTransferDelete = null
                            }) { Text(trStr("delete", lang), color = c.expenseRed, fontWeight = FontWeight.Bold) }
                        },
                        dismissButton = {
                            TextButton(onClick = { pendingTransferDelete = null }) { Text(trStr("cancel", lang), color = c.textSecondary) }
                        }
                    )
                }

                pendingImportJson?.let { raw ->
                    AlertDialog(
                        onDismissRequest = { pendingImportJson = null },
                        containerColor = c.bgSurface,
                        title = { Text(trStr("restore_confirm_title", lang), color = c.textPrimary) },
                        text = { Text(trStr("restore_confirm_msg", lang), color = c.textSecondary) },
                        confirmButton = {
                            TextButton(onClick = {
                                try {
                                    val count = vm.importJson(raw)
                                    settingsMsg = if (lang == "en") "Restored $count records from backup." else "$count işlem yedekten geri yüklendi."
                                } catch (e: Exception) {
                                    settingsMsg = if (lang == "en") "Could not read backup: ${e.message}" else "Yedek okunamadı: ${e.message}"
                                }
                                pendingImportJson = null
                            }) { Text(trStr("continue_btn", lang), color = c.accentGreen, fontWeight = FontWeight.Bold) }
                        },
                        dismissButton = {
                            TextButton(onClick = { pendingImportJson = null }) { Text(trStr("cancel", lang), color = c.textSecondary) }
                        }
                    )
                }
            }
        }
    }
}
