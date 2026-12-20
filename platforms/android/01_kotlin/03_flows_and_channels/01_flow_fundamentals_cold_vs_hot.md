# 🌊 Kotlin Flow Fundamentals: Cold Streams, Hot Streams & Flow Builders

> **Mastering reactive asynchronous streams in Kotlin: Cold Flows, Hot State, Backpressure, Exception Transparency, and Android Lifecycle Safety.**

---

## 📌 Executive Summary

Kotlin Flow models asynchronous streams. By default, operators run sequentially in the collecting coroutine. Suspension can slow the producer when the collector is busy. Blocking work still occupies a thread.

---

## ❄️ Cold Streams vs. 🔥 Hot Streams

Understanding the difference between Cold and Hot streams is the single most tested concept in Kotlin concurrency interviews:

```
Cold Flow (Lazy / On-Demand):
[ Producer: flow { ... } ]
            │
(No code runs yet!)
            │
            ▼
[ Consumer 1 calls .collect() ] ──> Starts execution from beginning for Consumer 1
[ Consumer 2 calls .collect() ] ──> Starts independent execution for Consumer 2

Hot Flow (StateFlow / SharedFlow):
[ Shared instance ] ──> (Production depends on the sharing policy)
                       │
       ┌───────────────┴───────────────┐
       ▼                               ▼
[ Subscriber 1 ]               [ Subscriber 2 ]
(Receives broadcast deltas)     (Receives broadcast deltas)
```

| Dimension | Cold example (`flow { ... }`) | Hot Flow (`StateFlow<T>`, `SharedFlow<T>`) |
| :--- | :--- | :--- |
| **Execution Trigger** | Starts per collection. | The shared instance exists independently. `WhileSubscribed` can stop and restart upstream work. |
| **State Storage** | Operators can maintain per-collection state. | `StateFlow` stores the latest value. `SharedFlow` can cache recent emissions. |
| **Multiple Collectors** | Separate executions. | Collectors can process shared updates at different speeds. |
| **Unicast vs Multicast** | Unicast (1 producer to 1 consumer). | Multicast (1 producer to many consumers). |
| **Typical Use Case** | Room Database queries, Network polling requests, File reading. | UI ViewState in ViewModel, One-off Navigation / Snackbar events. |

---

## 🛠️ Flow Builders & Creation Patterns

### 1. `flow { ... }` (Standard Builder)
```kotlin
fun fetchStockPrices(symbol: String): Flow<Double> = flow {
    while (true) {
        val price = api.getLatestPrice(symbol) // Suspending network call
        emit(price)                            // Emits value to collector
        delay(2000)                            // Non-blocking delay
    }
}
```

### 2. `flowOf(...)` and `.asFlow()`
```kotlin
val staticNumbersFlow = flowOf(1, 2, 3, 4, 5)

val listFlow = listOf("Apple", "Banana", "Cherry").asFlow()
```

### 3. `channelFlow { ... }` (Concurrent Production)
When you need to emit values from **multiple coroutines concurrently**, the standard `flow {}` builder throws an `IllegalStateException` because it enforces sequential emissions. Use `channelFlow`:

```kotlin
fun listenToMultipleSensors(): Flow<SensorData> = channelFlow {
    // Launch child coroutine for Accelerometer
    launch {
        accelerometer.collect { send(SensorData.Accel(it)) }
    }
    // Launch child coroutine for Gyroscope
    launch {
        gyroscope.collect { send(SensorData.Gyro(it)) }
    }
}
```

---

## 🛡️ Context Preservation & Exception Transparency

Flow enforces two strict architectural rules:

### 1. Context Preservation (`flowOn`)
You may compute a value inside `withContext`. Return to the builder’s original context before calling `emit`.
```kotlin
// Collect from Main so the switch to IO changes the emission context.
fun badFlow() = flow {
    withContext(Dispatchers.IO) {
        emit(fetchData()) // IllegalStateException: Flow invariant is violated
    }
}

// ✅ CORRECT: Use flowOn() operator
fun goodFlow(): Flow<Data> = flow {
    emit(fetchData()) // Runs on Dispatchers.IO
}.flowOn(Dispatchers.IO) // Changes the upstream dispatcher only!
```

### 2. Exception Transparency (`catch`)
Catch expected errors around the operation that can fail, or use `catch` downstream. Never attempt a fallback emission after a downstream collector throws.

```kotlin
repository.observeUserData()
    .flowOn(Dispatchers.IO)
    .catch { error ->
        emit(UserData.EmptyFallback(error.message)) // Emit fallback or log error
    }
    .collect { data ->
        updateUI(data)
    }
```

---

## 📱 Android Lifecycle-Safe Collection

Launching a collector in `lifecycleScope` alone can keep it active after the UI stops. Use the Fragment’s `viewLifecycleOwner` for view work.
- Even when the app is in the background (`onStop`), `lifecycleScope.launch` keeps collecting data!
- If the flow is observing location or a camera stream, it drains battery while the user isn't even looking at the screen.

### The Solution: `repeatOnLifecycle`

```kotlin
class UserProfileActivity : AppCompatActivity() {
    private val viewModel: UserViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        lifecycleScope.launch {
            // Cancel the child collector below STARTED and relaunch it upon re-entry.
            repeatOnLifecycle(Lifecycle.State.STARTED) {
                viewModel.uiState.collect { state ->
                    renderUi(state)
                }
            }
        }
    }
}
```

In Jetpack Compose:
```kotlin
@Composable
fun UserProfileScreen(viewModel: UserViewModel) {
    // collectAsStateWithLifecycle is lifecycle-aware by default!
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    
    ProfileContent(uiState)
}
```
