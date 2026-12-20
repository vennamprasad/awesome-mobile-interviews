## **4. Thread Safety & Race Conditions**

### **Problem**: Multiple coroutines concurrently reading and mutating shared state

### **❌ Race Condition (Unsafe)**
```kotlin
class Counter(private val scope: CoroutineScope) {
    private var count = 0

    fun increment() {
        scope.launch(Dispatchers.Default) {
            count++ // Read-modify-write is NOT atomic; updates are lost!
        }
    }
}
```

---

### **✅ Option 1: `Mutex` (Suspending Mutual Exclusion)**
- Unlike `synchronized`, `Mutex.withLock` **suspends** the coroutine instead of blocking the OS thread.
- **Warning:** `Mutex` is **non-reentrant**—calling a `mutex.withLock` function from inside another `mutex.withLock` on the same `Mutex` causes an immediate deadlock.

```kotlin
class SafeCounter {
    private var count = 0
    private val mutex = Mutex()

    suspend fun increment() {
        mutex.withLock {
            count++
        }
    }

    suspend fun getCount(): Int = mutex.withLock { count }
}
```

---

### **✅ Option 2: Atomic Primitives (`AtomicInteger`, `StateFlow.update`)**
- Lock-free Compare-And-Swap (CAS) for single variables or immutable state objects.
- In ViewModels, prefer `MutableStateFlow.update { current -> ... }` over `_state.value = _state.value.copy(...)` so concurrent updates never overwrite each other.

```kotlin
class AtomicCounter {
    private val count = AtomicInteger(0)

    fun increment(): Int = count.incrementAndGet()
}

// Atomic state update in ViewModel
_uiState.update { state -> state.copy(count = state.count + 1) }
```

---

### **✅ Option 3: Confinement with `limitedParallelism(1)`**
- `Dispatchers.Default.limitedParallelism(1)` guarantees that **at most one coroutine executes at a time** (mutual exclusion without locks).
- **Important distinction:** `limitedParallelism(1)` enforces **sequential execution** (serializing access with happens-before memory visibility), **not thread affinity**—sequential blocks may run on different worker threads from the underlying pool. If you require strict single-thread affinity (e.g., for thread-affine native/SQLite handles), use `Dispatchers.IO.limitedParallelism(1)` only when serializing blocking calls or a dedicated single-thread dispatcher (`Executors.newSingleThreadExecutor().asCoroutineDispatcher()`, closed on teardown).

```kotlin
class BankAccount {
    private var balance = 0
    private val accountDispatcher = Dispatchers.Default.limitedParallelism(1)

    suspend fun deposit(amount: Int) = withContext(accountDispatcher) {
        balance += amount // Serialized; never runs concurrently
    }

    suspend fun getBalance(): Int = withContext(accountDispatcher) {
        balance
    }
}
```
