# 🏗️ MVVM Architecture Interview Guide
> **Targeted for Mid – Senior Android Developer Roles**

![MVVM](https://img.shields.io/badge/Architecture-MVVM-blue?style=for-the-badge)
![Android](https://img.shields.io/badge/Android-3DDC84?style=for-the-badge&logo=android&logoColor=white)

---

## ✅ What is MVVM?

**MVVM (Model–View–ViewModel)** separates UI rendering (**View**: Compose or Activity/Fragment), presentation state & logic (**ViewModel**), and data/business operations (**Model**: Repositories/UseCases/Room/APIs). In modern Android, MVVM follows **Unidirectional Data Flow (UDF)**: state flows down via `StateFlow`, and user events flow up as method calls on `ViewModel`.

---

## 🔄 MVVM Unidirectional Flow

```mermaid
flowchart TD
    V["View (Compose / XML)<br/>Collects StateFlow (collectAsStateWithLifecycle)"] -->|"1. Calls viewModel.onSearch(query)"| VM["ViewModel<br/>Survives Config Changes"]
    VM -->|"2. Queries Repository / UseCase"| M["Model (Repository / Room / API)"]
    M -->|"3. Returns Data / Flow"| VM
    VM -->|"4. Updates MutableStateFlow"| V
```

---

## 🛠️ Modern MVVM Example (Kotlin + `StateFlow` + `SavedStateHandle`)

```kotlin
sealed interface SearchUiState {
    data object Idle : SearchUiState
    data object Loading : SearchUiState
    data class Success(val items: List<String>) : SearchUiState
    data class Error(val message: String) : SearchUiState
}

class SearchViewModel(
    private val repository: SearchRepository,
    private val savedStateHandle: SavedStateHandle
) : ViewModel() {

    private val _uiState = MutableStateFlow<SearchUiState>(SearchUiState.Idle)
    val uiState: StateFlow<SearchUiState> = _uiState.asStateFlow()

    private var searchJob: Job? = null

    init {
        // Restore active query across OS-initiated process death
        savedStateHandle.get<String>("last_query")
            ?.takeIf { it.isNotBlank() }
            ?.let(::onSearch)
    }

    fun onSearch(query: String) {
        savedStateHandle["last_query"] = query
        searchJob?.cancel()
        if (query.isBlank()) {
            _uiState.value = SearchUiState.Idle
            return
        }
        searchJob = viewModelScope.launch {
            _uiState.value = SearchUiState.Loading
            try {
                val results = repository.search(query)
                _uiState.value = SearchUiState.Success(results)
            } catch (e: CancellationException) {
                throw e // Preserve structured cancellation
            } catch (e: Exception) {
                _uiState.value = SearchUiState.Error(e.message ?: "Unknown error")
            }
        }
    }
}
```

### Key Production Rules
- **Lifecycle-aware collection:** Collect `uiState` with **`collectAsStateWithLifecycle()`** (Compose) or `repeatOnLifecycle(Lifecycle.State.STARTED)` (Views).
- **Process death recovery:** `ViewModel` survives **configuration changes** only; pair with **`SavedStateHandle`** for small recovery keys (like `last_query`) across OS process death.
- **Keep ViewModels UI-toolkit-free:** Never hold `Context`, `Activity`, or `View` references inside `ViewModel` to avoid memory leaks and keep JVM unit testing fast.

---

## 🔄 Comparison Summary

| Pattern | Data Flow | Lifecycle-Aware | State Type | Best Fit |
| :--- | :--- | :---: | :--- | :--- |
| **MVC** | Bidirectional | ❌ | Mutable | Legacy / small scripts |
| **MVP** | View $\leftrightarrow$ Presenter $\rightarrow$ Model | ❌ | Mutable | Legacy XML Views |
| **MVVM** | Unidirectional (`StateFlow` + callbacks) | ✅ | Immutable `UiState` (or `LiveData` in legacy XML) | Modern Android (Compose & XML) |
| **MVI** | Strict UDF (`Intent` $\rightarrow$ Reducer $\rightarrow$ `State`) | ✅ | Single immutable `ViewState` | Complex stateful Compose screens |
