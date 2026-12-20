## **10. Unit Testing Flows & `StateFlow`**

### **Problem**: Asserting hot/cold stream emissions deterministically without hanging tests

### **1. Using Cash App's Turbine (`flow.test { ... }`)**
Turbine wraps collection in a dedicated test scope and provides `awaitItem()`, `awaitComplete()`, `awaitError()`, and `cancelAndIgnoreRemainingEvents()`:

```kotlin
@OptIn(ExperimentalCoroutinesApi::class)
class SearchViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    @Test
    fun `search emits loading before the delayed result`() = runTest {
        val expected = listOf(SearchResult("Kotlin Coroutines"), SearchResult("Kotlin Flows"))
        val fakeRepository = SearchRepository { expected }
        val viewModel = SearchViewModel(fakeRepository)
        try {
            viewModel.uiState.test {
                assertEquals(SearchUiState.Idle, awaitItem())
                viewModel.onSearchQueryChanged("kotlin")
                runCurrent()
                assertEquals(SearchUiState.Loading, awaitItem())
                advanceTimeBy(300)
                runCurrent()
                val success = awaitItem() as SearchUiState.Success
                assertEquals(expected, success.results)

                cancelAndIgnoreRemainingEvents()
            }
        } finally {
            viewModel.viewModelScope.coroutineContext.job.cancelAndJoin()
        }
    }
}
```

---

### **2. Testing Cold Flows Without Turbine (`toList()`)**

```kotlin
@Test
fun `cold flow emits sequential values with virtual delay`() = runTest {
    val numbers = flow {
        emit(1)
        delay(100)
        emit(2)
        delay(100)
        emit(3)
    }

    assertEquals(listOf(1, 2, 3), numbers.toList())
}
```

---

### **3. Testing `StateFlow` (especially `SharingStarted.WhileSubscribed`) Without Hanging**
A regular child collecting an endless stream can cause a test timeout. Use `backgroundScope` for the subscriber that activates `WhileSubscribed`. Assert the current value after scheduled work runs. A slow collector may skip intermediate states.

```kotlin
@OptIn(ExperimentalCoroutinesApi::class)
@Test
fun `subscribed state reaches the latest value`() = runTest {
    val source = MutableSharedFlow<Int>()
    val state = source.stateIn(backgroundScope, SharingStarted.WhileSubscribed(), 0)
    backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
        state.collect {}
    }
    runCurrent() // Start the upstream subscription before emitting.

    source.emit(1)
    source.emit(2)
    runCurrent()
    assertEquals(2, state.value)
}
```
