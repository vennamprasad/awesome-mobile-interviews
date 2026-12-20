## **10. Real-World Interview Scenarios & Common Bugs**

### **Scenario 1: Parallel Profile Aggregation Without Swallowing Cancellation**

**Question**: Load user profile, posts, and followers concurrently for a screen, preserving structured concurrency and cancellation.

```kotlin
class ProfileViewModel(private val repository: ProfileRepository) : ViewModel() {
    private val _uiState = MutableStateFlow<ProfileUiState>(ProfileUiState.Loading)
    val uiState = _uiState.asStateFlow()

    fun loadProfile(userId: String) {
        viewModelScope.launch {
            _uiState.value = ProfileUiState.Loading
            try {
                coroutineScope {
                    val userDeferred = async { repository.fetchUser(userId) }
                    val postsDeferred = async { repository.fetchPosts(userId) }
                    val followersDeferred = async { repository.fetchFollowers(userId) }

                    _uiState.value = ProfileUiState.Success(
                        user = userDeferred.await(),
                        posts = postsDeferred.await(),
                        followers = followersDeferred.await()
                    )
                }
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                _uiState.value = ProfileUiState.Error(e.message ?: "Unknown error")
            }
        }
    }
}
```

---

### **Scenario 2: Configuration Change vs Process Death**
- **Configuration change (rotation):** `viewModelScope` survives because the `ViewModel` instance is retained in `ViewModelStore`—in-flight coroutines keep running instead of restarting.
- **System-initiated process death:** Both `viewModelScope` and in-memory `StateFlow` are destroyed. Persist minimal recovery inputs (e.g., search query, selected filters, draft ID) in `SavedStateHandle`, and re-trigger loading on recreation.

---

### **Scenario 3: Pull-to-Refresh Race Condition Bug (`cancel()` + `finally`)**

**❌ Common Bug:** Calling `refreshJob?.cancel()` immediately followed by launching a new job creates a race: the cancelled job's `finally { _isRefreshing.value = false }` can execute *after* the new job sets `_isRefreshing.value = true`!

**✅ Safe Fix (`cancelAndJoin()` or Generation Token):**
```kotlin
class FeedViewModel(private val repository: FeedRepository) : ViewModel() {
    private val _isRefreshing = MutableStateFlow(false)
    val isRefreshing = _isRefreshing.asStateFlow()

    private val _feedData = MutableStateFlow<List<FeedItem>>(emptyList())
    val feedData = _feedData.asStateFlow()

    private var refreshJob: Job? = null

    fun refresh() {
        val previousJob = refreshJob
        refreshJob = viewModelScope.launch {
            previousJob?.cancelAndJoin() // Wait until old job's finally finishes
            _isRefreshing.value = true
            try {
                _feedData.value = repository.fetchLatestFeed()
            } finally {
                _isRefreshing.value = false
            }
        }
    }
}
```

---

### **Scenario 4: Debugging Coroutine Leaks & Deadlocks**
1. Enable JVM coroutine debug mode (`-Dkotlinx.coroutines.debug`) in tests to include coroutine names and IDs in thread dumps.
2. Check for blocking calls (`Thread.sleep`, synchronous JDBC/file I/O) on `Dispatchers.Main` or `Dispatchers.Default`.
3. Look for `GlobalScope`, uncancelled `CoroutineScope(Job())` fields in Views/Adapters, or `catch (e: Exception)` blocks that fail to rethrow `CancellationException`.
