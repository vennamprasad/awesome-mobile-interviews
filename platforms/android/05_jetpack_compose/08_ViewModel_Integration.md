## **ViewModel Integration**

### 22. How to integrate `ViewModel` with Compose?

**Answer:**
Obtain screen-scoped `ViewModel`s via `viewModel()` or `hiltViewModel()`, kick off initial loading inside `ViewModel` (or reactive Flows with `SharingStarted.WhileSubscribed(5_000)`) rather than `LaunchedEffect(Unit)` (which re-triggers on rotation), and collect state using **`collectAsStateWithLifecycle()`**.

```kotlin
class HomeViewModel(
    private val repository: HomeRepository
) : ViewModel() {
    val uiState: StateFlow<HomeUiState> = repository.observeHome()
        .map<List<Item>, HomeUiState> { HomeUiState.Success(it) }
        .catch { emit(HomeUiState.Error(it.message ?: "Load failed")) }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = HomeUiState.Loading
        )
}

@Composable
fun HomeScreen(viewModel: HomeViewModel = hiltViewModel()) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    when (val state = uiState) {
        HomeUiState.Loading -> LoadingIndicator()
        is HomeUiState.Error -> ErrorMessage(state.message)
        is HomeUiState.Success -> ContentView(state.items)
    }
}
```

---

### 23. What is the difference between `collectAsState()` and `collectAsStateWithLifecycle()`?

**Answer:**

| API | Lifecycle Awareness | Recommended For |
| :--- | :--- | :--- |
| **`collectAsState()`** | Composition-only (keeps collecting when app is backgrounded in `ON_STOP`) | Platform-agnostic Kotlin Multiplatform code or non-lifecycle flows |
| **`collectAsStateWithLifecycle()`** | Stops collecting when `Lifecycle` drops below `STARTED` (`minActiveState = Lifecycle.State.STARTED`) | **All Android UI screens** (`androidx.lifecycle:lifecycle-runtime-compose`) |

```kotlin
// ✅ Recommended on Android: pauses upstream collection when backgrounded
val uiState by viewModel.uiState.collectAsStateWithLifecycle()
```

**Why `collectAsStateWithLifecycle()` matters in production:**
- **Saves battery & network/sensor resources:** Works with `SharingStarted.WhileSubscribed(5_000)` to stop Firestore listeners, GPS updates, or polling when the user minimizes the app, while still surviving brief screen rotations.
- **Prevents background UI work:** Avoids unnecessary recompositions or state emissions while the Activity is stopped.
