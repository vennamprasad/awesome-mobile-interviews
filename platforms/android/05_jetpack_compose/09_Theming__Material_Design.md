## **Theming & Material Design 3**

### 24. How to implement Material 3 Theming (Dynamic Color, Typography, Shapes & Edge-to-Edge)?

**Answer:**
Material 3 (`androidx.compose.material3`) uses `MaterialTheme` to supply semantic **`ColorScheme`**, **`Typography`**, and **`Shapes`** tokens, plus **Dynamic Color** (extracting tonal palettes from the user's wallpaper on Android 12+ / API 31+).

```kotlin
private val LightColorScheme = lightColorScheme(
    primary = Color(0xFF6750A4),
    onPrimary = Color.White,
    surface = Color(0xFFFEF7FF),
    onSurface = Color(0xFF1D1B20)
)

private val DarkColorScheme = darkColorScheme(
    primary = Color(0xFFD0BCFF),
    onPrimary = Color(0xFF381E72),
    surface = Color(0xFF141218),
    onSurface = Color(0xFFE6E0E9)
)

private val AppShapes = Shapes(
    small = RoundedCornerShape(8.dp),
    medium = RoundedCornerShape(12.dp),
    large = RoundedCornerShape(24.dp)
)

@Composable
fun MyAppTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    dynamicColor: Boolean = true,
    content: @Composable () -> Unit
) {
    val colorScheme = when {
        dynamicColor && Build.VERSION.SDK_INT >= Build.VERSION_CODES.S -> {
            val context = LocalContext.current
            if (darkTheme) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
        }
        darkTheme -> DarkColorScheme
        else -> LightColorScheme
    }

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography,
        shapes = AppShapes,
        content = content
    )
}
```

### **Edge-to-Edge & System Bars**
In `ComponentActivity.onCreate()`, call **`enableEdgeToEdge()`** (from `androidx.activity`, pulled in transitively by `activity-compose`; edge-to-edge is enforced automatically when targeting Android 15 / API 35+) before `setContent { ... }`, and consume insets via `Scaffold`'s `innerPadding` or `Modifier.safeDrawingPadding()` / `WindowInsets` (replacing deprecated `accompanist-systemuicontroller`).

---

### 25. What is `CompositionLocal` and when to use it?

**Answer:**
`CompositionLocal` passes tree-scoped ambient data (themes, `LocalContext`, `LocalDensity`, `LocalHapticFeedback`) down the composition hierarchy without threading parameters through every intermediate composable.

- **`compositionLocalOf`:** Tracks reads; changing the provided value recomposes **only** composables that read `.current`.
- **`staticCompositionLocalOf`:** Does not track granular reads; changing the value recomposes the **entire** `content` lambda under `CompositionLocalProvider`. Use only for values that rarely or never change (e.g., DI registries or static theme tokens).

```kotlin
val LocalSpacing = staticCompositionLocalOf { AppSpacing() }

@Composable
fun App() {
    CompositionLocalProvider(LocalSpacing provides AppSpacing(medium = 16.dp)) {
        MainScreen()
    }
}

@Composable
fun ProfileCard() {
    val spacing = LocalSpacing.current
    Box(modifier = Modifier.padding(spacing.medium)) { /* ... */ }
}
```

**Built-in `CompositionLocal`s & Caveats:**
- `LocalContext`, `LocalDensity`, `androidx.lifecycle.compose.LocalLifecycleOwner` (replacing deprecated `androidx.compose.ui.platform.LocalLifecycleOwner`), `LocalInspectionMode` (true inside Android Studio Previews).
- **Responsive sizing note:** Prefer **`currentWindowAdaptiveInfo().windowSizeClass`** (`androidx.compose.material3.adaptive`) over `LocalConfiguration.current` for adaptive breakpoints across foldables and multi-window mode.
- **Avoid abusing `CompositionLocal` as a service locator** for business repositories or mutable state—it hides dependencies and harms testability.
