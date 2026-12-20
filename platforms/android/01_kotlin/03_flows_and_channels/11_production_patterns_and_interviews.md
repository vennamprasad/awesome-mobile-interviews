## **11. Production Patterns & Staff-Level Interview Scenarios**

### **Pattern 1: Loading States Without Duplicate Collector Leaks**
Calling `repository.getNews().collect { ... }` inside an unguarded `loadNews()` function starts a **brand-new concurrent collector** on every button tap or retry! Cancel the previous job (or drive loading via a `MutableSharedFlow`/`StateFlow` trigger + `flatMapLatest`).

```kotlin
sealed interface UiState<out T> {
    data object Idle : UiState<Nothing>
    data object Loading : UiState<Nothing>
    data class Success<T>(val data: T) : UiState<T>
    data class Error(val message: String) : UiState<Nothing>
}

class NewsViewModel(private val repository: NewsRepository) : ViewModel() {
    private val _newsState = MutableStateFlow<UiState<List<News>>>(UiState.Idle)
    val newsState = _newsState.asStateFlow()

    private var loadJob: Job? = null

    fun loadNews() {
        loadJob?.cancel()
        loadJob = viewModelScope.launch {
            _newsState.value = UiState.Loading
            repository.getNews()
                .catch { e -> _newsState.value = UiState.Error(e.message ?: "Unknown error") }
                .collect { news -> _newsState.value = UiState.Success(news) }
        }
    }
}
```

---

### **Pattern 2: One-Time Navigation / Checkout Events (With Caveats)**
A buffered channel can deliver a transient UI hint to one receiver. Keep authoritative payment status in durable state and reconcile uncertain results before retrying. The excerpt assumes an idempotent repository operation for the current order. A missing UI event does not imply a failed payment.

```kotlin
// This example assumes charge() returns a String order ID or throws IOException.
sealed interface CheckoutEffect {
    data class PaymentSuccess(val orderId: String) : CheckoutEffect
    data object StatusUnknown : CheckoutEffect
}

class CheckoutViewModel(private val paymentRepository: PaymentRepository) : ViewModel() {
    private val _checkoutEffects = Channel<CheckoutEffect>(Channel.BUFFERED)
    val checkoutEffects = _checkoutEffects.receiveAsFlow()

    private var paymentJob: Job? = null

    @androidx.annotation.MainThread
    fun processPayment() {
        if (paymentJob?.isActive == true) return
        paymentJob = viewModelScope.launch {
            val orderId = try {
                paymentRepository.charge()
            } catch (e: IOException) {
                ensureActive()
                _checkoutEffects.send(CheckoutEffect.StatusUnknown)
                return@launch
            }
            _checkoutEffects.send(CheckoutEffect.PaymentSuccess(orderId))
        }
    }
}
```

---

### **Pattern 3: Reactive Form Validation**

```kotlin
// Basic syntax check only. Account verification belongs on the server.
private fun String.isValidEmail() = android.util.Patterns.EMAIL_ADDRESS.matcher(this).matches()

class LoginViewModel : ViewModel() {
    val email = MutableStateFlow("")
    val password = MutableStateFlow("")

    val isLoginEnabled: StateFlow<Boolean> = combine(email, password) { mail, pwd ->
        mail.isValidEmail() && pwd.length >= 8
    }.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = false
    )

    @OptIn(FlowPreview::class)
    val emailError: StateFlow<String?> = email
        .debounce(500)
        .map { if (it.isNotEmpty() && !it.isValidEmail()) "Invalid email" else null }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)
}
```

---

### **Staff-Level Interview Questions & Pitfalls**

1. **Why can `lifecycleScope.launch { flow.collect { ... } }` leak battery or crash?**
   It keeps upstream location/database/WebSocket streams alive while the app is backgrounded (`onStop`). Use `repeatOnLifecycle(Lifecycle.State.STARTED)` (Views) or `collectAsStateWithLifecycle()` (Compose).
2. **Why does `StateFlow` conflate updates, and when does that cause bugs?**
   `StateFlow` only emits when `!old.equals(new)` and drops intermediate values for slow collectors. Never emit transient events (like snackbars) via a `StateFlow<Event?>` without explicit acknowledgment/IDs—if two errors occur before recomposition, or an error is overwritten immediately, one is lost.
3. **Why is `SharingStarted.WhileSubscribed(5_000)` recommended over `Eagerly` or `Lazily`?**
    `WhileSubscribed(5_000)` waits five seconds after the last subscriber leaves. A new subscriber during that window avoids a restart. Other active subscribers can keep the producer running.
