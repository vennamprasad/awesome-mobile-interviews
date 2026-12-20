## **8. Unit Testing Coroutines**

### **Problem**: Testing async code deterministically without real `Thread.sleep` waits or `Dispatchers.Main` crashes on the JVM

### **1. `StandardTestDispatcher` vs `UnconfinedTestDispatcher`**

| Dispatcher | Execution Timing | Best Used For |
| :--- | :--- | :--- |
| **`StandardTestDispatcher`** (default in `runTest`) | Queues coroutines on the `TestScheduler`; requires `runCurrent()`, `advanceTimeBy()`, or `advanceUntilIdle()` | Verifying intermediate states (`Loading` -> `Success`), timeouts, and race-free ordering |
| **`UnconfinedTestDispatcher`** | Eagerly enters top-level child coroutines in `runTest`. Queued execution order is unspecified. | Starting a background collector without relying on ordering |

---

### **2. Swapping `Dispatchers.Main` with a JUnit `MainDispatcherRule`**

```kotlin
@OptIn(ExperimentalCoroutinesApi::class)
class MainDispatcherRule(
    val testDispatcher: TestDispatcher = StandardTestDispatcher()
) : TestWatcher() {
    override fun starting(description: Description) {
        Dispatchers.setMain(testDispatcher)
    }

    override fun finished(description: Description) {
        Dispatchers.resetMain()
    }
}
```

---

### **3. Deterministic ViewModel & Virtual Time Testing**

```kotlin
// Fixture assumptions: fakeRepository suspends with delay(100) on the test scheduler.
// The sample ViewModel starts only finite work and retains no Main jobs after completion.
@OptIn(ExperimentalCoroutinesApi::class)
class MyViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule() // Uses StandardTestDispatcher

    @Test
    fun `loadUser emits Loading then Success`() = runTest {
        val viewModel = MyViewModel(fakeRepository)

        viewModel.loadUser()
        runCurrent() // Drain tasks at the current virtual time before the delayed result.
        assertEquals(UserState.Loading, viewModel.uiState.value)

        advanceUntilIdle() // Run all pending virtual delays and coroutines
        assertEquals(UserState.Success, viewModel.uiState.value)
    }

    @Test
    fun `test retry logic skips real delay using virtual time`() = runTest {
        var attempts = 0
        val result = retryWithExponentialBackoff(times = 3, initialDelayMs = 1_000L) {
            attempts++
            if (attempts < 3) throw IOException("Transient failure")
            "Success"
        }

        assertEquals("Success", result)
        assertEquals(3, attempts)
        // The shared test scheduler skips both randomized delays.
    }
}
```

### **4. Inject Dispatchers & Use `backgroundScope` for Infinite Flows**
- **Dispatcher injection caveat:** `runTest` only skips delays on dispatchers sharing its `TestCoroutineScheduler`. If production code hardcodes `withContext(Dispatchers.IO)` instead of accepting an injected `CoroutineDispatcher`, real thread-pool execution can introduce flakiness or skip virtual time.
- **`backgroundScope`:** Launch long-lived collectors here so `runTest` cancels them at teardown. An unfinished regular child can cause a timeout (60 seconds by default in the current API).
