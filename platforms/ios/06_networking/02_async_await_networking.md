# ⚡ Async/Await Networking
> **Targeted for iOS Developers**
> **Note:** Structured Concurrency in API calls.

![Async](https://img.shields.io/badge/Swift-Async_Await-orange?style=for-the-badge&logo=swift&logoColor=white)

---

## 📖 Table of Contents
- [Q1. Why switch to Async/Await?](#q1-why-switch-to-asyncawait)
- [Q2. How to make parallel API calls?](#q2-how-to-make-parallel-api-calls)
- [Q3. `Task` vs `Task.detached`?](#q3-task-vs-taskdetached)
- [Q4. Canceling a Request?](#q4-canceling-a-request)

---

### Q1. Why switch to Async/Await?

**Answer:**
- **Readability**: Code looks linear (top to bottom) instead of nested closures ("Pyramid of Doom").
- **Safety**: Compiler ensures you handle errors and return values on all paths.
- **Threading**: `await` suspends the current task without blocking the thread; `nonisolated`/other-actor work runs off `@MainActor` and automatically hops back to `@MainActor` when the caller is `@MainActor`-isolated (note: with Swift 6.2 `NonisolatedNonsendingByDefault` / SE-0461, `nonisolated` async functions inherit the caller's executor unless marked `@concurrent`).

### Q2. How to make parallel API calls?

**Answer:**
Use `async let` for concurrency.
```swift
async let users = fetchUsers()
async let posts = fetchPosts()

// This line waits for both to complete
let (u, p) = try await (users, posts)
```

### Q3. `Task` vs `Task.detached`?

**Answer:**
- **`Task { ... }`**: Inherits the caller's priority, task-local values, and actor isolation (it is `@MainActor`-isolated only when created from an `@MainActor` context).
- **`Task.detached { ... }`**: Does NOT inherit caller actor isolation, priority, or task-local values; runs on Swift's cooperative thread pool. Use sparingly for isolated non-UI work.

### Q4. Canceling a Request?

**Answer:**
Tasks supports cooperative cancellation.
Keep a reference to the `Task`. Call `task.cancel()`.
Inside the async function, check `try Task.checkCancellation()` to stop work early.
