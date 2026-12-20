## **Advanced State Management & Snapshot System**

> For `produceState` and `rememberUpdatedState` deep dives with sequence diagrams, see [05. Side Effects](./05_Side_Effects.md).

### 49. How does Compose's Snapshot System (`Snapshot` isolation) work?

**Answer:**
Compose state (`mutableStateOf`, `mutableStateListOf`, `mutableStateMapOf`) is powered by **Multiversion Concurrency Control (MVCC) Snapshots**:
- Each composition pass reads state within an isolated **Snapshot**, guaranteeing a consistent view of state during that frame even if a background coroutine mutates state concurrently.
- When multiple related state mutations must appear **atomically** together across threads, wrap them in `Snapshot.withMutableSnapshot { ... }`:

```kotlin
Snapshot.withMutableSnapshot {
    items = newItems
    selectedIndex = 0
}
```

---

### 50. How do `remember` keys and `movableContentOf` work?

**Answer:**
- **`remember(key1, key2)`:** Caches the lambda result in the **Slot Table** for the current call site; if any key fails `equals()` compared to the previous composition, the calculation re-runs and updates the slot.
- **`movableContentOf`:** Wraps a `@Composable` lambda so its internal `remember` state and nodes **move without losing state or re-initializing** when reparented across branches (e.g., switching between Portrait `Column` and Landscape `Row`, or moving a video player between compact and fullscreen containers):

```kotlin
@Composable
fun ResponsiveMediaPlayer(isFullscreen: Boolean, videoUrl: String) {
    val playerContent = remember(videoUrl) {
        movableContentOf { VideoPlayer(url = videoUrl) }
    }

    if (isFullscreen) {
        Box(modifier = Modifier.fillMaxSize()) { playerContent() }
    } else {
        Column {
            Box(modifier = Modifier.height(220.dp)) { playerContent() }
            VideoComments()
        }
    }
}
```

---

### 51. How should you share state across composable levels?

**Answer:**
1. **State Hoisting (Default):** Pass immutable state down and event callbacks up (`ParentScreen` -> `ChildA` / `ChildB`).
2. **Screen-Level `ViewModel`:** Holds business logic and `StateFlow<UiState>`, collected via `collectAsStateWithLifecycle()`.
3. **Immutable `CompositionLocal` (Cross-cutting UI tokens only):** Provide read-only theme/spacing/analytics objects—avoid placing `MutableState` inside `CompositionLocal` because it breaks Unidirectional Data Flow and hides mutations.

---

### 52. What are Plain State Holders and when should you use them?

**Answer:**
**Plain State Holders** (`@Stable` classes remembered with a `remember*State()` composable function) encapsulate **pure UI logic** (scroll/drawer/snackbar/expansion/validation coordination) separately from `ViewModel` business logic:

```kotlin
@Stable
class SearchUiStateHolder(
    initialQuery: String = "",
    private val coroutineScope: CoroutineScope,
    private val onSearch: suspend (String) -> List<SearchResult>
) {
    var query by mutableStateOf(initialQuery)
        private set

    var results by mutableStateOf<List<SearchResult>>(emptyList())
        private set

    var isLoading by mutableStateOf(false)
        private set

    private var searchJob: Job? = null

    fun updateQuery(newQuery: String) {
        query = newQuery
        searchJob?.cancel()
        if (newQuery.trim().length < 3) {
            results = emptyList()
            isLoading = false
            return
        }
        searchJob = coroutineScope.launch {
            delay(300)
            isLoading = true
            try {
                results = onSearch(newQuery.trim())
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                results = emptyList()
            } finally {
                isLoading = false
            }
        }
    }
}

@Composable
fun rememberSearchUiStateHolder(
    initialQuery: String = "",
    onSearch: suspend (String) -> List<SearchResult>
): SearchUiStateHolder {
    val scope = rememberCoroutineScope()
    val currentOnSearch by rememberUpdatedState(onSearch)
    return remember(scope) {
        SearchUiStateHolder(
            initialQuery = initialQuery,
            coroutineScope = scope,
            onSearch = { query -> currentOnSearch(query) }
        )
    }
}
```
