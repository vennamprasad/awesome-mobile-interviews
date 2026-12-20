# ⚡ Coroutine Scopes, Context & Dispatchers

## 1. Coroutine Context & Structured Concurrency

Every coroutine runs in a **`CoroutineScope`** backed by a **`CoroutineContext`**—an indexed set of elements combining:
- **`Job` / `SupervisorJob`:** Controls lifecycle, parent-child hierarchy, and cancellation propagation.
- **`CoroutineDispatcher`:** Determines which thread or thread pool executes the coroutine.
- **`CoroutineName`:** Optional debugging name.
- **`CoroutineExceptionHandler`:** Handles uncaught exceptions in root `launch` coroutines.

A parent waits for its children to finish and propagates cancellation downwards. A child failure other than `CancellationException` normally cancels its parent. Supervision isolates failures of direct children.

---

## 2. Coroutine Scopes

### `viewModelScope` (Android)
- The default Android `viewModelScope` uses `SupervisorJob() + Dispatchers.Main.immediate`. Clearing the ViewModel cancels that scope before invoking `onCleared()`.
```kotlin
// ViewModel excerpt. The repository throws IOException for expected network failures.
class MyViewModel(private val repository: UserRepository) : ViewModel() {
    fun load() {
        viewModelScope.launch {
            try {
                val data = repository.fetchData()
                ensureActive()
                _uiState.value = data
            } catch (failure: IOException) {
                ensureActive()
                Log.w("MyViewModel", "Load failed", failure)
            }
        }
    }
}
```

### `lifecycleScope` & `repeatOnLifecycle` (Android)
- `lifecycleScope` is tied to Activity/Fragment `Lifecycle` and cancelled in `ON_DESTROY`.
- For UI Flow collection, pair `lifecycleScope` with `repeatOnLifecycle(Lifecycle.State.STARTED)` so collection stops when the UI goes to the background:
```kotlin
class MyActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        lifecycleScope.launch {
            repeatOnLifecycle(Lifecycle.State.STARTED) {
                viewModel.uiState.collect { render(it) }
            }
        }
    }
}
```

### `runBlocking`
- Bridges blocking and suspending worlds by **blocking the current thread** until all child coroutines finish. Use in `main()` or tests (prefer `runTest` for coroutine tests), **never** on Android's main thread.
```kotlin
fun main() = runBlocking {
    launch(Dispatchers.IO) {
        delay(500L)
        println("IO work on ${Thread.currentThread().name}")
    }
    println("Main thread waits until child finishes")
}
```

### `GlobalScope` (Avoid in App Code)
`GlobalScope` has no parent job. Work can outlive the screen that started it. Prefer a managed scope with a clear cancellation owner.

---

## 3. Dispatchers

| Dispatcher | Threading / Pool | Use Case |
| :--- | :--- | :--- |
| **`Dispatchers.Main`** | Android UI Looper thread | Updating Views / Compose state |
| **`Dispatchers.Main.immediate`** | Executes immediately if already on Main thread | Default for `viewModelScope` and `lifecycleScope` (avoids extra frame dispatch) |
| **`Dispatchers.IO`** | JVM blocking-work parallelism defaults to the larger of 64 and the processor count. Threads are shared with Default. | Blocking file, database or socket calls |
| **`Dispatchers.Default`** | CPU-core-sized pool (min 2 threads) | CPU-bound work (JSON parsing, sorting, bitmap math, diffing) |
| **`Dispatchers.Unconfined`** | Starts in caller thread, resumes in whichever thread the suspending function resumes it on | Specialized framework/testing use only; avoid in production business logic |

---

## 4. `delay()` vs `Thread.sleep()`

- **`delay()`**: Suspends the coroutine without blocking the underlying thread, freeing the thread for other coroutines.
- **`Thread.sleep()`**: Blocks the OS thread completely and is not cooperatively cancellable; calling it on `Dispatchers.Main` causes frame drops and ANRs.

---

## 5. `Job`, Cancellation, and `withTimeout`

```kotlin
suspend fun demoCancellation() = coroutineScope {
    val job = launch {
        repeat(10) { i ->
            println("Tick $i")
            delay(500L)
        }
    }
    delay(1_200L)
    job.cancelAndJoin() // Cancels after ~1.2s and waits for cleanup
}
```

### `withTimeout` / `withTimeoutOrNull`
- `withTimeout(ms)` cancels the block and throws `TimeoutCancellationException` (a subclass of `CancellationException`) if exceeded.
- `withTimeoutOrNull(ms)` returns `null` on its own timeout. Both forms request cooperative cancellation. Catching a local timeout does not itself cancel the surrounding job. External cancellation still propagates.

```kotlin
val result = withTimeoutOrNull(1_300L) {
    api.fetchConfig()
}
```

---

## 6. `async` / `await` Inside `coroutineScope`

Use `coroutineScope` when one child failure should cancel its siblings. Use `supervisorScope` for independent children and handle their failures individually. If an exception escapes the supervisor block, its remaining children are cancelled.

```kotlin
suspend fun loadSummary(): Summary = coroutineScope {
    val user = async { fetchUser() }
    val orders = async { fetchOrders() }
    Summary(user.await(), orders.await())
}
```

---

## Best Practices & Common Pitfalls

1. **Avoid `GlobalScope` and unparented `CoroutineScope(Job())`:** Always tie coroutines to a managed lifecycle scope.
2. **Switch dispatchers inside `suspend` functions:** Repository/data sources should be **main-safe** via `withContext(Dispatchers.IO)` or `withContext(Dispatchers.Default)` rather than forcing callers to remember dispatchers.
3. **Understand exception rules:** A `CoroutineExceptionHandler` can report uncaught failures from root or directly supervised `launch` coroutines. Regular children delegate to their parent. `async` exposes failure through its deferred and may also cancel a regular parent.
4. **Never swallow `CancellationException`:** In `catch (e: Exception)` blocks, always check `if (e is CancellationException) throw e`.
