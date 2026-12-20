## **Error Handling, Predictive Back & Configuration Changes**

### 64. How to handle errors in Compose?

**Answer:**
Unlike React's class-based Error Boundaries, **Jetpack Compose does NOT allow `try { ... } catch` around `@Composable` function invocations** (the Compose compiler rejects it because composition execution is interleaved with the Slot Table and state snapshots).

Instead, handle errors in your **ViewModel / data layer** and model error states explicitly in `UiState`:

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
`LaunchedEffect` already runs inside a coroutine—no extra `scope.launch` is needed, and remember to apply `innerPadding`:

```kotlin
@Composable
fun ScreenWithSnackbar(
    errorMessage: String?,
    onErrorDismissed: () -> Unit,
    onRetry: () -> Unit
) {
    val snackbarHostState = remember { SnackbarHostState() }

    LaunchedEffect(errorMessage) {
        if (errorMessage != null) {
            val result = snackbarHostState.showSnackbar(
                message = errorMessage,
                actionLabel = "Retry"
            )
            if (result == SnackbarResult.ActionPerformed) {
                onRetry()
            }
            onErrorDismissed()
        }
    }

    Scaffold(
        snackbarHost = { SnackbarHost(snackbarHostState) }
    ) { innerPadding ->
        Box(modifier = Modifier.padding(innerPadding)) {
            // Screen content
        }
    }
}
```

---

### 65. How to handle Back Press & Predictive Back in Compose?

**Answer:**
- **`BackHandler(enabled)`:** Intercepts system back events when `enabled = true` (the innermost enabled `BackHandler` in composition wins).
- **`PredictiveBackHandler` (`androidx.activity:activity-compose`):** Supports Android 14+ predictive back gesture progress (`Flow<BackEventCompat>`) so you can animate a real-time swipe-back preview before the user commits or cancels the gesture!

```kotlin
@Composable
fun UnsavedChangesBackHandler(
    hasUnsavedChanges: Boolean,
    onConfirmDiscard: () -> Unit
) {
    var showDialog by remember { mutableStateOf(false) }

    BackHandler(enabled = hasUnsavedChanges) {
        showDialog = true
    }

    if (showDialog) {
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
1. **`ViewModel` + `SavedStateHandle`:** Retains business state across rotation and restores small key state across process death.
2. **`rememberSaveable` with custom `Saver`:** Persists UI-only state across both rotation and process death:

```kotlin
data class SearchFilters(
    val category: String = "",
    val minPrice: Int = 0,
    val maxPrice: Int = 1000
)

val SearchFiltersSaver = Saver<SearchFilters, List<Any>>(
    save = { listOf(it.category, it.minPrice, it.maxPrice) },
    restore = {
        SearchFilters(
            category = it[0] as String,
            minPrice = it[1] as Int,
            maxPrice = it[2] as Int
        )
    }
)

@Composable
fun SearchFilterBar() {
    var filters by rememberSaveable(stateSaver = SearchFiltersSaver) {
        mutableStateOf(SearchFilters())
    }
}
```

3. **Adaptive Layouts (`WindowSizeClass`):** Prefer `currentWindowAdaptiveInfo().windowSizeClass` over raw `LocalConfiguration.current.orientation` so foldables and split-screen multi-window layouts adapt cleanly based on available width/height breakpoints.
