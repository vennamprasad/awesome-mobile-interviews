## **Architecture & Best Practices**

### 74. What is the recommended architecture for Compose apps?

**Answer:**
**Recommended: MVVM / UDF (Unidirectional Data Flow)** — state flows down from `ViewModel` via `StateFlow`, events flow up via callbacks, and navigation/side-effect triggers stay cleanly separated from business logic.

```kotlin
// 1. Immutable UI State
data class HomeUiState(
    val isLoading: Boolean = false,
    val items: List<Item> = emptyList(),
    val error: String? = null,
    val selectedFilter: Filter = Filter.ALL
)

// 2. User Intents / Events
sealed interface HomeUiEvent {
    data class FilterChanged(val filter: Filter) : HomeUiEvent
    data object Refresh : HomeUiEvent
}

// 3. ViewModel
@HiltViewModel
class HomeViewModel @Inject constructor(
    private val repository: ItemRepository
) : ViewModel() {

    private val _uiState = MutableStateFlow(HomeUiState())
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()
    private var loadJob: Job? = null

    init {
        loadItems()
    }

    fun onEvent(event: HomeUiEvent) {
        when (event) {
            is HomeUiEvent.FilterChanged -> {
                _uiState.update { it.copy(selectedFilter = event.filter) }
                loadItems()
            }
            HomeUiEvent.Refresh -> loadItems()
        }
    }

    private fun loadItems() {
        loadJob?.cancel() // Prevent rapid filter changes from resolving out of order
        loadJob = viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            try {
                val items = repository.getItems(_uiState.value.selectedFilter)
                _uiState.update { it.copy(items = items, isLoading = false) }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                _uiState.update { it.copy(error = e.message ?: "Load failed", isLoading = false) }
            }
        }
    }
}

// 4. Stateful Route + Stateless Screen Content
@Composable
fun HomeScreen(
    onNavigateToDetail: (Int) -> Unit,
    viewModel: HomeViewModel = hiltViewModel()
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    HomeScreenContent(
        uiState = uiState,
        onEvent = viewModel::onEvent,
        onItemClick = onNavigateToDetail
    )
}

@Composable
private fun HomeScreenContent(
    uiState: HomeUiState,
    onEvent: (HomeUiEvent) -> Unit,
    onItemClick: (Int) -> Unit
) {
    Column {
        FilterChips(
            selectedFilter = uiState.selectedFilter,
            onFilterChange = { onEvent(HomeUiEvent.FilterChanged(it)) }
        )

        when {
            uiState.isLoading -> LoadingIndicator()
            uiState.error != null -> ErrorMessage(uiState.error)
            else -> ItemList(items = uiState.items, onItemClick = onItemClick)
        }
    }
}
```

**Key Principles:**
1. **Single source of truth:** Screen state owned by `ViewModel` (`StateFlow`).
2. **Unidirectional data flow:** State down, events up; keep `NavController` out of `ViewModel` and leaf composables.
3. **Stateless UI previews:** Separating `HomeScreen` (ViewModel) from `HomeScreenContent` makes `@Preview` and UI testing effortless.

---

### 75. Best practices for production Compose apps?

**Answer:**

1. **Hoist State Appropriately:** Hoist shared state to the lowest common ancestor (or `ViewModel` for business logic) while keeping transient visual state local.
2. **Keep Composables Small, Focused & Pure:** Accept a trailing `modifier: Modifier = Modifier` parameter on reusable UI components, and never execute side effects directly in the composable body.
3. **Use Stable Keys & Phase Deferral in Lists:** Always pass `key` and `contentType` in `LazyColumn`/`LazyVerticalGrid`, and defer scroll/animation state reads to Layout/Draw phases (`offset { }`, `graphicsLayer { }`).
4. **Collect Lifecycle-Aware:** Always use `collectAsStateWithLifecycle()` on Android instead of `collectAsState()`.
5. **Design for Accessibility (`a11y`):**
   - Ensure interactive targets are at least **`48.dp x 48.dp`** (Material components enforce this automatically).
   - Provide `contentDescription` on meaningful icons/images (`null` for decorative ones), mark section headers with `Modifier.semantics { heading() }`, and use `Modifier.clickable(role = Role.Button, onClickLabel = "...")` or `Button`/`IconButton` (never attach `Role.Button` to a non-clickable `Text`!).
   - Group multi-text list cards with `Modifier.semantics(mergeDescendants = true) {}` so TalkBack reads a card as one coherent announcement.
6. **Multi-Configuration Previews:**
```kotlin
@Preview(name = "Light Mode")
@Preview(name = "Dark Mode", uiMode = Configuration.UI_MODE_NIGHT_YES)
@Preview(name = "Large Font", fontScale = 2f)
@Composable
fun UserCardPreview() {
    MyAppTheme {
        UserCard(sampleUser)
    }
}
```
7. **Modularization:** Split `:feature:*`, `:core:ui`, and `:core:designsystem` so feature screens compile cleanly in parallel and reuse design tokens.
8. **Baseline Profiles & Testing:** Ship a `BaselineProfileRule` profile and cover critical flows with `createComposeRule()`, `StateRestorationTester`, and screenshot tests (Roborazzi/Paparazzi).
