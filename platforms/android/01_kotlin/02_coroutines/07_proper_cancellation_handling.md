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
        ensureActive() // Throws CancellationException immediately if job is not active
        processImage(image)
    }
}

// ✅ Checking isActive in a loop when custom cleanup before exiting is needed
suspend fun processWhileActive(queue: ArrayDeque<Item>) = coroutineScope {
    while (isActive && queue.isNotEmpty()) {
        processItem(queue.removeFirst())
    }
}

// ✅ yield() checks cancellation AND gives other coroutines on the dispatcher a turn
suspend fun processLargeList(items: List<Item>) {
    items.forEach { item ->
        yield()
        processItem(item)
    }
}
```

---

### **2. Cleanup on Cancellation (`finally` + `withContext(NonCancellable)`)**

When a coroutine is cancelled, its `Job` enters the *Cancelling* state. Any **suspending** function called directly inside `finally` will immediately throw `CancellationException` and abort unless wrapped in `withContext(NonCancellable)`!

```kotlin
suspend fun downloadFile(url: String): File = withContext(Dispatchers.IO) {
    val tempFile = File.createTempFile("download", ".tmp")
    try {
        performNetworkDownload(url, tempFile)
        tempFile
    } finally {
        // Non-suspending cleanup always runs:
        if (!currentCoroutineContext().isActive && tempFile.exists()) {
            tempFile.delete()
        }
        // If cleanup itself must suspend (e.g., closing a remote session or DB log):
        withContext(NonCancellable) {
            auditLogRepository.recordTransferStopped(url)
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
