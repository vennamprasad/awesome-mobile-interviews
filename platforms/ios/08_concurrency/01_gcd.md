# 🚦 GCD (Grand Central Dispatch)
> **Targeted for iOS Developers**
> **Note:** Dispatch Queues, Groups, and Barriers.

![GCD](https://img.shields.io/badge/Concurrency-GCD-lightgrey?style=for-the-badge&logo=apple&logoColor=white)

---

## 📖 Table of Contents
- [Q1. Main vs Global Queue?](#q1-main-vs-global-queue)
- [Q2. `sync` vs `async`?](#q2-sync-vs-async)
- [Q3. What is a DispatchGroup?](#q3-what-is-a-dispatchgroup)
- [Q4. Readers-Writers Problem (Barrier)?](#q4-readers-writers-problem-barrier)
- [5. Real-World Scenarios](#5-real-world-scenarios)

---

### Q1. Main vs Global Queue?

**Answer:**
- **Main**: Serial. UI updates. High priority.
- **Global**: Concurrent. Background work. QoS classes:
    - `.userInteractive` (Animations)
    - `.userInitiated` (Immediate results, e.g., Open File)
    - `.utility` (Long running, e.g., Download)
    - `.background` (Pre-fetching)

### Q2. `sync` vs `async`?

**Answer:**
- **`sync`**: Blocks the current thread until the task finishes.
- **`async`**: Returns immediately, task runs eventually.
**Deadlock Danger**: Calling `main.sync` from the Main Thread causes a deadlock because the queue waits for the block, and the block waits for the queue.

### Q3. What is a DispatchGroup?

**Answer:**
Allows tracking a group of tasks.
```swift
let group = DispatchGroup()
group.enter(); api1 { group.leave() }
group.enter(); api2 { group.leave() }

group.notify(queue: .main) {
    print("All APIs finished")
}
```

### Q4. Readers-Writers Problem (Barrier)?

**Answer:**
Use a **Concurrent Queue** with a **Barrier Flag**.
- **Reads**: Run concurrently (`queue.async`).
- **Writes**: Run exclusively (`queue.async(flags: .barrier)`). The barrier ensures no other reads/writes happen while writing.

---

### 5. Real-World Scenarios

### Q5. Scenario: User reports the UI freezes for 0.5s when scrolling.

**Answer:**
You are likely running heavy code on the **Main Thread**.
- JSON Decoding?
- Image Filtering?
- DateFormatter creation?
**Fix**: Dispatch to background.
```swift
DispatchQueue.global(qos: .userInitiated).async {
    let result = heavyWork()
    DispatchQueue.main.async { updateUI(result) }
}
```

### Q6. Scenario: You need to download 3 images, wait for ALL to finish, then update UI.

**Answer:**
Use **DispatchGroup**.
(See Q3).
**Gotcha**: Ensure you call `leave()` even if the download fails (error case), otherwise `notify` is never called.

### Q7. Scenario: A thread-safe Array crashes randomly.

**Answer:**
You might be returning a reference to an object *inside* the lock, but modifying it outside?
Or you are using a concurrent queue but forgot the barrier for writes.
**Concurrent Read / Exclusive Write** is the standard pattern.

### Q8. Scenario: `DispatchQueue.main.sync` usage?

**Answer:**
Rarely good.
Only valid use case: You are on a background thread, and you need to fetch a value from the Main Thread *synchronously* to proceed. (And implementation must ensure you aren't already on main).

### Q9. Scenario: Priority Inversion?

**Answer:**
High-priority queue (User Interactive) is waiting for a Low-priority queue (Background) to release a lock. System might upgrade the priority of the low queue temporarily to solve this, but it hurts performance.

### Q10. Scenario: How to delay execution?

**Answer:**
`DispatchQueue.main.asyncAfter(deadline: .now() + 2.0) { ... }`.
**Warning**: If you need to cancel this, GCD is clunky (need `DispatchWorkItem`). `Timer` or `async/await` (Task.sleep) is often better for cancellable delays.

### Q11. Scenario: How should you limit concurrent network downloads (e.g., max 4 at a time)?

**Answer:**
If you have 1,000 URLs and want at most 4 running concurrently, prefer **`OperationQueue`** (`queue.maxConcurrentOperationCount = 4`) or a Swift Concurrency **`TaskGroup` sliding window**.

> [!WARNING]
> **Common Trap:** Dispatching all 1,000 items to `DispatchQueue.global().async` and calling `semaphore.wait()` inside each block **still spawns up to dozens of blocked GCD worker threads** (thread explosion) and risks priority inversion. And with asynchronous `URLSession` calls, calling `semaphore.signal()` right after starting the task releases the permit before the download finishes.

```swift
let queue = OperationQueue()
queue.maxConcurrentOperationCount = 4
// Add asynchronous Operation instances (or use TaskGroup with maxConcurrentTasks in Swift Concurrency)
```

### Q12. Scenario: Avoiding "Explosion" of threads?

**Answer:**
If you dispatch 1,000 blocking tasks to a concurrent queue via `DispatchQueue.global().async`, GCD may spawn up to its thread pool limit (~64 threads), consuming thread stack memory and causing context-switching overhead.
**Fix**: Use `DispatchQueue.concurrentPerform(iterations:)` for synchronous CPU-bound loops (which bounds concurrency to available cores), `OperationQueue` with `maxConcurrentOperationCount`, or Swift Concurrency's cooperative thread pool (`TaskGroup`), avoiding `DispatchSemaphore.wait()` inside `global().async`.

### Q13. Scenario: What is QoS "Unspecified"?

**Answer:**
The system infers priority from the current thread. If you call it from Main, it might be high. If from background, low. Explicitly setting QoS is safer.

### Q14. Scenario: Detecting if on Main Thread?

**Answer:**
`Thread.isMainThread`.
Useful for assertions in UI code.
`assert(Thread.isMainThread)`

### Q15. Scenario: Correct way to update UI from Background?

**Answer:**
Bad: `label.text = "Done"` (Crash).
Good: `DispatchQueue.main.async { label.text = "Done" }`.
Better (Modern): Use actors or `@MainActor` to let the compiler enforce this.
