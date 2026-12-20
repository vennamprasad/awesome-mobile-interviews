## **3. Error Handling & Supervision**

### **Problem**: Preventing uncaught coroutine failures from crashing the app or silently breaking cancellation

### **1. `try/catch` and `CancellationException` Trap**

In Kotlin Coroutines, `CancellationException` extends `IllegalStateException` (which extends `Exception`). **Catching `Exception` without rethrowing `CancellationException` breaks structured concurrency** because the coroutine ignores cancellation and keeps executing.

```kotlin
viewModelScope.launch {
    try {
        val data = repository.fetchData()
        _uiState.value = UiState.Success(data)
    } catch (e: CancellationException) {
        throw e // Mandatory: preserve cooperative cancellation
    } catch (e: IOException) {
        _uiState.value = UiState.Error("Network error")
    } catch (e: Exception) {
        _uiState.value = UiState.Error(e.message ?: "Unknown error")
    }
}
```

---

### **2. `Job` vs `SupervisorJob`**

| Feature | `Job` | `SupervisorJob` |
| :--- | :--- | :--- |
| **Child failure propagation** | Cancels parent and all sibling coroutines | Isolated — failed child does **not** cancel parent or siblings |
| **Parent cancellation** | Cancels all children | Still cancels all children downward |
| **Android Usage** | Default in `coroutineScope` | Used by `viewModelScope`, `lifecycleScope`, and app-wide scopes |

> [!CAUTION]
> **The `launch(SupervisorJob())` Anti-Pattern:**
> Writing `scope.launch(SupervisorJob()) { launch { ... }; launch { ... } }` **replaces the parent-child link** to `scope` with a brand-new root `SupervisorJob`, breaking structured concurrency—if `scope` is cancelled, the child keeps running! Instead, create the scope with `CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)` or use `supervisorScope { ... }`.

---

### **3. `coroutineScope` vs `supervisorScope`**

- **`coroutineScope`**: If one child fails, all sibling children are cancelled and the scope rethrows.
- **`supervisorScope`**: A child's failure does not cancel sibling children. **Important:** calling `deferred.await()` on a failed `async` child still throws that child's exception at the `await()` call site, so wrap `await()` (or `runCatching`) appropriately.

```kotlin
suspend fun loadDashboard(): Dashboard = supervisorScope {
    val newsDeferred = async { fetchNews() }
    val weatherDeferred = async { fetchWeather() }
    val stocksDeferred = async { fetchStocks() }

    val news = runCatchingExceptCancellation { newsDeferred.await() }.getOrDefault(emptyList())
    val weather = runCatchingExceptCancellation { weatherDeferred.await() }.getOrNull()
    val stocks = runCatchingExceptCancellation { stocksDeferred.await() }.getOrDefault(emptyList())

    Dashboard(news = news, weather = weather, stocks = stocks)
}

private inline fun <T> runCatchingExceptCancellation(block: () -> T): Result<T> =
    try {
        Result.success(block())
    } catch (e: CancellationException) {
        throw e
    } catch (e: Throwable) {
        Result.failure(e)
    }
```

---

### **4. `CoroutineExceptionHandler` (CEH) Rules**

`CoroutineExceptionHandler` is a last-resort handler for uncaught exceptions:
1. It **only** fires on **root `launch` coroutines** (or children of a `SupervisorJob` root). Putting a CEH on a nested child `launch` inside a regular `Job` or `coroutineScope` does nothing—exceptions always propagate to the parent first.
2. It **does not** handle exceptions from `async` (exceptions in `async` are stored in the `Deferred` and thrown on `await()`, or propagated via `Job` in non-supervisor scopes).

```kotlin
class MyViewModel(private val repository: DataRepository) : ViewModel() {
    private val exceptionHandler = CoroutineExceptionHandler { _, throwable ->
        logErrorToAnalytics(throwable)
        _errorState.value = throwable.message
    }

    fun loadData() {
        // Works because viewModelScope uses SupervisorJob, making this launch a supervised root
        viewModelScope.launch(exceptionHandler) {
            _uiState.value = repository.fetchData()
        }
    }
}
```
