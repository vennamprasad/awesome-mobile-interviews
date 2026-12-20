## **7. Proper Cancellation Handling**

### **Problem**: Coroutines keep doing CPU/IO work after cancellation, or `finally` cleanup skips suspending calls

### **1. Cooperative Cancellation (`ensureActive()`, `isActive`, `yield()`)**

Coroutine cancellation is **cooperative**: a tight CPU loop that never calls a suspending function ignores cancellation unless it checks explicitly.

```kotlin
// ❌ Ignores cancellation
suspend fun processImagesUnsafe(images: List<Bitmap>) {
    images.forEach { image -> processImage(image) }
}

// ✅ Checks cancellation before each step
suspend fun processImages(images: List<Bitmap>) {
    images.forEach { image ->
        currentCoroutineContext().ensureActive()
        processImage(image)
    }
}

// ✅ Checking isActive in a loop when custom cleanup before exiting is needed
suspend fun processWhileActive(queue: ArrayDeque<Item>) = coroutineScope {
    while (isActive && queue.isNotEmpty()) {
        processItem(queue.removeFirst())
    }
}

// yield checks cancellation and gives the dispatcher an opportunity to run other work.
suspend fun processLargeList(items: List<Item>) {
    items.forEach { item ->
        yield()
        processItem(item)
    }
}
```

---

### **2. Cleanup on Cancellation (`finally` + `withContext(NonCancellable)`)**

Cancellation is cooperative. Ordinary cleanup in `finally` can run, but a cancellable suspension may throw. Use a short `withContext(NonCancellable)` block for essential suspending cleanup. Keep ownership of temporary resources until cleanup finishes.

```kotlin
// Illustrative collaborators. consume must finish using the file before returning.
suspend fun withDownload(url: String, consume: suspend (File) -> Unit) = withContext(Dispatchers.IO) {
    val tempFile = File.createTempFile("download", ".tmp")
    try {
        performNetworkDownload(url, tempFile)
        ensureActive()
        consume(tempFile)
    } finally {
        if (!tempFile.delete() && tempFile.exists()) {
            Log.w("Download", "Temporary file cleanup failed")
        }
        withContext(NonCancellable) {
            try {
                withTimeoutOrNull(500L) { auditLogRepository.recordTransferStopped(url) }
                Unit
            } catch (failure: IOException) {
                Log.w("Download", "Audit write failed", failure)
            }
        }
    }
}
```

---

### **3. `invokeOnCompletion` for Non-Blocking Observation**

```kotlin
val job = viewModelScope.launch {
    heavyOperation()
}

job.invokeOnCompletion { cause ->
    when (cause) {
        is CancellationException -> Log.d("Job", "Cancelled: ${cause.message}")
        null -> Log.d("Job", "Completed successfully")
        else -> Log.e("Job", "Failed with exception", cause)
    }
}
```

> **Tip:** `invokeOnCompletion` executes synchronously when the `Job` completes or cancels—keep it lightweight and non-blocking.
