## **9. Performance Optimizations & Thread Pool Tuning**

### **1. Choosing `Dispatchers.Default` vs `Dispatchers.IO` & Avoiding Starvation**

- **`Dispatchers.Default`** is sized to the number of CPU cores (minimum 2). **Never run blocking I/O** (`Thread.sleep`, synchronous file/socket reads, `CountDownLatch.await`) on `Dispatchers.Default`, or you will starve CPU-bound coroutines across the entire app.
- On the JVM, `Dispatchers.IO` shares threads with Default. Its default blocking parallelism is the larger of 64 and the processor count.
- Reuse a `Dispatchers.IO.limitedParallelism(4)` view for a blocking subsystem. Its cap applies to that view and is independent of IO’s base parallelism limit. Use Default for CPU-heavy decoding.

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

Use a bounded channel to suspend senders under pressure. `onReceiveCatching` lets the consumer distinguish normal closure from failure. Each `select` below starts a new idle timeout. Continuous arrivals can defer the timer until a full batch is ready.

```kotlin
@OptIn(ExperimentalCoroutinesApi::class)
fun CoroutineScope.batchProcessor(
    batchSize: Int = 10,
    flushInterval: Duration = 1.seconds,
    onBatch: suspend (List<Item>) -> Unit
): SendChannel<Item> = Channel<Item>(capacity = 256).also { channel ->
    require(batchSize > 0 && flushInterval > Duration.ZERO)
    val worker = launch {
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
            batch.clear() // Discard unfinished work on failure or cancellation.
        }
    }
    worker.invokeOnCompletion { channel.cancel() }
}
```
