## **8. Error Handling and Retry with Flows**

### **Problem**: Handle upstream errors transparently and retry transient failures with exponential backoff + jitter

### **Exception Transparency & `catch`**
- `Flow.catch { ... }` catches **upstream** exceptions only (operators above `.catch`). It does **not** catch exceptions thrown inside `.collect { ... }` (move collection logic into `.onEach { ... }` before `.catch` if you want `.catch` to handle it).
- `catch` propagates cancellation of the collecting coroutine. An upstream operation can independently throw a `CancellationException` while the collector is active. Decide explicitly how to handle that case.

```kotlin
// Application-specific result model for this excerpt.
sealed interface FetchState<out T> {
    data object Loading : FetchState<Nothing>
    data class Success<T>(val value: T) : FetchState<T>
    data class Error(val message: String) : FetchState<Nothing>
}

class NetworkRepository(private val api: DataApi) {
    fun fetchDataWithRetry(): Flow<FetchState<Data>> = flow<FetchState<Data>> {
        emit(FetchState.Loading)
        val data = api.fetchData()
        emit(FetchState.Success(data))
    }
        .retry(3) { cause ->
            val shouldRetry = cause is IOException
            if (shouldRetry) delay(1_000)
            shouldRetry
        }
        .catch { exception ->
            if (exception is CancellationException) throw exception
            emit(FetchState.Error(exception.message ?: "Unknown error"))
        }

    // Exponential backoff with full jitter using retryWhen
    fun fetchDataWithExponentialBackoff(): Flow<Data> = flow {
        emit(api.fetchData())
    }.retryWithBackoff()
}
```

### **Reusable Exponential Backoff + Jitter Operator**

```kotlin
fun <T> Flow<T>.retryWithBackoff(
    maxRetries: Int = 3,
    initialDelayMs: Long = 1_000L,
    maxDelayMs: Long = 10_000L,
    factor: Double = 2.0,
    shouldRetry: (Throwable) -> Boolean = { it is IOException }
): Flow<T> = retryWhen { cause, attempt ->
    if (cause !is CancellationException && attempt < maxRetries && shouldRetry(cause)) {
        require(initialDelayMs in 0L..maxDelayMs && maxDelayMs < Long.MAX_VALUE)
        require(factor.isFinite() && factor >= 1.0)
        val expDelay = (initialDelayMs * factor.pow(attempt.toInt()))
            .toLong().coerceAtMost(maxDelayMs)
        val jitteredDelay = Random.nextLong(from = 0L, until = expDelay + 1L)
        delay(jitteredDelay)
        true
    } else {
        false
    }
}
```
