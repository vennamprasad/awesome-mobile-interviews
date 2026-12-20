## **5. Reactive Pagination with Flows**

### **Problem**: Load pages incrementally without duplicate page requests, `refresh()` races, or wiping existing items on error

### **Cursor pagination in a ViewModel**

This excerpt confines all entry points to Main. Refresh supersedes a page load. While a refresh is active, additional refresh taps are ignored. The API returns a nullable next cursor.

```kotlin
sealed interface PagingUiState<out T> {
    data object Initial : PagingUiState<Nothing>
    data class Content<T>(
        val items: List<T>,
        val isLoadingMore: Boolean = false,
        val isRefreshing: Boolean = false,
        val hasMore: Boolean = true,
        val paginationError: String? = null
    ) : PagingUiState<T>
    data class FullScreenError(val message: String) : PagingUiState<Nothing>
}

class FeedViewModel(private val api: FeedApi) : ViewModel() {
    private val _feedState = MutableStateFlow<PagingUiState<Item>>(PagingUiState.Initial)
    val feedState = _feedState.asStateFlow()

    private var nextCursor: String? = null
    private var pagingJob: Job? = null
    private var isFetching = false

    @androidx.annotation.MainThread
    fun loadNextPage() {
        if (isFetching || pagingJob?.isActive == true) return
        val current = _feedState.value
        if (current is PagingUiState.Content && !current.hasMore) return

        isFetching = true
        pagingJob = viewModelScope.launch {
            try {
                if (current is PagingUiState.Content) {
                    _feedState.value = current.copy(isLoadingMore = true, paginationError = null)
                }
                val page = api.fetchItems(cursor = nextCursor, limit = 20)
                ensureActive()
                nextCursor = page.nextCursor
                val existing = (current as? PagingUiState.Content)?.items.orEmpty()
                _feedState.value = PagingUiState.Content(
                    items = existing + page.items,
                    hasMore = page.nextCursor != null
                )
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                ensureActive()
                if (current is PagingUiState.Content) {
                    _feedState.value = current.copy(
                        isLoadingMore = false,
                        paginationError = e.message ?: "Failed to load more"
                    )
                } else {
                    _feedState.value = PagingUiState.FullScreenError(e.message ?: "Load failed")
                }
            } finally {
                isFetching = false
            }
        }
    }

    private var refreshing = false

    @androidx.annotation.MainThread
    fun refresh() {
        if (refreshing) return
        refreshing = true
        val oldJob = pagingJob
        isFetching = true
        pagingJob = viewModelScope.launch {
            val previousContent = (_feedState.value as? PagingUiState.Content<Item>)
                ?.copy(isLoadingMore = false, isRefreshing = false)
            try {
                oldJob?.cancelAndJoin() // Cancel in-flight page load before resetting cursor
                isFetching = true
                if (previousContent != null) {
                    _feedState.value = previousContent.copy(isRefreshing = true, paginationError = null)
                }
                val page = api.fetchItems(cursor = null, limit = 20)
                ensureActive()
                nextCursor = page.nextCursor
                _feedState.value = PagingUiState.Content(
                    items = page.items,
                    hasMore = page.nextCursor != null
                )
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                ensureActive()
                _feedState.value = if (previousContent != null) {
                    previousContent.copy(
                        isRefreshing = false,
                        paginationError = e.message ?: "Refresh failed"
                    )
                } else {
                    PagingUiState.FullScreenError(e.message ?: "Refresh failed")
                }
            } finally {
                refreshing = false
                isFetching = false
            }
        }
    }
}
```

### **Using Jetpack `PagingSource` (Recommended for Large Offline-First Lists)**
For Room plus network, supply a configured `RemoteMediator<Int, Item>` and a DAO that returns `PagingSource<Int, Item>`. Cache the resulting flow in the ViewModel.

```kotlin
@OptIn(androidx.paging.ExperimentalPagingApi::class)
val pagingDataFlow: Flow<PagingData<Item>> = Pager(
    config = PagingConfig(pageSize = 20, prefetchDistance = 5),
    remoteMediator = itemRemoteMediator,
    pagingSourceFactory = { itemDao.pagingSource() }
).flow.cachedIn(viewModelScope)
```
