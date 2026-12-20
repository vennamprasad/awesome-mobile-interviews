## **Advanced State Management & Snapshot System**

> For `produceState` and `rememberUpdatedState` deep dives with sequence diagrams, see [05. Side Effects](./05_Side_Effects.md).

### 49. How does Compose's Snapshot System (`Snapshot` isolation) work?

**Answer:**
Compose state (`mutableStateOf`, `mutableStateListOf`, `mutableStateMapOf`) is powered by **Multiversion Concurrency Control (MVCC) Snapshots**:
- An isolated snapshot supplies a consistent view of snapshot state, including local changes, for reads in that snapshot. Layout and drawing can read state independently. Ordinary mutable objects have no such guarantee.
- Use `Snapshot.withMutableSnapshot` to apply related snapshot writes together. The block must not suspend. Conflicting writes can cause `SnapshotApplyConflictException` if the changes cannot be merged.

```kotlin
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.snapshots.Snapshot

class SelectionState {
    private val rows = mutableStateOf<List<String>>(emptyList())
    private val selected = mutableStateOf<Int?>(null)

    val items: List<String> get() = rows.value
    val selectedIndex: Int? get() = selected.value

    fun replace(newItems: List<String>) {
        val copy = newItems.toList()
        Snapshot.withMutableSnapshot {
            rows.value = copy
            selected.value = if (copy.isEmpty()) null else 0
        }
    }
}
```

---

### 50. How do `remember` keys and `movableContentOf` work?

**Answer:**
- **`remember(key1, key2)`:** Caches the lambda result in the **Slot Table** for the current call site; if any key fails `equals()` compared to the previous composition, the calculation re-runs and updates the slot.
- **`movableContentOf`** can move remembered content between branches of a live composition. Here the same player moves when `isFullscreen` changes. A new `videoUrl` creates a new content lambda. Activity recreation requires separate restoration of playback state.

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
3. **`CompositionLocal`** supplies dependencies used widely across a subtree, such as theme tokens. Keep feature state and event callbacks explicit when callers need to see who owns and updates that state.

---

### 52. What are Plain State Holders and when should you use them?

**Answer:**
A plain state holder coordinates UI behavior such as input, scrolling or expansion. Remember it for the lifetime of its caller. Apply `@Stable` only when all stability guarantees hold. In this example the holder owns transient search state. The injected suspend function performs the actual search.

Assume immutable `SearchResult` values, a main-safe search that reports network failures as `IOException`, and UI-thread calls to `updateQuery`. `initialQuery` seeds the field only. A new edit starts a search. The latest callback is used when a request starts.

```kotlin
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import java.io.IOException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch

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

    var failed by mutableStateOf(false)
        private set

    private var activeRequest: Any? = null
    private var searchJob: Job? = null

    fun updateQuery(newQuery: String) {
        query = newQuery
        activeRequest = null
        searchJob?.cancel()
        searchJob = null
        results = emptyList()
        failed = false
        val term = newQuery.trim()
        isLoading = term.length >= 3
        if (!isLoading) return

        val request = Any()
        activeRequest = request
        searchJob = coroutineScope.launch {
            try {
                delay(300)
                val matches = onSearch(term).toList()
                ensureActive()
                if (activeRequest === request) results = matches
            } catch (e: CancellationException) {
                throw e
            } catch (e: IOException) {
                ensureActive()
                if (activeRequest === request) failed = true
            } finally {
                if (activeRequest === request) {
                    activeRequest = null
                    isLoading = false
                }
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
