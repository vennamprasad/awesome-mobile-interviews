## **6. Offline-First Architecture (Network + Cache Pattern)**

### **Problem**: Emit cached database state immediately, show loading while syncing, and preserve error states if refresh fails

> [!NOTE]
> Avoid piping `flow { emit(Loading); ... }.flatMapLatest { dao.observe().map { Success(it) } }`—that immediately replaces `Resource.Loading` and `Resource.Error` with `Resource.Success`! Use `emitAll(...)` inside the `flow` builder instead.

```kotlin
sealed interface Resource<out T> {
    data class Loading<T>(val data: T? = null) : Resource<T>
    data class Success<T>(val data: T) : Resource<T>
    data class Error<T>(val message: String, val data: T? = null) : Resource<T>
}

class ArticleRepository(
    private val api: ArticleApi,
    private val dao: ArticleDao
) {
    // Single source of truth: Room Flow drives updates after network sync
    fun observeArticle(id: String): Flow<Resource<Article>> = flow {
        val cached = dao.getArticle(id)
        emit(Resource.Loading(data = cached))

        val refreshError = try {
            val fresh = api.fetchArticle(id)
            dao.insertArticle(fresh)
            null
        } catch (e: IOException) {
            currentCoroutineContext().ensureActive()
            e
        }

        dao.observeArticle(id).collect { current ->
            when {
                refreshError != null -> emit(Resource.Error("Refresh failed", current))
                current == null -> emit(Resource.Error<Article>("Article unavailable"))
                else -> emit(Resource.Success(current))
            }
        }
    }
}
```

### **Collecting in `ViewModel` Safely (No `!!`)**

```kotlin
class ArticleViewModel(private val repository: ArticleRepository) : ViewModel() {
    private val _uiState = MutableStateFlow<ArticleUiState>(ArticleUiState.Loading())
    val uiState = _uiState.asStateFlow()

    private var observeJob: Job? = null

    @androidx.annotation.MainThread
    fun loadArticle(id: String) {
        observeJob?.cancel()
        observeJob = viewModelScope.launch {
            repository.observeArticle(id).catch { error ->
                if (error is CancellationException) throw error
                emit(Resource.Error<Article>("Unable to observe article"))
            }.collect { resource ->
                currentCoroutineContext().ensureActive()
                _uiState.value = when (resource) {
                    is Resource.Loading -> ArticleUiState.Loading(cached = resource.data)
                    is Resource.Success -> ArticleUiState.Success(article = resource.data)
                    is Resource.Error -> ArticleUiState.Error(
                        message = resource.message,
                        cached = resource.data
                    )
                }
            }
        }
    }
}
```
