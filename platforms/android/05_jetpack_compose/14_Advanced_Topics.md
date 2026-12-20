## **Compiler, Gestures, M3 Pull-to-Refresh & Compose Multiplatform**

### 37. How is the Compose Compiler configured in modern Kotlin 2.0+ projects?

**Answer:**
The Compose Compiler is a Kotlin compiler plugin that transforms `@Composable` functions (injecting `$composer` and `$changed` parameters for positional memoization, restart groups, and skipping).

- **Modern Kotlin 2.0+ Setup:** The Compose Compiler now ships in lockstep with Kotlin via the official **`org.jetbrains.kotlin.plugin.compose`** Gradle plugin—you no longer need to manually match `kotlinCompilerExtensionVersion`!

```kotlin
// Android module build.gradle.kts excerpt. Define kotlin-compose in the catalog
// for org.jetbrains.kotlin.plugin.compose using the same version as Kotlin.
plugins {
    alias(libs.plugins.kotlin.compose)
}
// Optional stability reports: see 19. Performance Deep Dive (Q63)
```

*(Legacy note: Pre-Kotlin 2.0 projects configured `composeOptions { kotlinCompilerExtensionVersion = "..." }` separately.)*

---

### 38. How does Compose handle configuration changes?

**Answer:**
1. A **ViewModel** survives configuration recreation when its owner retains its store. `collectAsStateWithLifecycle()` observes the data. After process death a new ViewModel can recover saved inputs through `SavedStateHandle` if the system restores the task.
2. **`rememberSaveable`** can restore small saveable UI values when the host restores instance state. Use persistent storage for durable user data.
*(See [20. Error Handling & Edge Cases](./20_Error_Handling__Edge_Cases.md#66-how-to-handle-configuration-changes-and-adaptive-layouts-properly) for custom `Saver` examples and `WindowSizeClass` adaptive layouts.)*

---

### 39. How to implement gesture handling (`Modifier.pointerInput`)?

**Answer:**
Use `pointerInput` with a gesture detector such as `detectDragGestures`. Read the pixel offset in the placement lambda to avoid recomposing for that read. Import `androidx.compose.foundation.layout.absoluteOffset` for physical drag deltas so a rightward drag moves right in either layout direction. This example demonstrates unbounded dragging. In a real control constrain movement to the available space and provide accessible alternatives.

```kotlin
@Composable
fun DraggableBox() {
    var offsetX by remember { mutableFloatStateOf(0f) }
    var offsetY by remember { mutableFloatStateOf(0f) }

    Box(
        modifier = Modifier
            .absoluteOffset { IntOffset(offsetX.roundToInt(), offsetY.roundToInt()) }
            .size(100.dp)
            .background(MaterialTheme.colorScheme.primary)
            .pointerInput(Unit) {
                detectDragGestures { change, dragAmount ->
                    change.consume()
                    offsetX += dragAmount.x
                    offsetY += dragAmount.y
                }
            }
    )
}
```

---

### 40. How does `LazyColumn` save and restore scroll position?

**Answer:**
`rememberLazyListState()` uses `rememberSaveable` with `LazyListState.Saver`. The default saver stores the first visible index and scroll offset. When the host restores saved state, the same index can refer to different data. Stable keys also help maintain the visible item during insertions and removals in a live list.

```kotlin
// Shared by questions 40 and 42. Import androidx.compose.foundation.lazy.items.
data class FeedRow(val id: Long, val title: String) // Unique, stable id per row

@Composable
fun ScrollableList(rows: List<FeedRow>) {
    // The host can restore the saved index and pixel offset.
    val listState = rememberLazyListState()

    LazyColumn(state = listState) {
        items(rows, key = { it.id }) { row ->
            Text(row.title, modifier = Modifier.padding(16.dp))
        }
    }
}
```

---

### 41. What is Compose Multiplatform (CMP)?

**Answer:**
Compose Multiplatform (by JetBrains) shares declarative Compose UI across **Android**, **iOS** (Stable as of 1.8.0 / May 2025), **Desktop** (JVM), and **Web** (Kotlin/Wasm).

```kotlin
// commonMain
@Composable
fun App() {
    MaterialTheme {
        Text("Hello from Compose Multiplatform!")
    }
}
```
*(See [Compose Multiplatform on iOS](../../cross-platform/kmp/02_compose_multiplatform_on_ios.md) for architecture and SKIKO rendering trade-offs.)*

---

### 42. How to implement Pull-to-Refresh in Material 3?

**Answer:**
Use Material 3's **`PullToRefreshBox`** (`androidx.compose.material3.pulltorefresh`, replacing legacy Material 2 `Modifier.pullRefresh` / `PullRefreshIndicator`) and launch refresh work in `ViewModel` or `rememberCoroutineScope()`:

```kotlin
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PullToRefreshScreen(
    rows: List<FeedRow>,
    isRefreshing: Boolean,
    onRefresh: () -> Unit
) {
    PullToRefreshBox(
        isRefreshing = isRefreshing,
        onRefresh = onRefresh
    ) {
        LazyColumn(modifier = Modifier.fillMaxSize()) {
            items(rows, key = { it.id }) { row ->
                Text(text = row.title, modifier = Modifier.padding(16.dp))
            }
        }
    }
}
```

---

### 43. How to handle Forms and Validation in Compose?

**Answer:**
Keep validation pure and observable (either via `ViewModel` `StateFlow` or `BasicTextField` `TextFieldState` / `rememberSaveable`), show errors explicitly with `isError` + `supportingText`, and avoid blocking the user prematurely before blur/submit.

```kotlin
@Composable
fun EmailField(
    email: String,
    emailError: String?,
    onEmailChange: (String) -> Unit
) {
    OutlinedTextField(
        value = email,
        onValueChange = onEmailChange,
        label = { Text("Email") },
        isError = emailError != null,
        supportingText = emailError?.let { msg -> { Text(msg) } },
        singleLine = true,
        modifier = Modifier.fillMaxWidth()
    )
}
```

---

### 44. How to migrate an XML View app to Compose incrementally?
See [13. Interoperability](./13_Interoperability.md) and [View–Compose Interoperability & Incremental Migration](../04_views_and_layouts/01_views_and_layouts.md#7-viewcompose-interoperability--incremental-migration).

---

### 45. What are the top Architecture Best Practices for Compose?
See [23. Architecture & Best Practices](./23_Architecture__Best_Practices.md) for the complete UDF `ViewModel`, modularization, and accessibility guide.
