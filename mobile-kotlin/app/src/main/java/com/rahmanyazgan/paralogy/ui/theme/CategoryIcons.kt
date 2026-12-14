package com.rahmanyazgan.paralogy.ui.theme

import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.*
import androidx.compose.ui.graphics.vector.ImageVector

val ALL_ICON_KEYS = listOf(
    "sports", "home", "entertainment", "restaurant",
    "clothes", "toiletry", "transport", "car",
    "gift", "phone", "health", "pets",
    "food", "taxi", "bills", "salary",
    "deposits", "savings", "cash", "card",
)

fun categoryIconVector(key: String): ImageVector = when (key) {
    "sports" -> Icons.Outlined.SportsSoccer
    "home" -> Icons.Outlined.Home
    "entertainment" -> Icons.Outlined.LocalBar
    "restaurant" -> Icons.Outlined.Restaurant
    "clothes" -> Icons.Outlined.Checkroom
    "toiletry" -> Icons.Outlined.CleanHands
    "transport" -> Icons.Outlined.DirectionsTransit
    "car" -> Icons.Outlined.DirectionsCar
    "gift" -> Icons.Outlined.CardGiftcard
    "phone" -> Icons.Outlined.Phone
    "health" -> Icons.Outlined.Thermostat
    "pets" -> Icons.Outlined.Pets
    "food" -> Icons.Outlined.ShoppingBasket
    "taxi" -> Icons.Outlined.LocalTaxi
    "bills" -> Icons.Outlined.Sell
    "salary" -> Icons.Outlined.Paid
    "deposits", "bonus" -> Icons.Outlined.MonetizationOn
    "savings" -> Icons.Outlined.Savings
    "cash" -> Icons.Outlined.AccountBalanceWallet
    "card" -> Icons.Outlined.CreditCard
    else -> Icons.Outlined.Category
}
