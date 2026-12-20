## **1. Flow vs StateFlow vs SharedFlow vs Channel — When to Use What**

Choosing the wrong coroutine stream primitive is one of the most common sources of dropped UI events, duplicate side effects on rotation, and background collection bugs on Android.

---

### **1. `Flow` (Cold Stream)**
- **Use Case:** One-shot asynchronous operations, database queries (`Room`), and network requests.
- **Execution:** Lazy/cold — the `flow { ... }` block executes **from scratch for each collector** and stops when collection cancels or finishes.

```kotlin
class UserRepository(private val api: UserApi) {
    fun getUser(id: String): Flow<User> = flow {
        emit(api.fetchUser(id))
    }
}

// Each independent collector triggers its own execution
viewModelScope.launch { repository.getUser("123").collect { /* call 1 */ } }
viewModelScope.launch { repository.getUser("123").collect { /* call 2 */ } }
```

---

### **2. `StateFlow` (Hot Observable State Holder)**
- **Use Case:** Representing **screen UI state** (`UiState`) as a single source of truth.
- **Behavior:**
  - **Initial value & `replay = 1`:** Always holds a current `.value`; new or re-attaching collectors immediately receive the latest state.
  - **Conflation:** Drops intermediate states if the collector is slower than emissions.
  - **Equality-based deduplication:** Emitting a value structurally equal (`equals()`) to the current `.value` is a no-op.

```kotlin
class UserViewModel(private val repository: UserRepository) : ViewModel() {
    private val _uiState = MutableStateFlow<UserUiState>(UserUiState.Loading)
    val uiState: StateFlow<UserUiState> = _uiState.asStateFlow()

    fun loadUser(id: String) {
        viewModelScope.launch {
            _uiState.value = UserUiState.Loading
            try {
                _uiState.value = UserUiState.Success(repository.fetchUser(id))
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                _uiState.value = UserUiState.Error(e.message ?: "Unknown error")
            }
        }
    }
}

// Lifecycle-aware collection in Views:
lifecycleScope.launch {
    repeatOnLifecycle(Lifecycle.State.STARTED) {
        viewModel.uiState.collect { state -> render(state) }
    }
}
// In Jetpack Compose: val state by viewModel.uiState.collectAsStateWithLifecycle()
```

---

### **3. `SharedFlow` (Hot Multicast Stream)**
- **Use Case:** Broadcasting events or shared hot streams to **zero or more** active collectors (e.g., repository invalidation signals, multi-subscriber telemetry).
- **Behavior:**
  - **No initial value:** Starts empty unless `replay > 0`.
  - **Replay & Buffering:** Configurable `replay`, `extraBufferCapacity`, and `onBufferOverflow` (`SUSPEND`, `DROP_OLDEST`, `DROP_LATEST`).
  - **No equality deduplication:** Re-emitting the same value emits again.
  - **Subscriber absence hazard:** With default `MutableSharedFlow()` (`replay = 0`, `extraBufferCapacity = 0`), any event emitted while **no collector is active** (for instance, when the app is backgrounded under `repeatOnLifecycle(STARTED)` or mid-configuration change) is **silently dropped**.

```kotlin
class EventViewModel : ViewModel() {
    // Warning: events emitted with 0 active collectors are dropped when replay = 0
    private val _events = MutableSharedFlow<UiEvent>(extraBufferCapacity = 1)
    val events = _events.asSharedFlow()

    fun onSubmitSuccess() {
        _events.tryEmit(UiEvent.ShowSavedBanner)
    }
}
```

---

