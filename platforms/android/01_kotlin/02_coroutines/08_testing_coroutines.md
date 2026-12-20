## **8. Unit Testing Coroutines**

### **Problem**: Testing async code deterministically without real `Thread.sleep` waits or `Dispatchers.Main` crashes on the JVM

### **1. `StandardTestDispatcher` vs `UnconfinedTestDispatcher`**

| Dispatcher | Execution Timing | Best Used For |
| :--- | :--- | :--- |
| **`StandardTestDispatcher`** (default in `runTest`) | Queues coroutines on the `TestScheduler`; requires `runCurrent()`, `advanceTimeBy()`, or `advanceUntilIdle()` | Verifying intermediate states (`Loading` -> `Success`), timeouts, and race-free ordering |
| **`UnconfinedTestDispatcher`** | Runs eagerly until the first suspension point | Simple tests where intermediate states are not inspected, or collecting `StateFlow` in `backgroundScope` |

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
@OptIn(ExperimentalCoroutinesApi::class)
class MyViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule() // Uses StandardTestDispatcher

    @Test
    fun `loadUser emits Loading then Success`() = runTest {
        val viewModel = MyViewModel(fakeRepository)

        viewModel.loadUser()
        runCurrent() // Execute queued start of coroutine up to first suspension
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
        // Virtual time advanced instantaneously without waiting 3+ real seconds
    }
}
```

### **4. Inject Dispatchers & Use `backgroundScope` for Infinite Flows**
- **Dispatcher injection caveat:** `runTest` only skips delays on dispatchers sharing its `TestCoroutineScheduler`. If production code hardcodes `withContext(Dispatchers.IO)` instead of accepting an injected `CoroutineDispatcher`, real thread-pool execution can introduce flakiness or skip virtual time.
- **`backgroundScope`:** For long-running coroutines that never complete on their own (such as `StateFlow` collectors), launch them in `backgroundScope` inside `runTest` so `runTest` cancels them automatically when the test finishes instead of hanging for 10 seconds.
