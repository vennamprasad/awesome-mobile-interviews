## **4. Search with Debouncing (Real-Time Search)**

### **Problem**: Avoid searching on every keystroke while preventing stale results, cancelled-request leaks, and stuck UI states

### **Common Bug: Filtering Before `flatMapLatest`**

Placing `.filter { it.length >= 3 }` **before** `.flatMapLatest { ... }` causes three production bugs:
1. **Stale results remain on screen:** When a user searches `"kotlin"` and then clears the input to `""` or backspaces to `"ko"`, `.filter` drops the emission so `flatMapLatest` never emits an empty/idle state.
2. **In-flight network requests are not cancelled:** Because `""` and `"ko"` are filtered out before reaching `flatMapLatest`, any still-running `"kotlin"` request continues executing instead of being cancelled.
3. **Broken `distinctUntilChanged()`:** Searching `"kotlin"`, clearing to `""`, and typing `"kotlin"` again produces two consecutive `"kotlin"` emissions after `.filter`—so `.distinctUntilChanged()` suppresses the second search.

### **Search example (Kotlin Flow + sealed UI state + lifecycle-aware collection)**

The UI and dependency injection snippets are excerpts. The repository below returns the same domain model used by the Turbine example.

```kotlin
data class SearchResult(val title: String)

fun interface SearchRepository {
    suspend fun search(query: String): List<SearchResult>
}

sealed interface SearchUiState {
    data object Idle : SearchUiState
    data object Loading : SearchUiState
    data class Success(val results: List<SearchResult>) : SearchUiState
    data class Empty(val query: String) : SearchUiState
    data class Error(val message: String) : SearchUiState
}

@OptIn(ExperimentalCoroutinesApi::class)
class SearchViewModel(
    private val searchRepository: SearchRepository
) : ViewModel() {

    private val _searchQuery = MutableStateFlow("")

    val uiState: StateFlow<SearchUiState> = _searchQuery
        .map { it.trim() }
        .distinctUntilChanged()
        .flatMapLatest { query ->
            if (query.length < MIN_QUERY_LENGTH) {
                flowOf(SearchUiState.Idle)
            } else {
                flow<SearchUiState> {
                    emit(SearchUiState.Loading)
                    delay(SEARCH_DEBOUNCE_MS)
                    val results = searchRepository.search(query)
                    emit(
                        if (results.isEmpty()) SearchUiState.Empty(query)
                        else SearchUiState.Success(results)
                    )
                }.catch { throwable ->
                    if (throwable is CancellationException) throw throwable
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
- Trim and deduplicate before switching. An observed clear resets the comparison, so the same query can run again.
- Each new distinct query reaching `flatMapLatest` cancels the previous inner flow. Short queries return `Idle`. Valid queries emit `Loading` and wait 300 ms before starting the request.
- The repository must cooperate with cancellation. The inner `catch` propagates cancellation and maps other upstream failures to UI errors.
- **Explicit `Empty` vs `Error` states:** Distinguishes zero server matches from network/server failures so the UI can show a retry action only on errors.
- **Lifecycle-aware collection:** `repeatOnLifecycle(Lifecycle.State.STARTED)` (and `collectAsStateWithLifecycle()` in Compose) stops upstream collection when backgrounded, working together with `SharingStarted.WhileSubscribed(5_000)` to survive brief configuration changes like rotation without restarting work.
