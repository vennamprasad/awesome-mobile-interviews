# 🔄 MVI (Model–View–Intent) Architecture Guide
> **Targeted for Senior & Staff Android Developer Roles**

![MVI](https://img.shields.io/badge/Architecture-MVI-blue?style=for-the-badge)
![Jetpack Compose](https://img.shields.io/badge/Jetpack%20Compose-4285F4?style=for-the-badge&logo=android&logoColor=white)

---

## ✅ What is MVI?

**MVI (Model–View–Intent)** is a Unidirectional Data Flow (UDF) presentation pattern inspired by The Elm Architecture and Redux. It fits **Jetpack Compose** naturally because the entire screen is driven by a **single immutable `ViewState`**, user actions are modeled as explicit **`Intent`s**, and state transitions produce deterministic new states.

```mermaid
flowchart LR
    View["View (Compose)<br/>Renders ViewState"] -->|"Dispatches Intent"| VM["ViewModel / Reducer"]
    VM -->|"Calls Repository / UseCase"| Model["Domain / Data Model"]
    Model -->|"Result"| VM
    VM -->|"Emits Immutable ViewState (StateFlow)"| View
    VM -.->|"One-off Navigation / Effect"| Effect["UiEffect (State or Channel)"]
```

---

## 🧩 Production Kotlin + Compose MVI Example

```kotlin
// 1. Immutable State (Single Source of Truth)
data class LoginUiState(
    val email: String = "",
    val password: String = "",
    val isLoading: Boolean = false,
    val errorMessage: String? = null
) {
    val isSubmitEnabled: Boolean
        get() = email.contains("@") && password.length >= 8 && !isLoading
}

// 2. User Intents (Actions)
sealed interface LoginIntent {
    data class EmailChanged(val value: String) : LoginIntent
    data class PasswordChanged(val value: String) : LoginIntent
    data object SubmitClicked : LoginIntent
    data object ErrorDismissed : LoginIntent
}

// 3. One-off Navigation / Effects
sealed interface LoginEffect {
    data object NavigateHome : LoginEffect
}

// 4. ViewModel with Atomic State Updates
class LoginViewModel(
    private val authRepository: AuthRepository
) : ViewModel() {

    private val _state = MutableStateFlow(LoginUiState())
    val state: StateFlow<LoginUiState> = _state.asStateFlow()

    private val _effects = Channel<LoginEffect>(Channel.BUFFERED)
    val effects = _effects.receiveAsFlow()

    fun onIntent(intent: LoginIntent) {
        when (intent) {
            is LoginIntent.EmailChanged ->
                _state.update { it.copy(email = intent.value, errorMessage = null) }

            is LoginIntent.PasswordChanged ->
                _state.update { it.copy(password = intent.value, errorMessage = null) }

            LoginIntent.ErrorDismissed ->
                _state.update { it.copy(errorMessage = null) }

            LoginIntent.SubmitClicked -> submitLogin()
        }
    }

    private fun submitLogin() {
        val snapshot = _state.value
        if (!snapshot.isSubmitEnabled) return

        viewModelScope.launch {
            _state.update { it.copy(isLoading = true, errorMessage = null) }
            try {
                authRepository.login(snapshot.email, snapshot.password)
                _state.update { it.copy(isLoading = false) }
                _effects.send(LoginEffect.NavigateHome)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                _state.update { it.copy(isLoading = false, errorMessage = e.message ?: "Login failed") }
            }
        }
    }
}
```

### Handling One-Time Side Effects (`UiEffect`)
- **Prefer state-modeled events when possible:** Notice `errorMessage` is stored inside `LoginUiState` and cleared via `LoginIntent.ErrorDismissed`—so it survives rotation and cannot be dropped when no collector is active.
- **For navigation triggers (`NavigateHome`):** Either emit through a `Channel(Channel.BUFFERED)` collected on `Dispatchers.Main.immediate` inside `repeatOnLifecycle(STARTED)`, or model `isAuthenticated: Boolean` as state and navigate from state. *(See [StateFlow vs SharedFlow vs Channel](../../01_kotlin/03_flows_and_channels/02_stateflow_vs_sharedflow_vs_channel.md).)*

---

## ⚖️ Pros, Cons & Comparison

| Pattern | Data Flow | State Model | Best Fit |
| :--- | :--- | :--- | :--- |
| **MVC** | Bidirectional (Activity = Controller) | Mutable | Legacy / small scripts |
| **MVP** | View $\leftrightarrow$ Presenter $\rightarrow$ Model | Mutable | Legacy XML Views |
| **MVVM** | Unidirectional (`StateFlow` + callbacks) | Usually immutable `UiState` or multiple flows | Standard modern Android (XML & Compose) |
| **MVI** | Strict UDF (`Intent` $\rightarrow$ Reducer $\rightarrow$ `State`) | Single immutable `UiState` | Complex interactive Compose screens |

- **Pros:** Deterministic state transitions, no impossible UI combinations (`isLoading && error` can be prevented in one class), easy snapshot unit testing.
- **Cons:** More boilerplate (`Intent` + `State` + `Effect` sealed types) for simple read-only screens; copying large state objects frequently requires care in Compose (rely on Strong Skipping or split sub-states).
