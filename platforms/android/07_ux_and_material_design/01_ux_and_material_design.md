# 🎨 Android UX (User Experience) & Material Design 3
> **Targeted for Mid – Senior Android Developer / Product Engineer Roles**
> **Note:** Covers Material 3 (Dynamic Color, tonal palettes, typography), Accessibility (a11y), Predictive Back, Edge-to-Edge, and Adaptive Large Screen / Foldable layouts.

![UX](https://img.shields.io/badge/Topic-UX_Design-FF61F6?style=for-the-badge&logo=materialdesign&logoColor=white)
![Accessibility](https://img.shields.io/badge/Focus-Accessibility-blue?style=for-the-badge)
![Material](https://img.shields.io/badge/Design-Material_3-7F52FF?style=for-the-badge)

---

## 📖 Table of Contents
- [1. Material Design 2 vs Material Design 3 (Material You)](#1-material-design-2-vs-material-design-3-material-you)
- [2. Accessibility (a11y) in Views & Compose](#2-accessibility-a11y-in-views--compose)
- [3. Navigation UX, Predictive Back & Edge-to-Edge](#3-navigation-ux-predictive-back--edge-to-edge)
- [4. Dark Mode & System Theming](#4-dark-mode--system-theming)
- [5. Large Screens, Foldables & Micro-Interactions](#5-large-screens-foldables--micro-interactions)

---

## 1. Material Design 2 vs Material Design 3 (Material You)

| Aspect | Material 2 (Legacy) | Material 3 (Modern) |
| :--- | :--- | :--- |
| **Color System** | `primary`, `secondary`, `background`, `surface` | Tonal palettes (`primary`, `primaryContainer`, `surfaceContainerLowest..Highest`, `outlineVariant`) |
| **Personalization** | Static brand palette | **Dynamic Color** (`dynamicLightColorScheme` / `dynamicDarkColorScheme` on Android 12+ / API 31+) |
| **Elevation** | Drop shadows only | Tonal surface color elevation + subtle shadows |
| **Typography & Shapes** | `h1..body1..caption` | `displayLarge`, `headlineMedium`, `titleMedium`, `bodyLarge`, `labelSmall`; rounded pill shapes |

---

## 2. Accessibility (a11y) in Views & Compose

Designing for accessibility ensures users relying on **TalkBack**, Switch Access, Voice Access, and large fonts can navigate every flow reliably (and improves overall product quality and Play Store compliance).

### Key Accessibility Requirements
1. **Touch Target Size:** Minimum **`48dp x 48dp`** for all interactive controls (Compose Material components expand touch targets automatically via `minimumInteractiveComponentSize`).
2. **Color Contrast (WCAG AA):** At least **4.5:1** for normal text and **3:1** for large text (`18sp+` regular or `14sp+` bold) and non-text UI components/icons.
3. **Font Scaling:** Always use **`sp`** for text (Android 14+ applies **non-linear font scaling** up to 200% so headlines don't break layouts).
4. **Meaningful Labels & Semantics:**
   - **Views:** Set `android:contentDescription` on meaningful `ImageView`/`ImageButton`s (`@null` + `importantForAccessibility="no"` for decorative graphics), and use `accessibilityTraversalBefore`/`After` to fix reading order.
   - **Compose:**
```kotlin
Card {
    Box(
        modifier = Modifier
            .clip(CardDefaults.shape)
            .clickable(onClickLabel = "Open order details", onClick = onOpen) // Automatically merges descendants
    ) {
        Column {
            Text("Order #42", modifier = Modifier.semantics { heading() })
            Text("Delivered today")
        }
    }
}
```
5. **Testing:** Verify screens with **TalkBack** enabled, **Accessibility Scanner**, and Compose semantics tests (`onNodeWithContentDescription`).

---

## 3. Navigation UX, Predictive Back & Edge-to-Edge

- **Responsive Navigation:** Use `NavigationBar` (3–5 top-level destinations on compact phones), `NavigationRail` on medium/expanded screens (tablets/foldables), and `NavigationDrawer` when there are >5 top-level sections (`NavigationSuiteScaffold` automates switching).
- **Predictive Back (Android 13+/14+ opt-in; default on Android 16 / API 36+):** Opt in with `android:enableOnBackInvokedCallback="true"` on API 33–35 (enabled by default when targeting API 36+, with opt-out via `false`) and use Compose `PredictiveBackHandler` or `OnBackPressedDispatcher` (`OnBackPressedCallback`). Enabling it bypasses legacy `Activity.onBackPressed()` and `KeyEvent.KEYCODE_BACK` overrides.
- **Edge-to-Edge (Default on Android 15 / API 35+; opt-out removed on Android 16 / API 36+):** Call `enableEdgeToEdge()` in `ComponentActivity.onCreate()` and apply `WindowInsets` (`Scaffold` `innerPadding`, `imePadding()`, `safeDrawingPadding()`) so content never draws underneath system navigation or status bars unintentionally (the temporary API 35 `windowOptOutEdgeToEdgeEnforcement` flag is disabled when targeting and running on API 36+).

---

## 4. Dark Mode & System Theming

- **Use `Theme.Material3.DayNight`** (Views) and **`isSystemInDarkTheme()`** (Compose) with `values-night` resources or M3 `darkColorScheme` tokens—avoid relying on legacy `android:forceDarkAllowed="true"` (Android 13+ uses `isLightTheme` / algorithmic darkening only as a fallback when no dark theme exists).
- **Avoid pure `#000000` backgrounds** for layered Material surfaces unless designing an explicit AMOLED high-contrast mode: dark gray tonal surfaces (`#141218` / `surfaceContainer`) preserve depth hierarchy and reduce eye strain/haloing on OLED displays.

---

## 5. Large Screens, Foldables & Micro-Interactions

### Large Screens & Foldables
- **`WindowSizeClass` (`Compact`, `Medium`, `Expanded`):** Adapt layout structure dynamically (e.g., single-column list on `Compact`, two-pane **`ListDetailPaneScaffold`** on `Expanded`), never locking orientation or assuming phone aspect ratios.
- **Jetpack `WindowManager` (`WindowInfoTracker`):** Observe `FoldingFeature` (`State.HALF_OPENED`, `Orientation.HORIZONTAL` / `VERTICAL`) to adjust camera/video controls cleanly around physical hinges (tabletop & book postures).

### Micro-Interactions & Feedback
- **Ripples & Haptics:** Standard Material ripples + `HapticFeedbackConstants` (`view.performHapticFeedback(...)` or `LocalHapticFeedback.current.performHapticFeedback(HapticFeedbackType.LongPress)`).
- **Loading & Feedback:** Use **Snackbar** for transient feedback with optional actions (`Undo` / `Retry`), and deterministic skeleton shimmer placeholders instead of blocking full-screen spinners where layout structure is known.
