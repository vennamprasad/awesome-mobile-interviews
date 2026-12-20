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
- A contended `Mutex` suspends the waiter. Blocking work inside the critical section can still block its thread.
- A mutex is non-reentrant. Reacquiring it in the same coroutine without an owner token can suspend indefinitely. Reusing the same non-null owner token throws.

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
- `AtomicInteger` supports atomic counter operations. `MutableStateFlow` uses internal locking for thread safety.
- Use `update` for atomic read-modify-write. Its function can run more than once under contention, so keep side effects outside it.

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
- A shared `Dispatchers.Default.limitedParallelism(1)` view serializes non-suspending segments. Another coroutine can run when one suspends. Use a `Mutex` when exclusive access must span a suspension.
- **Thread affinity:** Successive segments may run on different workers. This also applies to `Dispatchers.IO.limitedParallelism(1)`. For a thread-bound resource, use a dedicated single-thread dispatcher and close it on teardown.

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
