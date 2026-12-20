## **5. Network Retry Logic with Exponential Backoff & Jitter**

### **Problem**: Transient network failures require smart retries without causing thundering-herd spikes or swallowing cancellation

### **Production Retry Helper (Exponential Backoff + Full Jitter + Timeout)**

```kotlin
suspend fun <T> retryWithExponentialBackoff(
    times: Int = 3,
    initialDelayMs: Long = 1_000L,
    maxDelayMs: Long = 10_000L,
    factor: Double = 2.0,
    shouldRetry: (Throwable) -> Boolean = { it is IOException },
    block: suspend () -> T
): T {
    require(times >= 1) { "times must be at least 1" }
    var currentDelay = initialDelayMs

    repeat(times - 1) { attempt ->
        try {
            return block()
        } catch (e: CancellationException) {
            throw e // Never retry or swallow coroutine cancellation
        } catch (e: Throwable) {
            if (!shouldRetry(e)) throw e
            // Full jitter spreads retry storms across clients
            val jitterDelay = Random.nextLong(from = 0L, until = currentDelay + 1L)
            Log.w("Retry", "Attempt ${attempt + 1} failed; retrying in ${jitterDelay}ms", e)
            delay(jitterDelay)
            currentDelay = (currentDelay * factor).toLong().coerceAtMost(maxDelayMs)
        }
    }

    return block() // Final attempt: let any failure propagate cleanly
}
```

### **Applying Timeout & Selective HTTP Retry**

```kotlin
suspend fun fetchUserSafe(userId: String): User =
    withTimeout(15_000L) {
        retryWithExponentialBackoff(
            times = 3,
            shouldRetry = { error ->
                error is IOException ||
                    (error as? HttpException)?.code() in setOf(408, 429, 500, 502, 503, 504)
            }
        ) {
            api.fetchUser(userId)
        }
    }
```

> [!NOTE]
> **Why `withTimeout` outside `retryWithExponentialBackoff`?**
> Wrapping `withTimeout` around the whole retry helper enforces a total latency budget across all retries, and because `TimeoutCancellationException` extends `CancellationException`, it propagates out immediately without triggering extra retries. (Avoid retrying non-idempotent `POST` requests unless the backend supports an idempotency key.)
