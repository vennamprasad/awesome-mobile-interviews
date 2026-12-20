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
    fun `search flow emits Idle then Success`() = runTest {
        val viewModel = SearchViewModel(fakeRepository)

        viewModel.uiState.test {
            assertEquals(SearchUiState.Idle, awaitItem())

            viewModel.onSearchQueryChanged("kotlin")
            // Advance virtual time past 300ms debounce when using StandardTestDispatcher
            advanceTimeBy(301)

            assertEquals(SearchUiState.Loading, awaitItem())
            val success = awaitItem() as SearchUiState.Success
            assertEquals(listOf("Kotlin Coroutines", "Kotlin Flows"), success.results)

            cancelAndIgnoreRemainingEvents()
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
If you launch `viewModel.uiState.collect { ... }` in `runTest`'s main scope, `runTest` waits forever because `StateFlow` never completes! Use **`backgroundScope.launch(UnconfinedTestDispatcher(testScheduler))`** so the collector starts immediately, activates `WhileSubscribed`, records every emission, and is automatically cancelled when the test finishes:

```kotlin
@OptIn(ExperimentalCoroutinesApi::class)
@Test
fun `StateFlow records Loading and Success states`() = runTest {
    Dispatchers.setMain(UnconfinedTestDispatcher(testScheduler))
    try {
        val viewModel = MyViewModel(fakeRepository)
        val states = mutableListOf<UiState>()

        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            viewModel.uiState.toList(states)
        }

        viewModel.loadData()
        assertEquals(listOf(UiState.Idle, UiState.Loading, UiState.Success), states)
    } finally {
        Dispatchers.resetMain()
    }
}
```
