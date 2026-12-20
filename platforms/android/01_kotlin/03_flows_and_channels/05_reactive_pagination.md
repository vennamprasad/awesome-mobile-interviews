## **5. Reactive Pagination with Flows**

### **Problem**: Load pages incrementally without duplicate page requests, `refresh()` races, or wiping existing items on error

### **Safe Cursor / Page Pagination in `ViewModel`**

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
                nextCursor = page.nextCursor
                val existing = (current as? PagingUiState.Content)?.items.orEmpty()
                _feedState.value = PagingUiState.Content(
                    items = existing + page.items,
                    hasMore = page.nextCursor != null
                )
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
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

    fun refresh() {
        val oldJob = pagingJob
        isFetching = true
        pagingJob = viewModelScope.launch {
            val previousContent = _feedState.value as? PagingUiState.Content
            try {
                oldJob?.cancelAndJoin() // Cancel in-flight page load before resetting cursor
                isFetching = true
                if (previousContent != null) {
                    _feedState.value = previousContent.copy(isRefreshing = true, paginationError = null)
                }
                val page = api.fetchItems(cursor = null, limit = 20)
                nextCursor = page.nextCursor
                _feedState.value = PagingUiState.Content(
                    items = page.items,
                    hasMore = page.nextCursor != null
                )
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                _feedState.value = if (previousContent != null) {
                    previousContent.copy(
                        isRefreshing = false,
                        paginationError = e.message ?: "Refresh failed"
                    )
                } else {
                    PagingUiState.FullScreenError(e.message ?: "Refresh failed")
                }
            } finally {
                isFetching = false
            }
        }
    }
}
```

### **Using Jetpack `PagingSource` (Recommended for Large Offline-First Lists)**
For production lists backed by Room + network, use Jetpack **Paging 3** (`PagingSource` + `RemoteMediator`) and cache in `viewModelScope`:

```kotlin
val pagingDataFlow: Flow<PagingData<Item>> = Pager(
    config = PagingConfig(pageSize = 20, prefetchDistance = 5),
    pagingSourceFactory = { itemDao.pagingSource() }
).flow.cachedIn(viewModelScope)
```
