## **Architecture & Best Practices**

### 74. What is the recommended architecture for Compose apps?

**Answer:**
Use unidirectional data flow. The ViewModel exposes screen state and the UI sends events through callbacks. This excerpt assumes a Hilt host, main-thread events and a main-safe suspending repository that reports recoverable failures as `IOException`. Import `kotlinx.coroutines.ensureActive`. The filter, item and UI helpers are app-defined.

```kotlin
// 1. Publish snapshots and use immutable Item and Filter values.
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

    @androidx.annotation.MainThread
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
        loadJob?.cancel()
        val filter = _uiState.value.selectedFilter
        loadJob = viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, error = null) }
            try {
                val items = repository.getItems(filter)
                coroutineContext.ensureActive()
                _uiState.update { it.copy(items = items.toList(), isLoading = false) }
            } catch (e: CancellationException) {
                throw e
            } catch (e: java.io.IOException) {
                coroutineContext.ensureActive()
                _uiState.update { it.copy(error = "Load failed", isLoading = false) }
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
2. **Reusable UI elements** — Accept `modifier: Modifier = Modifier` as the first optional parameter and apply it to the root. Run side effects in event handlers or appropriate effect APIs.
3. **Lazy layouts** — Use stable, unique, Bundle-compatible keys for movable rows. Specify `contentType` for mixed row types. Defer reads with `offset { }` or `graphicsLayer { }` when only placement or layer properties change.
4. **Flow collection** — Prefer `collectAsStateWithLifecycle()` for Android screen state. Collection normally stops below `STARTED`. Use `collectAsState()` when the composition alone should govern collection.
5. **Design for Accessibility (`a11y`):**
   - Reserve at least **48 × 48 dp** per touch target. Check custom controls and spacing because expanded hit areas can overlap.
   - Provide `contentDescription` on meaningful icons/images (`null` for decorative ones), mark section headers with `Modifier.semantics { heading() }`, and use `Modifier.clickable(role = Role.Button, onClickLabel = "...")` or `Button`/`IconButton` (never attach `Role.Button` to a non-clickable `Text`!).
   - Group related text with `Modifier.semantics(mergeDescendants = true) {}`. A nested button can remain independently focusable. Inspect the semantics tree and verify TalkBack navigation.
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
7. **Modularization** — Independent feature modules can build in parallel when enabled. Keep shared design tokens in a common module and avoid unnecessary dependencies between features.
8. **Baseline Profiles & Testing:** Ship a `BaselineProfileRule` profile and cover critical flows with `createComposeRule()`, `StateRestorationTester`, and screenshot tests (Roborazzi/Paparazzi).