### **4. `Channel` (Hot Point-to-Point Queue)**
- **Use Case:** Coroutine-to-coroutine producer/consumer queues (background work pipelines, actor-style queues, or single-consumer UI effect streams consumed via `receiveAsFlow()`).
- **Behavior:**
  - **1-to-1 delivery:** Each sent element is delivered to **at most one** consumer (unlike `SharedFlow`, which broadcasts to all collectors).
  - **Buffering when no collector is active:** `Channel(Channel.BUFFERED)` (default capacity 64) or `Channel(Channel.UNLIMITED)` queues items until a consumer collects, instead of dropping them immediately when a UI collector is paused.
  - **Capacity Modes:**
    - `RENDEZVOUS` (0): `send()` suspends until `receive()` is ready.
    - `BUFFERED` (default 64): Suspends only when the buffer fills.
    - `CONFLATED` (1, `DROP_OLDEST`): Keeps only the latest unread item.
    - `UNLIMITED`: Unbounded queue (risks OOM if producer outpaces consumer).

```kotlin
class CheckoutViewModel : ViewModel() {
    private val _effects = Channel<CheckoutEffect>(Channel.BUFFERED)
    val effects = _effects.receiveAsFlow()

    fun completeOrder() {
        viewModelScope.launch {
            _effects.send(CheckoutEffect.NavigateToReceipt)
        }
    }
}
```

---

### **5. One-Time Events: Delivery Limitations, Rotation & Process Death**

Be careful not to claim that `SharedFlow` or `Channel` guarantees "exact once-and-only-once UI event delivery" in every Android scenario:

1. **Subscriber absence (`SharedFlow`):** With `replay = 0`, events emitted while the Activity/Fragment is `STOPPED` (backgrounded, permission dialog, or recreating) are lost. Raising `replay >= 1` causes **duplicate replay** on every screen rotation!
2. **`Channel` with `Dispatchers.Main.immediate`:** Collecting a `Channel` inside `repeatOnLifecycle(STARTED)` on `Dispatchers.Main.immediate` prevents losing events while backgrounded (the channel buffers them) and avoids re-delivering already-consumed events on rotation. **However**, if an event is received and dispatched right as the lifecycle transitions or the process is killed before navigation finishes, delivery is not transactional. Multiple simultaneous collectors on `receiveAsFlow()` will also compete for items rather than each receiving every item.
3. **Configuration Changes:** `ViewModel` survives configuration changes, so `StateFlow` immediately re-emits the current state to the recreated UI without re-running work when combined with `SharingStarted.WhileSubscribed(5_000)`.
4. **Process Recreation (Process Death):** **None** of `Flow`, `StateFlow`, `SharedFlow`, or `Channel` survive OS-initiated process death! Persist critical UI state/drafts in `SavedStateHandle` (for small state) or Room/DataStore (for durable state).
5. **Google's Recommended Alternative (Events as State):** Whenever feasible (snackbars, banners, error dialogs, navigation state), model events as properties inside `StateFlow<UiState>` (e.g., `userMessages: List<UserMessage>` with an `onMessageShown(id)` callback). State survives configuration changes, cannot be dropped when no collector is active, and integrates cleanly with Compose.

---

### **Comparison Table**

| Feature | `Flow` | `StateFlow` | `SharedFlow` | `Channel` |
| :--- | :--- | :--- | :--- | :--- |
| **Stream Type** | Cold | Hot | Hot | Hot (Queue) |
| **Initial Value** | No | Required | None (`replay` caches past values) | None |
| **Replay** | N/A (re-executes) | Fixed `replay = 1` | Configurable (`replay >= 0`) | No replay; consumes from buffer |
| **Conflation / Equality** | None by default | Conflated + `equals()` check | Configurable `BufferOverflow` | `CONFLATED` mode drops old; no `equals()` check |
| **Multiple Collectors** | Independent execution per collector | Broadcasts latest state to all | Broadcasts emissions to all | Fan-out: each item goes to 1 consumer |
| **When 0 Collectors** | Does not run | Holds latest `.value` | Drops if `replay = 0` | Buffers up to capacity (then suspends/drops) |
| **Primary Android Use** | Repository / data streams | Screen UI state (`UiState`) | Multi-subscriber hot events | Producer-consumer queues / single-consumer effects |
