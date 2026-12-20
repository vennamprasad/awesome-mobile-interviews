## **Error Handling, Predictive Back & Configuration Changes**

### 64. How to handle errors in Compose?

**Answer:**
Unlike React's class-based Error Boundaries, **Jetpack Compose does NOT allow `try { ... } catch` around `@Composable` function invocations** (the Compose compiler rejects it because composition execution is interleaved with the Slot Table and state snapshots).

Handle expected failures in the ViewModel or data layer and expose a typed `UiState`. This excerpt assumes a Hilt-provided `DataViewModel` with a `StateFlow<UiState<Data>>` and a no-argument `retry()`. The app supplies `Data` and the rendering composables.

```kotlin
sealed interface UiState<out T> {
    data object Loading : UiState<Nothing>()
    data class Success<T>(val data: T) : UiState<T>()
    data class Error(val message: String) : UiState<Nothing>()
}

@Composable
fun DataScreen(viewModel: DataViewModel = hiltViewModel()) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    when (val state = uiState) {
        UiState.Loading -> LoadingIndicator()
        is UiState.Success -> ContentView(state.data)
        is UiState.Error -> ErrorView(
            message = state.message,
            onRetry = viewModel::retry
        )
    }
}
```

**Transient Errors with `Scaffold` & `SnackbarHostState`:**
Give each new error a unique ID, even when messages repeat. The state owner supplies the current error and handles `onResolved(id, retry)` by checking that the ID is still current, acknowledging it and then retrying if requested. If the effect is cancelled, leave unresolved errors pending. `showSnackbar` suspends inside `LaunchedEffect`.

```kotlin
// Import androidx.compose.foundation.layout.consumeWindowInsets and Material 3 snackbar APIs.
data class PendingError(val id: Long, val message: String)

@Composable
fun ScreenWithSnackbar(
    error: PendingError?,
    onResolved: (id: Long, retry: Boolean) -> Unit
) {
    val snackbarHostState = remember { SnackbarHostState() }

    val currentOnResolved by rememberUpdatedState(onResolved)
    LaunchedEffect(error) {
        val pending = error ?: return@LaunchedEffect
        val result = snackbarHostState.showSnackbar(
            message = pending.message,
            actionLabel = "Retry",
            withDismissAction = true,
            duration = SnackbarDuration.Long
        )
        currentOnResolved(pending.id, result == SnackbarResult.ActionPerformed)
    }

    Scaffold(
        snackbarHost = { SnackbarHost(snackbarHostState) }
    ) { innerPadding ->
        Box(modifier = Modifier.padding(innerPadding).consumeWindowInsets(innerPadding)) {
            // Screen content
        }
    }
}
```

---

### 65. How to handle Back Press & Predictive Back in Compose?

**Answer:**
- **`BackHandler`** uses the last composed enabled handler among active handlers. Keep it in composition and change `enabled` to preserve ordering. The dialog below uses this completion-only API.
- **`PredictiveBackHandler`** in `androidx.activity:activity-compose` can receive gesture progress on Android 14+. Collect the supplied Flow, commit after normal completion and reset preview state on cancellation. Rethrow `CancellationException` after cleanup.

```kotlin
@Composable
fun UnsavedChangesBackHandler(
    hasUnsavedChanges: Boolean,
    onConfirmDiscard: () -> Unit
) {
    var showDialog by remember(hasUnsavedChanges) { mutableStateOf(false) }

    BackHandler(enabled = hasUnsavedChanges) {
        showDialog = true
    }

    if (hasUnsavedChanges && showDialog) {
        AlertDialog(
            onDismissRequest = { showDialog = false },
            title = { Text("Discard changes?") },
            confirmButton = {
                TextButton(onClick = {
                    showDialog = false
                    onConfirmDiscard()
                }) { Text("Discard") }
            },
            dismissButton = {
                TextButton(onClick = { showDialog = false }) { Text("Keep editing") }
            }
        )
    }
}
```

---

### 66. How to handle configuration changes and adaptive layouts properly?

**Answer:**
1. **`ViewModel`** retains screen state across configuration recreation. After process death a new instance can read saved keys from `SavedStateHandle` if the task is restored.
2. **`rememberSaveable` with a custom `Saver`** can restore UI values when the host restores saved state. Persist durable data separately.

```kotlin
data class SearchFilters(
    val category: String = "",
    val minPrice: Int = 0,
    val maxPrice: Int = 1000
)

val SearchFiltersSaver = androidx.compose.runtime.saveable.listSaver<SearchFilters, Any>(
    save = { listOf(it.category, it.minPrice, it.maxPrice) },
    restore = { values ->
        val category = values.getOrNull(0) as? String
        val min = values.getOrNull(1) as? Int
        val max = values.getOrNull(2) as? Int
        if (values.size == 3 && category != null && min != null && max != null) {
            SearchFilters(category, min, max)
        } else null
    }
)

@Composable
fun SearchFilterBar() {
    var filters by rememberSaveable(stateSaver = SearchFiltersSaver) {
        mutableStateOf(SearchFilters())
    }
    OutlinedTextField(
        value = filters.category,
        onValueChange = { filters = filters.copy(category = it) },
        label = { Text("Category") }
    )
}
```

3. **Adaptive Layouts (`WindowSizeClass`):** Prefer `currentWindowAdaptiveInfo().windowSizeClass` over raw `LocalConfiguration.current.orientation` so foldables and split-screen multi-window layouts adapt cleanly based on available width/height breakpoints.
