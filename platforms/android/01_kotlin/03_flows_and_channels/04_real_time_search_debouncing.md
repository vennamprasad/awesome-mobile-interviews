## **2. Search with Debouncing (Real-Time Search)**

### **Problem**: Avoid searching on every keystroke while preventing stale results, cancelled-request leaks, and stuck UI states

### **Common Bug: Filtering Before `flatMapLatest`**

Placing `.filter { it.length >= 3 }` **before** `.flatMapLatest { ... }` causes three production bugs:
1. **Stale results remain on screen:** When a user searches `"kotlin"` and then clears the input to `""` or backspaces to `"ko"`, `.filter` drops the emission so `flatMapLatest` never emits an empty/idle state.
2. **In-flight network requests are not cancelled:** Because `""` and `"ko"` are filtered out before reaching `flatMapLatest`, any still-running `"kotlin"` request continues executing instead of being cancelled.
3. **Broken `distinctUntilChanged()`:** Searching `"kotlin"`, clearing to `""`, and typing `"kotlin"` again produces two consecutive `"kotlin"` emissions after `.filter`—so `.distinctUntilChanged()` suppresses the second search.

### **Production Solution (Kotlin Flow + Sealed UI State + Lifecycle-Aware Collection)**

```kotlin
sealed interface SearchUiState {
    data object Idle : SearchUiState
    data object Loading : SearchUiState
    data class Success(val results: List<SearchResult>) : SearchUiState
    data class Empty(val query: String) : SearchUiState
    data class Error(val message: String) : SearchUiState
}

@OptIn(FlowPreview::class, ExperimentalCoroutinesApi::class)
class SearchViewModel(
    private val searchRepository: SearchRepository
) : ViewModel() {

    private val _searchQuery = MutableStateFlow("")

    val uiState: StateFlow<SearchUiState> = _searchQuery
        .map { it.trim() }
        .distinctUntilChanged()
        .debounce { query ->
            // Clear immediately on blank/short queries; debounce valid queries
            if (query.length < MIN_QUERY_LENGTH) 0L else SEARCH_DEBOUNCE_MS
        }
        .flatMapLatest { query ->
            if (query.length < MIN_QUERY_LENGTH) {
                flowOf(SearchUiState.Idle)
            } else {
                flow {
                    emit(SearchUiState.Loading)
                    val results = searchRepository.search(query)
                    emit(
                        if (results.isEmpty()) SearchUiState.Empty(query)
                        else SearchUiState.Success(results)
                    )
                }.catch { throwable ->
                    // Flow.catch already ignores CancellationException and rethrows it
                    emit(SearchUiState.Error(throwable.message ?: "Search failed"))
                }
            }
        }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = SearchUiState.Idle
        )

    fun onSearchQueryChanged(query: String) {
        _searchQuery.value = query
    }

    private companion object {
        const val MIN_QUERY_LENGTH = 3
        const val SEARCH_DEBOUNCE_MS = 300L
    }
}
```

### **Lifecycle-Aware Collection in the UI**

#### Jetpack Compose
```kotlin
@Composable
fun SearchScreen(viewModel: SearchViewModel) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    when (val state = uiState) {
        SearchUiState.Idle -> HintPrompt("Type at least 3 characters")
        SearchUiState.Loading -> CircularProgressIndicator()
        is SearchUiState.Success -> ResultsList(state.results)
        is SearchUiState.Empty -> EmptyResultsView(state.query)
        is SearchUiState.Error -> ErrorRetryView(state.message)
    }
}
```

#### Views (`AppCompatActivity` / `Fragment`)
```kotlin
class SearchActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        searchEditText.addTextChangedListener { text ->
            viewModel.onSearchQueryChanged(text?.toString().orEmpty())
        }

        lifecycleScope.launch {
            repeatOnLifecycle(Lifecycle.State.STARTED) {
                viewModel.uiState.collect { state ->
                    render(state)
                }
            }
        }
    }
}
```

### **Why This Pattern Works**
- **`map { it.trim() }.distinctUntilChanged()` before `debounce`:** Ignores whitespace-only changes and prevents duplicate consecutive queries, while allowing `"kotlin"` -> `""` -> `"kotlin"` to re-trigger cleanly.
- **Conditional `debounce { ... }`:** Short or cleared queries emit `Idle` immediately (0ms), clearing results and cancelling any in-flight search right away, while valid queries wait `300ms`.
- **`flatMapLatest`:** Automatically cancels the previous in-flight `searchRepository.search(query)` coroutine when a newer query arrives, preventing stale responses from overwriting newer results.
- **`Flow.catch` cancellation transparency:** `Flow.catch` handles upstream exceptions without swallowing `CancellationException`, so structured cancellation inside `flatMapLatest` remains intact.
- **Explicit `Empty` vs `Error` states:** Distinguishes zero server matches from network/server failures so the UI can show a retry action only on errors.
- **Lifecycle-aware collection:** `repeatOnLifecycle(Lifecycle.State.STARTED)` (and `collectAsStateWithLifecycle()` in Compose) stops upstream collection when backgrounded, working together with `SharingStarted.WhileSubscribed(5_000)` to survive brief configuration changes like rotation without restarting work.
