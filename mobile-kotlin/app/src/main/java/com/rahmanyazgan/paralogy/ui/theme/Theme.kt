package com.rahmanyazgan.paralogy.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color

data class ParalogyPalette(
    val bgCanvas: Color,
    val bgSurface: Color,
    val topBar: Color,
    val topBarText: Color,
    val accentGreen: Color, // Ana marka mavisi (#3378D0)
    val panelBg: Color,
    val panelHeader: Color,
    val incomeGreen: Color,
    val expenseRed: Color,
    val transferBlue: Color,
    val textPrimary: Color,
    val textSecondary: Color,
    val divider: Color,
    val pillBg: Color,
    val emptyRing: Color,
    val isDark: Boolean,
)

val LightPalette = ParalogyPalette(
    bgCanvas = Color(0xFFF4F7FC),
    bgSurface = Color(0xFFFFFFFF),
    topBar = Color(0xFF3378D0),
    topBarText = Color(0xFFFFFFFF),
    accentGreen = Color(0xFF3378D0),
    panelBg = Color(0xFF3378D0),
    panelHeader = Color(0xFF4D8CDB),
    incomeGreen = Color(0xFF3378D0),
    expenseRed = Color(0xFFE05A5A),
    transferBlue = Color(0xFF5B6F8A),
    textPrimary = Color(0xFF222B38),
    textSecondary = Color(0xFF66758A),
    divider = Color(0xFFD6E1F0),
    pillBg = Color(0xFFE6EFFB),
    emptyRing = Color(0xFFD6E1F0),
    isDark = false,
)

val DarkPalette = ParalogyPalette(
    bgCanvas = Color(0xFF21252B),
    bgSurface = Color(0xFF2A2F38),
    topBar = Color(0xFF2C3544),
    topBarText = Color(0xFFECF1F8),
    accentGreen = Color(0xFF4589E0),
    panelBg = Color(0xFF2B3647),
    panelHeader = Color(0xFF354358),
    incomeGreen = Color(0xFF589BF2),
    expenseRed = Color(0xFFEE7272),
    transferBlue = Color(0xFF8AA2C0),
    textPrimary = Color(0xFFECF1F8),
    textSecondary = Color(0xFF9BA7B8),
    divider = Color(0xFF3B4352),
    pillBg = Color(0xFF313B4B),
    emptyRing = Color(0xFF3B4352),
    isDark = true,
)

val PALETTE_HEX_COLORS = listOf(
    "#3378D0", "#5C9CE6", "#4BA89C", "#6BB384",
    "#E89D54", "#E5A91A", "#D4AC2B", "#EE7B7B",
    "#E05252", "#F080A8", "#E57A9E", "#9E72B8",
    "#6D7AA8", "#7A8599", "#9B86A8", "#B39DA4",
)

val LocalParalogyColors = staticCompositionLocalOf { LightPalette }

fun parseHexColor(hex: String, fallback: Color = Color(0xFF3378D0)): Color = try {
    Color(android.graphics.Color.parseColor(hex))
} catch (_: Exception) {
    fallback
}

@Composable
fun ParalogyTheme(isDark: Boolean, content: @Composable () -> Unit) {
    val palette = if (isDark) DarkPalette else LightPalette
    val scheme = if (isDark) {
        darkColorScheme(
            primary = palette.accentGreen,
            background = palette.bgCanvas,
            surface = palette.bgSurface,
            onPrimary = Color.White,
            onBackground = palette.textPrimary,
            onSurface = palette.textPrimary,
        )
    } else {
        lightColorScheme(
            primary = palette.accentGreen,
            background = palette.bgCanvas,
            surface = palette.bgSurface,
            onPrimary = Color.White,
            onBackground = palette.textPrimary,
            onSurface = palette.textPrimary,
        )
    }
    CompositionLocalProvider(LocalParalogyColors provides palette) {
        MaterialTheme(colorScheme = scheme, content = content)
    }
}
