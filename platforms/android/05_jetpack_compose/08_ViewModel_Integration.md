## **ViewModel Integration**

### 22. How to integrate `ViewModel` with Compose?

**Answer:**
`viewModel()` and `hiltViewModel()` normally use the closest `ViewModelStoreOwner`. Inside a Navigation Compose destination, this is usually its back stack entry. At the Activity root it can be the Activity. Keep screen data in the ViewModel and use `collectAsStateWithLifecycle()` to observe it. A `LaunchedEffect(Unit)` runs again on a new composition entry. `WhileSubscribed` can also restart its source after a gap in subscribers.

This excerpt assumes a Hilt-enabled host, a binding for `HomeRepository`, and an `observeHome()` method returning `Flow<List<Item>>`. The UI state variants and rendering functions are app-defined. With AndroidX Hilt 1.3+, use `androidx.hilt:hilt-lifecycle-viewmodel-compose` for the import shown here.

```kotlin
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.hilt.lifecycle.viewmodel.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import javax.inject.Inject
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn

@HiltViewModel
class HomeViewModel @Inject constructor(
    private val repository: HomeRepository
) : ViewModel() {
    val uiState: StateFlow<HomeUiState> = repository.observeHome()
        .map<List<Item>, HomeUiState> { HomeUiState.Success(it) }
        .catch { failure ->
            if (failure !is java.io.IOException) throw failure
            emit(HomeUiState.Error("Load failed"))
        }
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

The example handles an expected I/O failure by emitting an error and completing that upstream collection. Add an explicit retry policy or reload trigger if the user should be able to retry while still subscribed.

---

### 23. What is the difference between `collectAsState()` and `collectAsStateWithLifecycle()`?

**Answer:**

| API | Lifecycle Awareness | Recommended For |
| :--- | :--- | :--- |
| **`collectAsState()`** | Collects while the call stays in composition, even if the host stops | When collection should follow composition lifetime |
| **`collectAsStateWithLifecycle()`** | By default collects at `STARTED` or higher, cancels collection below it and restarts when active again | Lifecycle-aware Android UI with `androidx.lifecycle:lifecycle-runtime-compose` |

```kotlin
// In a composable with a HomeViewModel parameter. Follows the current LifecycleOwner.
val uiState by viewModel.uiState.collectAsStateWithLifecycle()
```

**Why `collectAsStateWithLifecycle()` matters in production:**
- **Subscriber lifetime.** With `SharingStarted.WhileSubscribed(5_000)`, the sharing coroutine waits five seconds after the last subscriber leaves before stopping upstream collection. A new subscriber during the delay keeps it running.
- **Resource lifetime.** A callback-based source must unregister its listener when cancelled, for example in `callbackFlow` using `awaitClose`. Other subscribers or independently running producers can keep work active while this screen is stopped.
