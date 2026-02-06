package com.antigravity.murmur.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val MurmurPrimary = Color(0xFFFF4D00)
val MurmurBackgroundDark = Color(0xFF1A1A18)
val ParchmentDark = Color(0xFF23150F)
val InkShadow = Color(0xFF0D0D0C)

private val DarkColorScheme = darkColorScheme(
    primary = MurmurPrimary,
    background = MurmurBackgroundDark,
    surface = ParchmentDark,
)

private val LightColorScheme = lightColorScheme(
    primary = MurmurPrimary,
    background = Color(0xFFF8F6F5),
    surface = Color.White,
)

@Composable
fun MurmurTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography,
        content = content
    )
}
