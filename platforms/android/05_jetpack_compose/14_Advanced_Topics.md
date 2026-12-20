## **Compiler, Gestures, M3 Pull-to-Refresh & Compose Multiplatform**

### 37. How is the Compose Compiler configured in modern Kotlin 2.0+ projects?

**Answer:**
The Compose Compiler is a Kotlin compiler plugin that transforms `@Composable` functions (injecting `$composer` and `$changed` parameters for positional memoization, restart groups, and skipping).

- **Modern Kotlin 2.0+ Setup:** The Compose Compiler now ships in lockstep with Kotlin via the official **`org.jetbrains.kotlin.plugin.compose`** Gradle plugin—you no longer need to manually match `kotlinCompilerExtensionVersion`!

```kotlin
// Module build.gradle.kts (Kotlin 2.0+)
plugins {
    alias(libs.plugins.kotlin.compose)
}

composeCompiler {
    reportsDestination = layout.buildDirectory.dir("compose_compiler")
}
```

*(Legacy note: Pre-Kotlin 2.0 projects configured `composeOptions { kotlinCompilerExtensionVersion = "..." }` separately.)*

---

### 38. How does Compose handle configuration changes?

**Answer:**
1. **`ViewModel` + `collectAsStateWithLifecycle()`** retains business/screen state across configuration changes (not process death unless paired with `SavedStateHandle`).
2. **`rememberSaveable`** retains transient UI state across both configuration changes and OS process death.
*(See [20. Error Handling & Edge Cases](./20_Error_Handling__Edge_Cases.md#66-how-to-handle-configuration-changes-properly) for custom `Saver` examples and `WindowSizeClass` adaptive layouts.)*

---

### 39. How to implement gesture handling (`Modifier.pointerInput`)?

**Answer:**
Use `Modifier.pointerInput(keys)` with built-in gesture detectors (`detectTapGestures`, `detectDragGestures`, `detectTransformGestures`, `detectHorizontalDragGestures`) and defer offset reads into `Modifier.offset { ... }` so dragging skips Composition:

```kotlin
@Composable
fun DraggableBox() {
    var offsetX by remember { mutableFloatStateOf(0f) }
    var offsetY by remember { mutableFloatStateOf(0f) }

    Box(
        modifier = Modifier
            .offset { IntOffset(offsetX.roundToInt(), offsetY.roundToInt()) }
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
`rememberLazyListState()` **already uses `rememberSaveable(saver = LazyListState.Saver)` internally**, so scroll index and pixel offset automatically survive configuration changes and process death as long as the list items are present on restoration!

```kotlin
@Composable
fun ScrollableList(items: List<String>) {
    // Automatically saved and restored across rotation via LazyListState.Saver
    val listState = rememberLazyListState()

    LazyColumn(state = listState) {
        itemsIndexed(items, key = { index, item -> "$index-$item" }) { _, item ->
            Text(item, modifier = Modifier.padding(16.dp))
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
    items: List<String>,
    isRefreshing: Boolean,
    onRefresh: () -> Unit
) {
    PullToRefreshBox(
        isRefreshing = isRefreshing,
        onRefresh = onRefresh
    ) {
        LazyColumn(modifier = Modifier.fillMaxSize()) {
            items(items, key = { it }) { item ->
                Text(text = item, modifier = Modifier.padding(16.dp))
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
