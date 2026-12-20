## **9. Performance Optimizations & Thread Pool Tuning**

### **1. Choosing `Dispatchers.Default` vs `Dispatchers.IO` & Avoiding Starvation**

- **`Dispatchers.Default`** is sized to the number of CPU cores (minimum 2). **Never run blocking I/O** (`Thread.sleep`, synchronous file/socket reads, `CountDownLatch.await`) on `Dispatchers.Default`, or you will starve CPU-bound coroutines across the entire app.
- **`Dispatchers.IO`** shares underlying OS threads with `Dispatchers.Default` (`kotlinx.coroutines` elasticity expands up to 64 threads or CPU count, whichever is larger) so switching `withContext(Dispatchers.IO)` from `Default` avoids unnecessary thread hops when threads are free.
- **Limiting noisy subsystems:** Use `Dispatchers.IO.limitedParallelism(4)` to cap an image decoder or database worker pool without creating a brand-new `ExecutorService` or exhausting the shared 64-thread IO budget.

---

### **2. Limiting Concurrent Work with `Semaphore`**

```kotlin
suspend fun downloadImages(urls: List<String>) {
    val semaphore = Semaphore(permits = 3) // Max 3 concurrent downloads

    coroutineScope {
        urls.map { url ->
            async {
                semaphore.withPermit {
                    downloadImage(url)
                }
            }
        }.awaitAll()
    }
}
```

---

### **3. Safe Batch Processing with Bounded `Channel` + `select`**

Avoid `Channel.UNLIMITED` (which risks `OutOfMemoryError` if producers outpace consumers) and avoid deprecated `onReceive` / `isClosedForReceive` inside `select` (use `onReceiveCatching` and `Duration`-based `onTimeout` so closing the channel flushes any partial batch cleanly without throwing `ClosedReceiveChannelException`).

```kotlin
@OptIn(ExperimentalCoroutinesApi::class)
fun CoroutineScope.batchProcessor(
    batchSize: Int = 10,
    flushInterval: Duration = 1.seconds,
    onBatch: suspend (List<Item>) -> Unit
): SendChannel<Item> = Channel<Item>(capacity = 256).also { channel ->
    launch {
        val batch = mutableListOf<Item>()
        var open = true

        try {
            while (open) {
                select<Unit> {
                    channel.onReceiveCatching { result ->
                        val item = result.getOrNull()
                        if (item != null) {
                            batch.add(item)
                            if (batch.size >= batchSize) {
                                onBatch(batch.toList())
                                batch.clear()
                            }
                        } else {
                            open = false // Channel closed: flush remaining items unless failed
                            result.exceptionOrNull()?.let { throw it }
                        }
                    }

                    onTimeout(flushInterval) {
                        if (batch.isNotEmpty()) {
                            onBatch(batch.toList())
                            batch.clear()
                        }
                    }
                }
            }

            if (batch.isNotEmpty()) {
                onBatch(batch.toList())
            }
        } finally {
            // Cancel channel on failure/cancellation so producers don't suspend forever on a full buffer
            channel.cancel()
        }
    }
}
```
